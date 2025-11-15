# دليل إعداد GitHub للمشروع

## 📋 الخطوات لنشر المشروع على GitHub

### 1. إنشاء مستودع جديد على GitHub

1. اذهب إلى [GitHub](https://github.com)
2. اضغط على "New repository"
3. أدخل المعلومات:
   - **Repository name**: `percepta-ai`
   - **Description**: `محرك توصيات ذكي للتجارة الإلكترونية - AI-Powered E-commerce Recommendation Engine`
   - **Visibility**: Public أو Private (حسب رغبتك)
   - **لا** تضع علامة على "Initialize with README" (لأننا لدينا ملفات بالفعل)

### 2. تهيئة Git محلياً

```bash
cd /Users/mac/percepta-ai

# تهيئة Git
git init

# إضافة جميع الملفات
git add .

# عمل commit أولي
git commit -m "Initial commit: Percepta AI - Complete recommendation engine"

# إضافة remote repository
git remote add origin https://github.com/YOUR_USERNAME/percepta-ai.git

# رفع الملفات
git branch -M main
git push -u origin main
```

### 3. إعداد GitHub Secrets

للسماح لـ GitHub Actions بالنشر على Google Cloud، تحتاج إلى إضافة Secrets:

1. اذهب إلى مستودعك على GitHub
2. اضغط على **Settings** → **Secrets and variables** → **Actions**
3. اضغط على **New repository secret**
4. أضف الأسرار التالية:

#### أ. GCP_PROJECT_ID
```
Name: GCP_PROJECT_ID
Value: your-project-id
```

#### ب. GCP_SA_KEY
```
Name: GCP_SA_KEY
Value: (JSON key لخدمة حساب Google Cloud)
```

**كيفية الحصول على Service Account Key:**

```bash
# إنشاء Service Account
gcloud iam service-accounts create github-actions \
    --display-name="GitHub Actions Service Account"

# منح الصلاحيات المطلوبة
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/cloudfunctions.admin"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/bigquery.admin"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/storage.admin"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/redis.admin"

# إنشاء مفتاح JSON
gcloud iam service-accounts keys create github-actions-key.json \
    --iam-account=github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com

# نسخ محتوى الملف
cat github-actions-key.json
```

انسخ المحتوى الكامل وأضفه كـ `GCP_SA_KEY` في GitHub Secrets.

#### ج. API_SECRET_KEY
```
Name: API_SECRET_KEY
Value: (مفتاح سري قوي - يمكنك استخدام openssl rand -hex 32)
```

### 4. تفعيل GitHub Actions

بعد إضافة Secrets، GitHub Actions ستعمل تلقائياً عند:
- **Push إلى main**: نشر تلقائي على Cloud Functions
- **Pull Request**: تشغيل الاختبارات فقط
- **كل أسبوع**: إعادة تدريب النماذج تلقائياً

### 5. مراقبة Workflows

1. اذهب إلى تبويب **Actions** في مستودعك
2. ستجد 3 workflows:
   - **CI - Tests and Linting**: للاختبارات
   - **Deploy to Google Cloud Functions**: للنشر
   - **Train Models (Scheduled)**: لتدريب النماذج

### 6. إضافة Badges إلى README

يمكنك إضافة هذه الأيقونات إلى `README.md`:

```markdown
![CI](https://github.com/YOUR_USERNAME/percepta-ai/workflows/CI%20-%20Tests%20and%20Linting/badge.svg)
![Deploy](https://github.com/YOUR_USERNAME/percepta-ai/workflows/Deploy%20to%20Google%20Cloud%20Functions/badge.svg)
```

## 🔒 الأمان

### ملفات يجب عدم رفعها:

تأكد من أن `.gitignore` يحتوي على:
- `.env` (متغيرات البيئة)
- `models/` (النماذج المدربة)
- `*.pkl` (ملفات النماذج)
- `github-actions-key.json` (مفاتيح الخدمة)

### حماية الفروع:

1. اذهب إلى **Settings** → **Branches**
2. أضف rule للفرع `main`:
   - ✅ Require pull request reviews
   - ✅ Require status checks to pass
   - ✅ Require branches to be up to date

## 📝 ملاحظات مهمة

1. **لا ترفع ملف `.env`** - استخدم `.env.example` فقط
2. **احفظ Service Account Key في مكان آمن** - لا ترفعه على GitHub
3. **راجع التكاليف** - GitHub Actions قد يستهلك دقائق مجانية
4. **اختبر Workflows** - استخدم `workflow_dispatch` للاختبار اليدوي

## 🚀 بعد النشر

بعد النشر الناجح، ستحصل على:
- ✅ API منشور على Cloud Functions
- ✅ رابط API في Actions logs
- ✅ نماذج مدربة تلقائياً أسبوعياً

## 📞 الدعم

إذا واجهت مشاكل:
1. راجع logs في تبويب Actions
2. تحقق من Secrets
3. تأكد من صلاحيات Service Account

---

**تهانينا!** 🎉 مشروعك الآن على GitHub مع CI/CD تلقائي!

