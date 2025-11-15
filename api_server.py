"""
Flask API لمحرك التوصيات Percepta AI
يوفر نقاط نهاية للحصول على التوصيات وتسجيل الأحداث
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from google.cloud import bigquery
from hybrid_recommendation_engine import HybridRecommendationEngine
import os
import uuid
from datetime import datetime
import redis
import json


# تهيئة التطبيق
app = Flask(__name__)
CORS(app)  # السماح بطلبات من نطاقات مختلفة


# تهيئة المتغيرات
PROJECT_ID = os.environ.get('GCP_PROJECT_ID')
DATASET_NAME = os.environ.get('DATASET_NAME', 'percepta_ai_data')
REDIS_HOST = os.environ.get('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.environ.get('REDIS_PORT', 6379))


# تهيئة الخدمات
bigquery_client = bigquery.Client(project=PROJECT_ID)
recommendation_engine = HybridRecommendationEngine(PROJECT_ID, DATASET_NAME)
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


# تحميل النماذج المدربة
MODEL_DIRECTORY = os.environ.get('MODEL_DIRECTORY', './models')
try:
    recommendation_engine.load_all_models(MODEL_DIRECTORY)
    print("✓ تم تحميل محرك التوصيات بنجاح")
except Exception as e:
    print(f"⚠ تحذير: لم يتم تحميل النماذج - {str(e)}")
    print("سيتم تدريب النماذج عند أول طلب")


# ================== نقاط النهاية (API Endpoints) ==================


@app.route('/health', methods=['GET'])
def health_check():
    """
    فحص صحة الخدمة
    """
    return jsonify({
        'status': 'healthy',
        'service': 'Percepta AI',
        'version': '1.0.0',
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/api/v1/recommendations', methods=['POST'])
def get_recommendations():
    """
    الحصول على توصيات لمستخدم معين
    
    Body:
    {
        "user_id": "user_123",
        "n_recommendations": 10,
        "context": {
            "page_type": "home",
            "current_product_id": "product_456"
        }
    }
    """
    try:
        data = request.get_json()
        
        # التحقق من البيانات المطلوبة
        if 'user_id' not in data:
            return jsonify({'error': 'user_id is required'}), 400
        
        user_id = data['user_id']
        n_recommendations = data.get('n_recommendations', 10)
        context = data.get('context', {})
        
        # البحث في الذاكرة المؤقتة أولاً
        cache_key = f"recommendations:{user_id}:{n_recommendations}"
        cached_result = redis_client.get(cache_key)
        
        if cached_result:
            print(f"✓ استرجاع من الذاكرة المؤقتة للمستخدم: {user_id}")
            return jsonify(json.loads(cached_result))
        
        # الحصول على التوصيات
        recommendations = recommendation_engine.get_recommendations(
            user_id=user_id,
            n_recommendations=n_recommendations,
            context=context if context else None
        )
        
        result = {
            'user_id': user_id,
            'recommendations': recommendations,
            'count': len(recommendations),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # حفظ في الذاكرة المؤقتة لمدة 15 دقيقة
        redis_client.setex(cache_key, 900, json.dumps(result))
        
        return jsonify(result)
        
    except Exception as e:
        print(f"✗ خطأ في get_recommendations: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/v1/recommendations/page', methods=['POST'])
def get_page_recommendations():
    """
    الحصول على توصيات لصفحة معينة
    
    Body:
    {
        "page_type": "home|product|cart|checkout",
        "user_id": "user_123",
        "product_id": "product_456",  // للصفحات التي تحتاج product_id
        "cart_items": ["product_1", "product_2"]  // لصفحة السلة
    }
    """
    try:
        data = request.get_json()
        
        if 'page_type' not in data:
            return jsonify({'error': 'page_type is required'}), 400
        
        page_type = data['page_type']
        user_id = data.get('user_id')
        
        # تحضير kwargs بناءً على نوع الصفحة
        kwargs = {}
        if page_type == 'product' and 'product_id' in data:
            kwargs['product_id'] = data['product_id']
        elif page_type == 'cart' and 'cart_items' in data:
            kwargs['cart_items'] = data['cart_items']
        
        # الحصول على التوصيات
        recommendations = recommendation_engine.get_recommendations_for_page(
            page_type=page_type,
            user_id=user_id,
            **kwargs
        )
        
        return jsonify({
            'page_type': page_type,
            'recommendations': recommendations,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        print(f"✗ خطأ في get_page_recommendations: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/v1/similar-products/<product_id>', methods=['GET'])
def get_similar_products(product_id):
    """
    الحصول على منتجات مشابهة لمنتج معين
    """
    try:
        n_recommendations = int(request.args.get('n', 10))
        
        similar_products = recommendation_engine.cb_model.get_similar_products(
            product_id=product_id,
            n_recommendations=n_recommendations
        )
        
        return jsonify({
            'product_id': product_id,
            'similar_products': similar_products,
            'count': len(similar_products)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/v1/events', methods=['POST'])
def track_event():
    """
    تسجيل حدث مستخدم (مشاهدة، إضافة لعربة، شراء)
    
    Body:
    {
        "user_id": "user_123",
        "product_id": "product_456",
        "event_type": "view|add_to_cart|purchase",
        "session_id": "session_xyz",
        "device_type": "mobile|desktop",
        "duration_seconds": 45
    }
    """
    try:
        data = request.get_json()
        
        # التحقق من البيانات المطلوبة
        required_fields = ['user_id', 'product_id', 'event_type']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        # إنشاء معرف فريد للحدث
        event_id = str(uuid.uuid4())
        
        # تحضير البيانات للإدراج
        event_data = {
            'event_id': event_id,
            'user_id': data['user_id'],
            'product_id': data['product_id'],
            'event_type': data['event_type'],
            'timestamp': datetime.utcnow().isoformat(),
            'session_id': data.get('session_id', ''),
            'device_type': data.get('device_type', 'unknown'),
            'duration_seconds': data.get('duration_seconds', 0)
        }
        
        # إدراج في BigQuery
        table_id = f"{PROJECT_ID}.{DATASET_NAME}.user_events"
        errors = bigquery_client.insert_rows_json(table_id, [event_data])
        
        if errors:
            print(f"✗ خطأ في إدراج الحدث: {errors}")
            return jsonify({'error': 'Failed to insert event', 'details': errors}), 500
        
        # مسح الذاكرة المؤقتة للمستخدم
        cache_pattern = f"recommendations:{data['user_id']}:*"
        for key in redis_client.scan_iter(cache_pattern):
            redis_client.delete(key)
        
        return jsonify({
            'status': 'success',
            'event_id': event_id,
            'message': 'Event tracked successfully'
        })
        
    except Exception as e:
        print(f"✗ خطأ في track_event: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/v1/analytics/summary', methods=['GET'])
def get_analytics_summary():
    """
    الحصول على ملخص إحصائيات الاستخدام
    """
    try:
        # عدد الأحداث في آخر 24 ساعة
        query = f"""
        SELECT 
            event_type,
            COUNT(*) as count
        FROM `{PROJECT_ID}.{DATASET_NAME}.user_events`
        WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
        GROUP BY event_type
        """
        
        df = bigquery_client.query(query).to_dataframe()
        events_summary = df.to_dict('records')
        
        # عدد المستخدمين النشطين
        query_users = f"""
        SELECT COUNT(DISTINCT user_id) as active_users
        FROM `{PROJECT_ID}.{DATASET_NAME}.user_events`
        WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
        """
        
        active_users = bigquery_client.query(query_users).to_dataframe()['active_users'][0]
        
        return jsonify({
            'period': 'last_24_hours',
            'active_users': int(active_users),
            'events_by_type': events_summary,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/v1/retrain', methods=['POST'])
def trigger_retrain():
    """
    تشغيل إعادة تدريب النماذج (يحتاج مصادقة - أضف JWT في الإنتاج)
    """
    try:
        # في الإنتاج: تحقق من رمز المصادقة
        auth_token = request.headers.get('Authorization')
        if not auth_token or auth_token != f"Bearer {os.environ.get('API_SECRET_KEY')}":
            return jsonify({'error': 'Unauthorized'}), 401
        
        # بدء عملية إعادة التدريب في الخلفية
        # (في الإنتاج: استخدم Cloud Tasks أو Pub/Sub)
        print("بدء إعادة تدريب النماذج...")
        recommendation_engine.train_all_models()
        recommendation_engine.save_all_models(MODEL_DIRECTORY)
        
        # مسح كل الذاكرة المؤقتة
        redis_client.flushdb()
        
        return jsonify({
            'status': 'success',
            'message': 'Models retrained successfully',
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        print(f"✗ خطأ في retrain: {str(e)}")
        return jsonify({'error': str(e)}), 500


# ================== تشغيل الخادم ==================


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)

