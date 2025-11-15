# 🚀 دليل النشر السريع على GitHub

## خطوات النشر (5 دقائق)

### 1️⃣ إنشاء مستودع جديد على GitHub

1. اذهب إلى https://github.com/new
2. أدخل:
   - **Repository name**: `percepta-ai`
   - **Description**: `AI-Powered E-commerce Recommendation Engine`
   - **Public** أو **Private**
   - ❌ **لا** تضع علامة على "Initialize with README"

### 2️⃣ رفع المشروع

```bash
cd /Users/mac/percepta-ai

# تهيئة Git
git init

# إضافة جميع الملفات
git add .

# عمل commit
git commit -m "Initial commit: Percepta AI - Complete recommendation engine"

# إضافة remote (استبدل YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/percepta-ai.git

# رفع الملفات
git branch -M main
git push -u origin main
```

### 3️⃣ إعداد GitHub Secrets

1. اذهب إلى: `https://github.com/YOUR_USERNAME/percepta-ai/settings/secrets/actions`
2. اضغط **New repository secret**
3. أضف الأسرار التالية:

#### أ. GCP_PROJECT_ID
```
Name: GCP_PROJECT_ID
Value: your-project-id
```

#### ب. GCP_SA_KEY
```bash
# في terminal محلي
gcloud iam service-accounts create github-actions \
    --display-name="GitHub Actions"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/cloudfunctions.admin"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/bigquery.admin"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/storage.admin"

gcloud iam service-accounts keys create github-actions-key.json \
    --iam-account=github-actions@YOUR_PROJECT_ID.iam.gserviceaccount.com

# انسخ محتوى الملف
cat github-actions-key.json
```

انسخ المحتوى الكامل وأضفه كـ `GCP_SA_KEY` في GitHub.

#### ج. API_SECRET_KEY
```bash
# إنشاء مفتاح سري
openssl rand -hex 32
```

انسخ الناتج وأضفه كـ `API_SECRET_KEY`.

### 4️⃣ تفعيل GitHub Actions

بعد إضافة Secrets، GitHub Actions ستعمل تلقائياً:

- ✅ عند كل push إلى `main`: نشر تلقائي
- ✅ عند كل PR: اختبارات
- ✅ كل أسبوع: إعادة تدريب النماذج

### 5️⃣ مراقبة النشر

1. اذهب إلى تبويب **Actions**
2. ستجد workflows تعمل تلقائياً
3. بعد النشر الناجح، ستحصل على رابط API

## ✅ التحقق من النجاح

بعد النشر، اختبر API:

```bash
# احصل على رابط API من Actions logs
curl https://YOUR_API_URL/health
```

## 🔧 تحديثات لاحقة

عند أي تعديل:

```bash
git add .
git commit -m "Update description"
git push
```

سيتم النشر تلقائياً! 🎉

## 📝 ملاحظات

- ⚠️ لا ترفع ملف `.env`
- ⚠️ احفظ `github-actions-key.json` في مكان آمن
- ✅ جميع الملفات الحساسة في `.gitignore`

---

**تهانينا!** 🎊 مشروعك الآن على GitHub مع CI/CD تلقائي!

