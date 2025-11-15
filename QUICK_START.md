# دليل البدء السريع - Percepta AI

## 🚀 خطوات التنفيذ السريعة (بدون برمجة)

### الخطوة 1: إعداد Google Cloud (15 دقيقة)

1. **إنشاء مشروع جديد:**
   ```bash
   # افتح Google Cloud Console
   # https://console.cloud.google.com
   # أنشئ مشروع جديد باسم: percepta-ai-engine
   ```

2. **تشغيل سكريبت الإعداد:**
   ```bash
   cd /Users/mac/percepta-ai
   chmod +x setup-cloud.sh
   ./setup-cloud.sh
   ```
   
   هذا السكريبت سيقوم تلقائياً بـ:
   - تفعيل جميع الخدمات المطلوبة
   - إنشاء BigQuery Dataset والجداول
   - إنشاء Cloud Storage Bucket
   - إنشاء Redis Instance

### الخطوة 2: إعداد البيئة المحلية (5 دقائق)

1. **تثبيت المتطلبات:**
   ```bash
   pip install -r requirements.txt
   ```

2. **إعداد متغيرات البيئة:**
   ```bash
   cp .env.example .env
   nano .env  # أو استخدم أي محرر نصوص
   ```
   
   املأ القيم التالية:
   ```
   GCP_PROJECT_ID=percepta-ai-engine
   DATASET_NAME=percepta_ai_data
   REDIS_HOST=10.x.x.x  # من output السكريبت السابق
   ```

3. **إعداد مصادقة Google Cloud:**
   ```bash
   gcloud auth application-default login
   ```

### الخطوة 3: إدخال بيانات تجريبية (10 دقائق)

قبل تدريب النماذج، تحتاج إلى بيانات في BigQuery. يمكنك استخدام هذا الكود:

```python
# ملف: insert_sample_data.py
from google.cloud import bigquery
import random
from datetime import datetime, timedelta

client = bigquery.Client(project='YOUR_PROJECT_ID')

# إدراج منتجات تجريبية
products = [
    {'product_id': f'prod_{i}', 'product_name': f'Product {i}', 
     'category': random.choice(['Electronics', 'Clothing', 'Books']),
     'brand': f'Brand {i%5}', 'price': random.uniform(10, 500),
     'description': f'Description for product {i}',
     'image_url': f'https://example.com/img_{i}.jpg',
     'stock': random.randint(0, 100)}
    for i in range(1, 101)
]

# إدراج أحداث تجريبية
events = []
for i in range(1, 1001):
    events.append({
        'event_id': f'event_{i}',
        'user_id': f'user_{random.randint(1, 100)}',
        'product_id': f'prod_{random.randint(1, 100)}',
        'event_type': random.choice(['view', 'add_to_cart', 'purchase']),
        'timestamp': (datetime.now() - timedelta(days=random.randint(0, 90))).isoformat(),
        'session_id': f'session_{random.randint(1, 50)}',
        'device_type': random.choice(['mobile', 'desktop']),
        'duration_seconds': random.randint(10, 300)
    })

# إدراج البيانات (استخدم BigQuery Console أو bq command)
```

أو استخدم BigQuery Console لإدراج البيانات يدوياً.

### الخطوة 4: تدريب النماذج (20-30 دقيقة)

```bash
python train_models.py
```

هذا سيأخذ بعض الوقت حسب كمية البيانات.

### الخطوة 5: نشر API (10 دقائق)

```bash
chmod +x deploy-api.sh
./deploy-api.sh
```

بعد النشر، ستحصل على رابط API مثل:
```
https://us-central1-YOUR_PROJECT.cloudfunctions.net/percepta-ai-api
```

### الخطوة 6: إضافة Widget إلى موقعك (5 دقائق)

1. **انسخ الملفات:**
   - `percepta-widget.js`
   - `percepta-widget.css`

2. **أضف إلى HTML:**
   ```html
   <link rel="stylesheet" href="percepta-widget.css">
   <script src="percepta-widget.js"></script>
   <script>
     // تحديث رابط API
     Percepta.setApiEndpoint('YOUR_API_URL');
   </script>
   <div id="percepta-container"></div>
   ```

3. **تخصيص استخراج product_id:**
   
   عدّل الدالة `getProductIdFromPage()` في `percepta-widget.js` حسب بنية موقعك.

### الخطوة 7: إنشاء لوحة التحكم (15 دقيقة)

1. افتح [Looker Studio](https://lookerstudio.google.com)
2. أنشئ تقرير جديد
3. اختر BigQuery كمصدر البيانات
4. استخدم الاستعلامات من `bigquery-queries.sql`
5. أضف الرسوم البيانية والمقاييس

## ✅ التحقق من العمل

### اختبار API محلياً:

```bash
# تشغيل API محلياً
export GCP_PROJECT_ID=your-project-id
export DATASET_NAME=percepta_ai_data
export REDIS_HOST=localhost
python api_server.py

# في terminal آخر
curl http://localhost:8080/health
```

### اختبار API على Cloud:

```bash
curl https://YOUR_API_URL/health
```

### اختبار التوصيات:

```bash
curl -X POST https://YOUR_API_URL/api/v1/recommendations \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_1",
    "n_recommendations": 5
  }'
```

## 🔧 حل المشاكل الشائعة

### خطأ: "Module not found"
```bash
pip install -r requirements.txt
```

### خطأ: "Permission denied"
```bash
gcloud auth application-default login
```

### خطأ: "Redis connection failed"
- تحقق من REDIS_HOST في .env
- تأكد من أن Redis instance يعمل

### خطأ: "No data in BigQuery"
- أضف بيانات تجريبية أولاً
- تحقق من أسماء الجداول

## 📞 الخطوات التالية

1. **مراقبة الأداء**: استخدم Looker Studio لمتابعة المقاييس
2. **تحسين النماذج**: عدّل الأوزان في `hybrid_recommendation_engine.py`
3. **إعادة التدريب**: جدول إعادة التدريب الأسبوعية
4. **التوسع**: راقب استخدام الموارد في Google Cloud Console

## 💡 نصائح مهمة

- ابدأ ببيانات تجريبية صغيرة للاختبار
- راقب التكاليف في Google Cloud Console
- احفظ API_SECRET_KEY في مكان آمن
- راجع سجلات Cloud Functions للأخطاء

---

**ملاحظة**: هذا دليل سريع. للتفاصيل الكاملة، راجع `README.md`

