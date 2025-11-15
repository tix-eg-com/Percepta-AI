# Percepta AI - محرك توصيات ذكي للتجارة الإلكترونية

محرك توصيات متقدم يعمل بالذكاء الاصطناعي للتجارة الإلكترونية، مبني على Google Cloud Platform.

## 🎯 المميزات

- **نموذج هجين متقدم**: يجمع بين التصفية التعاونية والتصفية القائمة على المحتوى
- **توصيات ذكية**: توصيات مخصصة لكل مستخدم بناءً على سلوكه
- **قابلية التوسع**: مبني على Google Cloud Platform لضمان الأداء العالي
- **سهولة التكامل**: إضافة محرك التوصيات إلى أي متجر إلكتروني بسطر كود واحد
- **لوحة تحكم**: تقارير وتحليلات شاملة للأداء

## 📋 المتطلبات

- حساب Google Cloud Platform مع تفعيل الفوترة
- Python 3.9 أو أحدث
- gcloud CLI مثبت ومهيأ
- BigQuery API مفعل
- Vertex AI API مفعل

## 🚀 الإعداد السريع

### 0. نشر على GitHub (اختياري)

```bash
# اتبع دليل GITHUB_SETUP.md للتفاصيل الكاملة
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/percepta-ai.git
git push -u origin main
```

**GitHub Actions** ستنشر المشروع تلقائياً على Google Cloud Functions عند كل push إلى `main`.

### 1. إعداد البنية التحتية

```bash
# منح الصلاحيات للتنفيذ
chmod +x setup-cloud.sh

# تشغيل سكريبت الإعداد
./setup-cloud.sh
```

### 2. تثبيت المتطلبات

```bash
pip install -r requirements.txt
```

### 3. إعداد متغيرات البيئة

```bash
# نسخ ملف المثال
cp .env.example .env

# تعديل القيم في ملف .env
nano .env
```

### 4. تدريب النماذج

```bash
python train_models.py
```

### 5. نشر API

```bash
# منح الصلاحيات
chmod +x deploy-api.sh

# نشر API
./deploy-api.sh
```

## 📁 هيكل المشروع

```
percepta-ai/
├── .github/
│   └── workflows/
│       ├── ci.yml                  # CI/CD للاختبارات
│       ├── deploy.yml              # نشر تلقائي على Cloud Functions
│       └── train-models.yml        # تدريب أسبوعي تلقائي
├── collaborative_filtering.py      # نموذج التصفية التعاونية
├── content_based_filtering.py      # نموذج التصفية القائمة على المحتوى
├── hybrid_recommendation_engine.py # المحرك الهجين
├── api_server.py                    # واجهة API (Flask)
├── main.py                          # نقطة الدخول لـ Cloud Functions
├── train_models.py                 # سكريبت تدريب النماذج
├── percepta-widget.js              # JavaScript Widget للتكامل
├── percepta-widget.css             # تنسيقات Widget
├── setup-cloud.sh                  # سكريبت إعداد Google Cloud
├── deploy-api.sh                   # سكريبت نشر API
├── bigquery-queries.sql            # استعلامات لوحة التحكم
├── requirements.txt                # متطلبات Python
├── .env.example                    # مثال متغيرات البيئة
├── GITHUB_SETUP.md                 # دليل إعداد GitHub
├── QUICK_START.md                  # دليل البدء السريع
├── LICENSE                         # ترخيص MIT
└── README.md                       # هذا الملف
```

## 🔌 التكامل مع المتجر الإلكتروني

### إضافة Widget إلى HTML

```html
<!-- إضافة CSS -->
<link rel="stylesheet" href="percepta-widget.css">

<!-- إضافة JavaScript -->
<script src="percepta-widget.js"></script>

<!-- Container لعرض التوصيات -->
<div id="percepta-container"></div>
```

### تخصيص API Endpoint

```javascript
// في ملف percepta-widget.js أو في صفحتك
Percepta.setApiEndpoint('YOUR_CLOUD_FUNCTION_URL');
```

## 📊 API Endpoints

### الحصول على توصيات

```bash
POST /api/v1/recommendations
Content-Type: application/json

{
  "user_id": "user_123",
  "n_recommendations": 10,
  "context": {
    "page_type": "home"
  }
}
```

### تسجيل حدث

```bash
POST /api/v1/events
Content-Type: application/json

{
  "user_id": "user_123",
  "product_id": "product_456",
  "event_type": "view",
  "session_id": "session_xyz"
}
```

### الحصول على توصيات للصفحة

```bash
POST /api/v1/recommendations/page
Content-Type: application/json

{
  "page_type": "product",
  "user_id": "user_123",
  "product_id": "product_456"
}
```

## 📈 المقاييس والتحليلات

المحرك يتتبع المقاييس التالية:

- **CTR (Click-Through Rate)**: معدل النقر على التوصيات
- **CR (Conversion Rate)**: معدل التحويل من التوصيات
- **AOV (Average Order Value)**: متوسط قيمة الطلب

يمكنك عرض هذه المقاييس في Looker Studio باستخدام استعلامات BigQuery المقدمة.

## 🔒 الأمان

- جميع الطلبات يجب أن تمر عبر HTTPS
- استخدم API_SECRET_KEY لحماية endpoint إعادة التدريب
- قم بتفعيل المصادقة في الإنتاج

## 🛠️ الصيانة

### إعادة تدريب النماذج

```bash
# يدوياً
curl -X POST https://YOUR_API_URL/api/v1/retrain \
  -H "Authorization: Bearer YOUR_SECRET_KEY"

# أو تلقائياً (أسبوعياً) - GitHub Actions
# يتم التدريب تلقائياً كل أسبوع عبر workflow train-models.yml
```

### CI/CD مع GitHub Actions

المشروع يتضمن 3 workflows:

1. **CI - Tests and Linting**: يتحقق من جودة الكود عند كل PR
2. **Deploy to Cloud Functions**: ينشر API تلقائياً عند push إلى `main`
3. **Train Models (Scheduled)**: يعيد تدريب النماذج أسبوعياً

راجع `GITHUB_SETUP.md` لإعداد GitHub Secrets.

## 📝 ملاحظات مهمة

1. **البيانات الأولية**: تأكد من وجود بيانات كافية في BigQuery قبل التدريب
2. **التكلفة**: راقب استخدام Google Cloud لتجنب التكاليف غير المتوقعة
3. **الأداء**: استخدم Redis Cache لتحسين سرعة الاستجابة
4. **التخصيص**: يمكنك تعديل أوزان النماذج في `hybrid_recommendation_engine.py`

## 🐛 حل المشاكل

### خطأ في تحميل النماذج
- تأكد من وجود مجلد `models/` مع النماذج المحفوظة
- قم بتشغيل `train_models.py` أولاً

### خطأ في الاتصال بـ Redis
- تحقق من أن Redis instance يعمل
- تأكد من صحة REDIS_HOST في .env

### خطأ في BigQuery
- تأكد من تفعيل BigQuery API
- تحقق من صلاحيات حساب الخدمة

## 📞 الدعم

للحصول على المساعدة، يرجى فتح issue في المستودع.

## 📄 الترخيص

هذا المشروع مرخص تحت MIT License.

---

**ملاحظة**: هذا المشروع مبني للاستخدام التجاري. تأكد من مراجعة شروط Google Cloud Platform قبل النشر.

