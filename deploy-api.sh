#!/bin/bash

# ============================================
# سكريبت نشر API على Cloud Functions
# Percepta AI - Deploy Script
# ============================================

set -e

echo "=========================================="
echo "نشر Percepta AI API على Cloud Functions"
echo "=========================================="

# تعيين المتغيرات
PROJECT_ID=$(gcloud config get-value project)
FUNCTION_NAME="percepta-ai-api"
REGION="us-central1"
DATASET_NAME="percepta_ai_data"

# الحصول على Redis Host
REDIS_INSTANCE_NAME="percepta-redis-cache"
REDIS_HOST=$(gcloud redis instances describe ${REDIS_INSTANCE_NAME} --region=${REGION} --format="value(host)")

# إنشاء مفتاح سري للـ API (إذا لم يكن موجوداً)
if [ -z "$API_SECRET_KEY" ]; then
    API_SECRET_KEY=$(openssl rand -hex 32)
    echo "تم إنشاء مفتاح سري جديد: ${API_SECRET_KEY}"
    echo "احفظ هذا المفتاح في مكان آمن!"
fi

echo ""
echo "جاري نشر Cloud Function..."
echo "  Function Name: ${FUNCTION_NAME}"
echo "  Region: ${REGION}"
echo "  Project: ${PROJECT_ID}"
echo ""

# نشر Cloud Function
gcloud functions deploy ${FUNCTION_NAME} \
    --gen2 \
    --runtime=python39 \
    --region=${REGION} \
    --source=. \
    --entry-point=percepta_ai \
    --trigger-http \
    --allow-unauthenticated \
    --set-env-vars GCP_PROJECT_ID=${PROJECT_ID},DATASET_NAME=${DATASET_NAME},REDIS_HOST=${REDIS_HOST},REDIS_PORT=6379,API_SECRET_KEY=${API_SECRET_KEY} \
    --memory=2GB \
    --timeout=300s \
    --max-instances=10

echo ""
echo "=========================================="
echo "✓ تم نشر API بنجاح!"
echo "=========================================="
echo ""

# الحصول على رابط API
API_URL=$(gcloud functions describe ${FUNCTION_NAME} --region=${REGION} --gen2 --format="value(serviceConfig.uri)")

echo "رابط API:"
echo "  ${API_URL}"
echo ""
echo "اختبار API:"
echo "  curl ${API_URL}/health"
echo ""
echo "⚠️  مهم: قم بتحديث ملف percepta-widget.js برابط API أعلاه"
echo ""

