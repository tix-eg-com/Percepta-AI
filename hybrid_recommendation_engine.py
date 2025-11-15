"""
النموذج الهجين (Hybrid Recommendation System)
يدمج التصفية التعاونية والمحتوى لتوصيات أكثر دقة
"""

import pandas as pd
import numpy as np
from google.cloud import bigquery
from collaborative_filtering import CollaborativeFilteringModel
from content_based_filtering import ContentBasedFilteringModel
import pickle


class HybridRecommendationEngine:
    def __init__(self, project_id, dataset_name):
        """
        تهيئة المحرك الهجين
        
        Args:
            project_id: معرف مشروع Google Cloud
            dataset_name: اسم BigQuery dataset
        """
        self.project_id = project_id
        self.dataset_name = dataset_name
        self.client = bigquery.Client(project=project_id)
        
        # تهيئة النماذج الفرعية
        self.cf_model = CollaborativeFilteringModel(project_id, dataset_name)
        self.cb_model = ContentBasedFilteringModel(project_id, dataset_name)
        
        # أوزان النماذج (يمكن تعديلها)
        self.cf_weight = 0.6  # وزن التصفية التعاونية
        self.cb_weight = 0.4  # وزن التصفية المحتوى
        
    def train_all_models(self):
        """
        تدريب جميع النماذج الفرعية
        """
        print("=" * 60)
        print("بدء تدريب النموذج الهجين الكامل")
        print("=" * 60)
        
        # تدريب نموذج التصفية التعاونية
        print("\n[1/2] تدريب نموذج التصفية التعاونية...")
        self.cf_model.train()
        
        # تدريب نموذج التصفية القائمة على المحتوى
        print("\n[2/2] تدريب نموذج التصفية القائمة على المحتوى...")
        self.cb_model.train()
        
        print("\n" + "=" * 60)
        print("تم تدريب جميع النماذج بنجاح!")
        print("=" * 60)
        
        return self
    
    def get_recommendations(self, user_id, n_recommendations=10, context=None):
        """
        الحصول على توصيات هجينة لمستخدم معين
        
        Args:
            user_id: معرف المستخدم
            n_recommendations: عدد التوصيات المطلوبة
            context: معلومات إضافية (الصفحة الحالية، المنتج الحالي، إلخ)
            
        Returns:
            list: قائمة بالمنتجات الموصى بها مع الدرجات
        """
        print(f"جاري إنشاء توصيات للمستخدم: {user_id}")
        
        # الحصول على توصيات من التصفية التعاونية
        cf_recommendations = self.cf_model.get_recommendations(
            user_id, 
            n_recommendations * 2
        )
        
        # الحصول على توصيات من التصفية القائمة على المحتوى
        cb_recommendations = self.cb_model.get_recommendations_for_user(
            user_id, 
            n_recommendations * 2
        )
        
        # دمج التوصيات
        combined_recommendations = {}
        
        # إضافة توصيات التصفية التعاونية
        for rec in cf_recommendations:
            product_id = rec['product_id']
            score = rec['score'] * self.cf_weight
            combined_recommendations[product_id] = score
        
        # إضافة توصيات التصفية القائمة على المحتوى
        for rec in cb_recommendations:
            product_id = rec['product_id']
            score = rec['score'] * self.cb_weight
            if product_id in combined_recommendations:
                combined_recommendations[product_id] += score
            else:
                combined_recommendations[product_id] = score
        
        # ترتيب التوصيات النهائية
        sorted_recommendations = sorted(
            combined_recommendations.items(),
            key=lambda x: x[1],
            reverse=True
        )[:n_recommendations]
        
        # تحسين التوصيات بناءً على السياق (إذا وجد)
        if context:
            sorted_recommendations = self._apply_context_rules(
                sorted_recommendations, 
                context
            )
        
        # إثراء التوصيات ببيانات المنتجات
        final_recommendations = self._enrich_with_product_data(
            sorted_recommendations
        )
        
        return final_recommendations
    
    def _apply_context_rules(self, recommendations, context):
        """
        تطبيق قواعد السياق على التوصيات
        
        Args:
            recommendations: قائمة التوصيات الأولية
            context: معلومات السياق
            
        Returns:
            list: توصيات معدلة بناءً على السياق
        """
        # مثال: إذا كان المستخدم على صفحة منتج معين، رفع درجة المنتجات المشابهة
        if 'current_product_id' in context:
            similar_products = self.cb_model.get_similar_products(
                context['current_product_id'], 
                n_recommendations=5
            )
            similar_ids = [p['product_id'] for p in similar_products]
            
            # رفع درجة المنتجات المشابهة
            adjusted_recommendations = []
            for product_id, score in recommendations:
                if product_id in similar_ids:
                    score *= 1.5  # زيادة بنسبة 50%
                adjusted_recommendations.append((product_id, score))
            
            # إعادة الترتيب
            adjusted_recommendations.sort(key=lambda x: x[1], reverse=True)
            return adjusted_recommendations
        
        return recommendations
    
    def _enrich_with_product_data(self, recommendations):
        """
        إثراء التوصيات ببيانات المنتجات من BigQuery
        
        Args:
            recommendations: قائمة معرفات المنتجات والدرجات
            
        Returns:
            list: توصيات مع بيانات المنتجات الكاملة
        """
        if not recommendations:
            return []
        
        product_ids = [pid for pid, _ in recommendations]
        product_ids_str = "', '".join(product_ids)
        
        query = f"""
        SELECT 
            product_id,
            product_name,
            category,
            brand,
            price,
            image_url,
            stock
        FROM `{self.project_id}.{self.dataset_name}.products`
        WHERE product_id IN ('{product_ids_str}')
        """
        
        df = self.client.query(query).to_dataframe()
        products_dict = df.set_index('product_id').to_dict('index')
        
        # دمج البيانات
        enriched_recommendations = []
        for product_id, score in recommendations:
            if product_id in products_dict:
                rec = products_dict[product_id]
                rec['product_id'] = product_id
                rec['recommendation_score'] = float(score)
                enriched_recommendations.append(rec)
        
        return enriched_recommendations
    
    def get_recommendations_for_page(self, page_type, user_id=None, **kwargs):
        """
        الحصول على توصيات مخصصة لصفحات مختلفة
        
        Args:
            page_type: نوع الصفحة (home, product, cart, checkout)
            user_id: معرف المستخدم (اختياري للزوار الجدد)
            **kwargs: معلومات إضافية حسب نوع الصفحة
            
        Returns:
            dict: توصيات مخصصة لكل قسم في الصفحة
        """
        recommendations = {}
        
        if page_type == 'home':
            # الصفحة الرئيسية
            if user_id:
                recommendations['for_you'] = self.get_recommendations(
                    user_id, 
                    n_recommendations=12
                )
            recommendations['trending'] = self._get_trending_products(12)
            recommendations['new_arrivals'] = self._get_new_products(12)
            
        elif page_type == 'product':
            # صفحة المنتج
            product_id = kwargs.get('product_id')
            recommendations['similar_products'] = self.cb_model.get_similar_products(
                product_id, 
                n_recommendations=8
            )
            recommendations['customers_also_bought'] = self._get_frequently_bought_together(
                product_id, 
                n_recommendations=8
            )
            
        elif page_type == 'cart':
            # صفحة عربة التسوق
            cart_items = kwargs.get('cart_items', [])
            recommendations['complete_your_look'] = self._get_complementary_products(
                cart_items, 
                n_recommendations=6
            )
            
        elif page_type == 'checkout':
            # صفحة الدفع
            recommendations['last_minute_deals'] = self._get_quick_add_items(6)
        
        return recommendations
    
    def _get_trending_products(self, n_products=10):
        """الحصول على المنتجات الأكثر رواجاً"""
        query = f"""
        SELECT 
            p.product_id,
            p.product_name,
            p.category,
            p.brand,
            p.price,
            p.image_url,
            COUNT(e.event_id) as popularity
        FROM `{self.project_id}.{self.dataset_name}.products` p
        JOIN `{self.project_id}.{self.dataset_name}.user_events` e
        ON p.product_id = e.product_id
        WHERE e.timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
        AND p.stock > 0
        GROUP BY p.product_id, p.product_name, p.category, p.brand, p.price, p.image_url
        ORDER BY popularity DESC
        LIMIT {n_products}
        """
        
        df = self.client.query(query).to_dataframe()
        return df.to_dict('records')
    
    def _get_new_products(self, n_products=10):
        """الحصول على أحدث المنتجات"""
        query = f"""
        SELECT 
            product_id,
            product_name,
            category,
            brand,
            price,
            image_url
        FROM `{self.project_id}.{self.dataset_name}.products`
        WHERE stock > 0
        ORDER BY created_at DESC
        LIMIT {n_products}
        """
        
        df = self.client.query(query).to_dataframe()
        return df.to_dict('records')
    
    def _get_frequently_bought_together(self, product_id, n_recommendations=5):
        """الحصول على المنتجات التي يتم شراؤها معاً"""
        query = f"""
        WITH target_purchases AS (
            SELECT DISTINCT user_id
            FROM `{self.project_id}.{self.dataset_name}.purchases`
            WHERE product_id = '{product_id}'
        )
        SELECT 
            p.product_id,
            p.product_name,
            p.price,
            p.image_url,
            COUNT(*) as frequency
        FROM `{self.project_id}.{self.dataset_name}.purchases` pur
        JOIN `{self.project_id}.{self.dataset_name}.products` p
        ON pur.product_id = p.product_id
        WHERE pur.user_id IN (SELECT user_id FROM target_purchases)
        AND pur.product_id != '{product_id}'
        AND p.stock > 0
        GROUP BY p.product_id, p.product_name, p.price, p.image_url
        ORDER BY frequency DESC
        LIMIT {n_recommendations}
        """
        
        df = self.client.query(query).to_dataframe()
        return df.to_dict('records')
    
    def _get_complementary_products(self, cart_items, n_recommendations=5):
        """الحصول على منتجات مكملة لما في السلة"""
        if not cart_items:
            return []
        
        all_recommendations = {}
        for item_id in cart_items:
            similar = self.cb_model.get_similar_products(item_id, n_recommendations * 2)
            for rec in similar:
                pid = rec['product_id']
                if pid not in cart_items:  # تجنب المنتجات الموجودة في السلة
                    score = rec.get('similarity_score', 0)
                    all_recommendations[pid] = all_recommendations.get(pid, 0) + score
        
        sorted_recs = sorted(all_recommendations.items(), key=lambda x: x[1], reverse=True)
        return self._enrich_with_product_data(sorted_recs[:n_recommendations])
    
    def _get_quick_add_items(self, n_products=5):
        """منتجات سريعة الإضافة عند الدفع"""
        query = f"""
        SELECT 
            product_id,
            product_name,
            price,
            image_url
        FROM `{self.project_id}.{self.dataset_name}.products`
        WHERE price < 50
        AND stock > 10
        ORDER BY RAND()
        LIMIT {n_products}
        """
        
        df = self.client.query(query).to_dataframe()
        return df.to_dict('records')
    
    def save_all_models(self, directory='./models'):
        """
        حفظ جميع النماذج
        
        Args:
            directory: المجلد لحفظ النماذج
        """
        import os
        os.makedirs(directory, exist_ok=True)
        
        print(f"جاري حفظ جميع النماذج في: {directory}")
        
        self.cf_model.save_model(f"{directory}/collaborative_filtering_model.pkl")
        self.cb_model.save_model(f"{directory}/content_based_model.pkl")
        
        # حفظ معلومات المحرك الهجين
        hybrid_config = {
            'cf_weight': self.cf_weight,
            'cb_weight': self.cb_weight,
            'project_id': self.project_id,
            'dataset_name': self.dataset_name
        }
        
        with open(f"{directory}/hybrid_config.pkl", 'wb') as f:
            pickle.dump(hybrid_config, f)
        
        print("تم حفظ جميع النماذج بنجاح!")
    
    def load_all_models(self, directory='./models'):
        """
        تحميل جميع النماذج المحفوظة
        
        Args:
            directory: المجلد الذي يحتوي على النماذج
        """
        print(f"جاري تحميل جميع النماذج من: {directory}")
        
        self.cf_model.load_model(f"{directory}/collaborative_filtering_model.pkl")
        self.cb_model.load_model(f"{directory}/content_based_model.pkl")
        
        with open(f"{directory}/hybrid_config.pkl", 'rb') as f:
            hybrid_config = pickle.load(f)
        
        self.cf_weight = hybrid_config['cf_weight']
        self.cb_weight = hybrid_config['cb_weight']
        
        print("تم تحميل جميع النماذج بنجاح!")


# مثال على الاستخدام الكامل
if __name__ == "__main__":
    # استبدل بقيمك الفعلية
    PROJECT_ID = "YOUR_PROJECT_ID"
    DATASET_NAME = "percepta_ai_data"
    
    # إنشاء المحرك الهجين
    engine = HybridRecommendationEngine(PROJECT_ID, DATASET_NAME)
    
    # تدريب جميع النماذج
    engine.train_all_models()
    
    # حفظ النماذج
    engine.save_all_models()
    
    # الحصول على توصيات
    recommendations = engine.get_recommendations("user_123", n_recommendations=10)
    print("\nالتوصيات للمستخدم:")
    for rec in recommendations:
        print(f"- {rec['product_name']}: {rec['recommendation_score']:.3f}")
    
    # توصيات للصفحة الرئيسية
    home_recommendations = engine.get_recommendations_for_page('home', user_id='user_123')
    print("\nتوصيات الصفحة الرئيسية:")
    print(f"- لك خصيصاً: {len(home_recommendations.get('for_you', []))} منتج")
    print(f"- رائج الآن: {len(home_recommendations.get('trending', []))} منتج")

