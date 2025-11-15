#!/bin/bash
# سكريبت سريع لنشر المشروع على GitHub

echo "=========================================="
echo "نشر Percepta AI على GitHub"
echo "=========================================="
echo ""

# التحقق من وجود Git
if ! command -v git &> /dev/null; then
    echo "❌ Git غير مثبت. يرجى تثبيته أولاً."
    exit 1
fi

# التحقق من وجود remote
if git remote get-url origin &> /dev/null; then
    echo "✓ Git remote موجود"
    REMOTE_URL=$(git remote get-url origin)
    echo "  Remote: $REMOTE_URL"
    read -p "هل تريد المتابعة؟ (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "⚠️  لم يتم العثور على remote"
    read -p "أدخل رابط GitHub repository (أو اضغط Enter للخروج): " REPO_URL
    if [ -z "$REPO_URL" ]; then
        echo "تم الإلغاء"
        exit 1
    fi
    git remote add origin "$REPO_URL"
    echo "✓ تم إضافة remote: $REPO_URL"
fi

# إضافة جميع الملفات
echo ""
echo "جاري إضافة الملفات..."
git add .

# عمل commit
echo "جاري عمل commit..."
git commit -m "Initial commit: Percepta AI - Complete recommendation engine with GitHub Actions" || echo "لا توجد تغييرات جديدة"

# رفع الملفات
echo ""
echo "جاري رفع الملفات إلى GitHub..."
git branch -M main
git push -u origin main

echo ""
echo "=========================================="
echo "✓ تم النشر بنجاح!"
echo "=========================================="
echo ""
echo "الخطوة التالية:"
echo "1. اذهب إلى: https://github.com/YOUR_USERNAME/percepta-ai/settings/secrets/actions"
echo "2. أضف Secrets المطلوبة (راجع PUBLISH_TO_GITHUB.md)"
echo "3. GitHub Actions ستنشر المشروع تلقائياً!"
echo ""
