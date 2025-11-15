#!/bin/bash

# ============================================
# سكريبت إعداد البنية التحتية على Google Cloud
# Percepta AI - Setup Script
# ============================================

set -e  # إيقاف عند أي خطأ

echo "=========================================="
echo "بدء إعداد Percepta AI على Google Cloud"
echo "=========================================="

# الخطوة 1: تفعيل الخدمات المطلوبة
echo ""
echo "[1/5] تفعيل الخدمات المطلوبة..."
gcloud services enable aiplatform.googleapis.com \
    bigquery.googleapis.com \
    cloudfunctions.googleapis.com \
    storage.googleapis.com \
    redis.googleapis.com \
    cloudbuild.googleapis.com \
    secretmanager.googleapis.com

echo "✓ تم تفعيل جميع الخدمات بنجاح"

# الخطوة 2: إنشاء BigQuery Dataset والجداول
echo ""
echo "[2/5] إنشاء BigQuery Dataset والجداول..."

PROJECT_ID=$(gcloud config get-value project)
DATASET_NAME="percepta_ai_data"
LOCATION="us-central1"

bq mk --dataset \
    --location=${LOCATION} \
    --description="Percepta AI Main Dataset" \
    ${PROJECT_ID}:${DATASET_NAME} || echo "Dataset موجود بالفعل"

# إنشاء جداول البيانات الأساسية
echo "إنشاء جدول المنتجات..."
bq mk --table \
    ${PROJECT_ID}:${DATASET_NAME}.products \
    product_id:STRING,product_name:STRING,category:STRING,brand:STRING,price:FLOAT,description:STRING,image_url:STRING,stock:INTEGER,created_at:TIMESTAMP || echo "جدول products موجود"

echo "إنشاء جدول المستخدمين..."
bq mk --table \
    ${PROJECT_ID}:${DATASET_NAME}.users \
    user_id:STRING,email:STRING,age:INTEGER,gender:STRING,location:STRING,registration_date:TIMESTAMP || echo "جدول users موجود"

echo "إنشاء جدول أحداث المستخدمين..."
bq mk --table \
    ${PROJECT_ID}:${DATASET_NAME}.user_events \
    event_id:STRING,user_id:STRING,product_id:STRING,event_type:STRING,timestamp:TIMESTAMP,session_id:STRING,device_type:STRING,duration_seconds:INTEGER || echo "جدول user_events موجود"

echo "إنشاء جدول المشتريات..."
bq mk --table \
    ${PROJECT_ID}:${DATASET_NAME}.purchases \
    purchase_id:STRING,user_id:STRING,product_id:STRING,quantity:INTEGER,price:FLOAT,total:FLOAT,purchase_date:TIMESTAMP || echo "جدول purchases موجود"

echo "إنشاء جدول التقييمات..."
bq mk --table \
    ${PROJECT_ID}:${DATASET_NAME}.ratings \
    rating_id:STRING,user_id:STRING,product_id:STRING,rating:FLOAT,review_text:STRING,rating_date:TIMESTAMP || echo "جدول ratings موجود"

echo "✓ تم إنشاء جميع الجداول بنجاح"

# الخطوة 3: إنشاء Cloud Storage Bucket
echo ""
echo "[3/5] إنشاء Cloud Storage Bucket..."

BUCKET_NAME="${PROJECT_ID}-percepta-ai-storage"

gsutil mb -l ${LOCATION} -c STANDARD gs://${BUCKET_NAME} || echo "Bucket موجود بالفعل"

# إنشاء مجلدات فرعية
gsutil mkdir gs://${BUCKET_NAME}/models/ || true
gsutil mkdir gs://${BUCKET_NAME}/training-data/ || true
gsutil mkdir gs://${BUCKET_NAME}/exports/ || true
gsutil mkdir gs://${BUCKET_NAME}/logs/ || true

echo "✓ تم إنشاء Cloud Storage Bucket: gs://${BUCKET_NAME}"

# الخطوة 4: إنشاء Memorystore Redis Instance
echo ""
echo "[4/5] إنشاء Memorystore Redis Instance..."

REDIS_INSTANCE_NAME="percepta-redis-cache"
REGION="us-central1"

# التحقق من وجود instance
if ! gcloud redis instances describe ${REDIS_INSTANCE_NAME} --region=${REGION} &>/dev/null; then
    echo "جاري إنشاء Redis instance - قد يستغرق 5-10 دقائق..."
    gcloud redis instances create ${REDIS_INSTANCE_NAME} \
        --size=1 \
        --region=${REGION} \
        --redis-version=redis_6_x \
        --tier=basic
    echo "✓ تم إنشاء Redis instance"
else
    echo "✓ Redis instance موجود بالفعل"
fi

# الخطوة 5: إعداد متغيرات البيئة
echo ""
echo "[5/5] إعداد متغيرات البيئة..."

# الحصول على Redis Host
REDIS_HOST=$(gcloud redis instances describe ${REDIS_INSTANCE_NAME} --region=${REGION} --format="value(host)")

echo ""
echo "=========================================="
echo "✓ تم إكمال الإعداد بنجاح!"
echo "=========================================="
echo ""
echo "معلومات المشروع:"
echo "  Project ID: ${PROJECT_ID}"
echo "  Dataset: ${DATASET_NAME}"
echo "  Storage Bucket: gs://${BUCKET_NAME}"
echo "  Redis Host: ${REDIS_HOST}"
echo ""
echo "الخطوة التالية:"
echo "  1. قم بتحديث ملف .env بالمعلومات أعلاه"
echo "  2. قم بتشغيل: python train_models.py"
echo "  3. قم بنشر API: ./deploy-api.sh"
echo ""

