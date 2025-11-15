"""
نموذج التصفية التعاونية (Collaborative Filtering)
يوصي بمنتجات بناءً على سلوك المستخدمين المشابهين
"""

import pandas as pd
import numpy as np
from google.cloud import bigquery
from implicit.als import AlternatingLeastSquares
from scipy.sparse import csr_matrix
import pickle
import os


class CollaborativeFilteringModel:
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
        self.model = AlternatingLeastSquares(
            factors=100,  # عدد الميزات الخفية
            regularization=0.01,
            iterations=50,
            calculate_training_loss=True
        )
        self.user_mapping = {}
        self.product_mapping = {}
        self.interaction_matrix = None
        
    def load_data_from_bigquery(self):
        """
        تحميل البيانات من BigQuery
        
        Returns:
            DataFrame: بيانات تفاعلات المستخدمين مع المنتجات
        """
        query = f"""
        SELECT 
            user_id,
            product_id,
            COUNT(*) as interaction_count,
            SUM(CASE WHEN event_type = 'purchase' THEN 5 ELSE 1 END) as weight
        FROM `{self.project_id}.{self.dataset_name}.user_events`
        WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY)
        GROUP BY user_id, product_id
        """
        
        print("جاري تحميل البيانات من BigQuery...")
        df = self.client.query(query).to_dataframe()
        print(f"تم تحميل {len(df)} سجل تفاعل")
        return df
    
    def prepare_data(self, df):
        """
        تحويل البيانات إلى مصفوفة متناثرة (Sparse Matrix)
        
        Args:
            df: DataFrame يحتوي على بيانات التفاعلات
            
        Returns:
            csr_matrix: مصفوفة متناثرة للتدريب
        """
        print("جاري تحضير البيانات للتدريب...")
        
        # إنشاء خرائط للمستخدمين والمنتجات
        unique_users = df['user_id'].unique()
        unique_products = df['product_id'].unique()
        
        self.user_mapping = {user: idx for idx, user in enumerate(unique_users)}
        self.product_mapping = {product: idx for idx, product in enumerate(unique_products)}
        
        # عكس الخرائط للبحث السريع
        self.reverse_user_mapping = {idx: user for user, idx in self.user_mapping.items()}
        self.reverse_product_mapping = {idx: product for product, idx in self.product_mapping.items()}
        
        # تحويل إلى مؤشرات رقمية
        df['user_idx'] = df['user_id'].map(self.user_mapping)
        df['product_idx'] = df['product_id'].map(self.product_mapping)
        
        # إنشاء مصفوفة متناثرة
        interaction_matrix = csr_matrix(
            (df['weight'], (df['user_idx'], df['product_idx'])),
            shape=(len(unique_users), len(unique_products))
        )
        
        print(f"حجم المصفوفة: {interaction_matrix.shape}")
        print(f"عدد المستخدمين: {len(unique_users)}")
        print(f"عدد المنتجات: {len(unique_products)}")
        
        return interaction_matrix
    
    def train(self):
        """
        تدريب نموذج التصفية التعاونية
        """
        print("=" * 50)
        print("بدء تدريب نموذج التصفية التعاونية")
        print("=" * 50)
        
        # تحميل وتحضير البيانات
        df = self.load_data_from_bigquery()
        self.interaction_matrix = self.prepare_data(df)
        
        # تدريب النموذج
        print("جاري تدريب النموذج...")
        self.model.fit(self.interaction_matrix)
        print("تم التدريب بنجاح!")
        
        return self
    
    def get_recommendations(self, user_id, n_recommendations=10):
        """
        الحصول على توصيات لمستخدم معين
        
        Args:
            user_id: معرف المستخدم
            n_recommendations: عدد التوصيات المطلوبة
            
        Returns:
            list: قائمة بمعرفات المنتجات الموصى بها
        """
        if user_id not in self.user_mapping:
            print(f"المستخدم {user_id} غير موجود في البيانات التدريبية")
            return self.get_popular_products(n_recommendations)
        
        user_idx = self.user_mapping[user_id]
        
        # الحصول على التوصيات
        product_indices, scores = self.model.recommend(
            user_idx,
            self.interaction_matrix[user_idx],
            N=n_recommendations,
            filter_already_liked_items=True
        )
        
        # تحويل المؤشرات إلى معرفات المنتجات
        recommended_products = [
            {
                'product_id': self.reverse_product_mapping[idx],
                'score': float(score)
            }
            for idx, score in zip(product_indices, scores)
        ]
        
        return recommended_products
    
    def get_popular_products(self, n_products=10):
        """
        الحصول على المنتجات الأكثر شعبية (كخطة احتياطية)
        
        Args:
            n_products: عدد المنتجات المطلوبة
            
        Returns:
            list: قائمة بالمنتجات الأكثر شعبية
        """
        query = f"""
        SELECT 
            product_id,
            COUNT(*) as popularity
        FROM `{self.project_id}.{self.dataset_name}.user_events`
        WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
        GROUP BY product_id
        ORDER BY popularity DESC
        LIMIT {n_products}
        """
        
        df = self.client.query(query).to_dataframe()
        return [{'product_id': row['product_id'], 'score': float(row['popularity'])} 
                for _, row in df.iterrows()]
    
    def save_model(self, filepath):
        """
        حفظ النموذج المدرب
        
        Args:
            filepath: مسار حفظ النموذج
        """
        print(f"جاري حفظ النموذج في: {filepath}")
        model_data = {
            'model': self.model,
            'user_mapping': self.user_mapping,
            'product_mapping': self.product_mapping,
            'reverse_user_mapping': self.reverse_user_mapping,
            'reverse_product_mapping': self.reverse_product_mapping,
            'interaction_matrix': self.interaction_matrix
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
        
        self.model = model_data['model']
        self.user_mapping = model_data['user_mapping']
        self.product_mapping = model_data['product_mapping']
        self.reverse_user_mapping = model_data['reverse_user_mapping']
        self.reverse_product_mapping = model_data['reverse_product_mapping']
        self.interaction_matrix = model_data.get('interaction_matrix')
        print("تم تحميل النموذج بنجاح!")


# مثال على الاستخدام
if __name__ == "__main__":
    # استبدل هذه القيم بقيمك الفعلية
    PROJECT_ID = "YOUR_PROJECT_ID"
    DATASET_NAME = "percepta_ai_data"
    
    # إنشاء وتدريب النموذج
    cf_model = CollaborativeFilteringModel(PROJECT_ID, DATASET_NAME)
    cf_model.train()
    
    # حفظ النموذج
    cf_model.save_model("collaborative_filtering_model.pkl")
    
    # الحصول على توصيات لمستخدم
    recommendations = cf_model.get_recommendations("user_123", n_recommendations=10)
    print("التوصيات:", recommendations)

