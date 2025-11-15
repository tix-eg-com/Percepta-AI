"""
نموذج التصفية القائمة على المحتوى (Content-Based Filtering)
يوصي بمنتجات مشابهة بناءً على خصائص المنتجات
"""

import pandas as pd
import numpy as np
from google.cloud import bigquery
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle


class ContentBasedFilteringModel:
    def __init__(self, project_id, dataset_name):
        """
        تهيئة النموذج
        
        Args:
            project_id: معرف مشروع Google Cloud
            dataset_name: اسم BigQuery dataset
        """
        self.project_id = project_id
        self.dataset_name = dataset_name
        self.client = bigquery.Client(project=project_id)
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            stop_words='english'
        )
        self.product_features = None
        self.similarity_matrix = None
        self.product_ids = []
        
    def load_products_from_bigquery(self):
        """
        تحميل بيانات المنتجات من BigQuery
        
        Returns:
            DataFrame: بيانات المنتجات
        """
        query = f"""
        SELECT 
            product_id,
            product_name,
            category,
            brand,
            description,
            price
        FROM `{self.project_id}.{self.dataset_name}.products`
        WHERE stock > 0
        """
        
        print("جاري تحميل بيانات المنتجات...")
        df = self.client.query(query).to_dataframe()
        print(f"تم تحميل {len(df)} منتج")
        return df
    
    def create_product_features(self, df):
        """
        إنشاء ميزات المنتجات من الأوصاف والفئات
        
        Args:
            df: DataFrame يحتوي على بيانات المنتجات
            
        Returns:
            matrix: مصفوفة الميزات
        """
        print("جاري إنشاء ميزات المنتجات...")
        
        # دمج جميع النصوص ذات الصلة
        df['combined_features'] = (
            df['product_name'].fillna('') + ' ' +
            df['category'].fillna('') + ' ' +
            df['brand'].fillna('') + ' ' +
            df['description'].fillna('')
        )
        
        # تحويل النصوص إلى ميزات رقمية باستخدام TF-IDF
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(df['combined_features'])
        
        self.product_ids = df['product_id'].tolist()
        print(f"حجم مصفوفة الميزات: {tfidf_matrix.shape}")
        
        return tfidf_matrix
    
    def calculate_similarity(self, tfidf_matrix):
        """
        حساب التشابه بين جميع المنتجات
        
        Args:
            tfidf_matrix: مصفوفة TF-IDF
            
        Returns:
            matrix: مصفوفة التشابه
        """
        print("جاري حساب التشابه بين المنتجات...")
        similarity_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)
        print("تم حساب التشابه بنجاح!")
        return similarity_matrix
    
    def train(self):
        """
        تدريب نموذج التصفية القائمة على المحتوى
        """
        print("=" * 50)
        print("بدء تدريب نموذج التصفية القائمة على المحتوى")
        print("=" * 50)
        
        # تحميل البيانات
        df = self.load_products_from_bigquery()
        
        # إنشاء الميزات
        tfidf_matrix = self.create_product_features(df)
        
        # حساب التشابه
        self.similarity_matrix = self.calculate_similarity(tfidf_matrix)
        
        print("تم التدريب بنجاح!")
        return self
    
    def get_similar_products(self, product_id, n_recommendations=10):
        """
        الحصول على منتجات مشابهة لمنتج معين
        
        Args:
            product_id: معرف المنتج
            n_recommendations: عدد التوصيات المطلوبة
            
        Returns:
            list: قائمة بالمنتجات المشابهة
        """
        if product_id not in self.product_ids:
            print(f"المنتج {product_id} غير موجود في قاعدة البيانات")
            return []
        
        # العثور على مؤشر المنتج
        product_idx = self.product_ids.index(product_id)
        
        # الحصول على درجات التشابه لهذا المنتج
        similarity_scores = self.similarity_matrix[product_idx]
        
        # ترتيب المنتجات حسب التشابه (تنازلياً)
        similar_indices = np.argsort(similarity_scores)[::-1]
        
        # استبعاد المنتج نفسه والحصول على أفضل N منتج
        similar_indices = similar_indices[1:n_recommendations+1]
        
        # إنشاء قائمة التوصيات
        recommendations = [
            {
                'product_id': self.product_ids[idx],
                'similarity_score': float(similarity_scores[idx])
            }
            for idx in similar_indices
        ]
        
        return recommendations
    
    def get_recommendations_for_user(self, user_id, n_recommendations=10):
        """
        الحصول على توصيات لمستخدم بناءً على سجل تصفحه
        
        Args:
            user_id: معرف المستخدم
            n_recommendations: عدد التوصيات المطلوبة
            
        Returns:
            list: قائمة بالمنتجات الموصى بها
        """
        # الحصول على المنتجات التي تفاعل معها المستخدم مؤخراً
        query = f"""
        SELECT DISTINCT product_id
        FROM `{self.project_id}.{self.dataset_name}.user_events`
        WHERE user_id = '{user_id}'
        AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
        ORDER BY timestamp DESC
        LIMIT 5
        """
        
        df = self.client.query(query).to_dataframe()
        
        if df.empty:
            print(f"لا توجد بيانات تصفح للمستخدم {user_id}")
            return []
        
        # جمع المنتجات المشابهة لكل منتج تفاعل معه المستخدم
        all_recommendations = {}
        
        for product_id in df['product_id']:
            similar_products = self.get_similar_products(product_id, n_recommendations)
            for rec in similar_products:
                pid = rec['product_id']
                score = rec['similarity_score']
                if pid in all_recommendations:
                    all_recommendations[pid] += score
                else:
                    all_recommendations[pid] = score
        
        # ترتيب التوصيات حسب الدرجة
        sorted_recommendations = sorted(
            all_recommendations.items(),
            key=lambda x: x[1],
            reverse=True
        )[:n_recommendations]
        
        return [
            {'product_id': pid, 'score': float(score)}
            for pid, score in sorted_recommendations
        ]
    
    def save_model(self, filepath):
        """
        حفظ النموذج المدرب
        
        Args:
            filepath: مسار حفظ النموذج
        """
        print(f"جاري حفظ النموذج في: {filepath}")
        model_data = {
            'tfidf_vectorizer': self.tfidf_vectorizer,
            'similarity_matrix': self.similarity_matrix,
            'product_ids': self.product_ids
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        print("تم حفظ النموذج بنجاح!")
    
    def load_model(self, filepath):
        """
        تحميل نموذج محفوظ
        
        Args:
            filepath: مسار النموذج المحفوظ
        """
        print(f"جاري تحميل النموذج من: {filepath}")
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.tfidf_vectorizer = model_data['tfidf_vectorizer']
        self.similarity_matrix = model_data['similarity_matrix']
        self.product_ids = model_data['product_ids']
        print("تم تحميل النموذج بنجاح!")


# مثال على الاستخدام
if __name__ == "__main__":
    # استبدل هذه القيم بقيمك الفعلية
    PROJECT_ID = "YOUR_PROJECT_ID"
    DATASET_NAME = "percepta_ai_data"
    
    # إنشاء وتدريب النموذج
    cb_model = ContentBasedFilteringModel(PROJECT_ID, DATASET_NAME)
    cb_model.train()
    
    # حفظ النموذج
    cb_model.save_model("content_based_model.pkl")
    
    # الحصول على منتجات مشابهة
    similar = cb_model.get_similar_products("product_456", n_recommendations=10)
    print("منتجات مشابهة:", similar)

