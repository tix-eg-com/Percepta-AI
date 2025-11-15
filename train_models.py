"""
سكريبت تدريب جميع النماذج
Percepta AI - Model Training Script
"""

import os
from dotenv import load_dotenv
from hybrid_recommendation_engine import HybridRecommendationEngine

# تحميل متغيرات البيئة
load_dotenv()

# الحصول على الإعدادات
PROJECT_ID = os.getenv('GCP_PROJECT_ID')
DATASET_NAME = os.getenv('DATASET_NAME', 'percepta_ai_data')
MODEL_DIRECTORY = os.getenv('MODEL_DIRECTORY', './models')

if not PROJECT_ID:
    raise ValueError("يرجى تعيين GCP_PROJECT_ID في ملف .env")

print("=" * 60)
print("بدء تدريب نماذج Percepta AI")
print("=" * 60)
print(f"Project ID: {PROJECT_ID}")
print(f"Dataset: {DATASET_NAME}")
print(f"Model Directory: {MODEL_DIRECTORY}")
print("=" * 60)
print("")

# إنشاء المحرك الهجين
engine = HybridRecommendationEngine(PROJECT_ID, DATASET_NAME)

# تدريب جميع النماذج
print("جاري تدريب النماذج...")
engine.train_all_models()

# حفظ النماذج
print("")
print("جاري حفظ النماذج...")
engine.save_all_models(MODEL_DIRECTORY)

print("")
print("=" * 60)
print("✓ تم تدريب وحفظ جميع النماذج بنجاح!")
print("=" * 60)

