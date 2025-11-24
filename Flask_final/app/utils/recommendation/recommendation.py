import pandas as pd
from .feature_engine import FeatureEngineer
from .recommendation_engine import RecommendationEngine
from .get_features import get_features
from config import config
from flask import current_app
import os
from .user_features import UserFeatureManager
# 初始化推荐系统组件
feature_engineer = FeatureEngineer(max_features=500)
recommender = RecommendationEngine(
    content_weight=0.6,
    pop_weight=0.2,
    rating_weight=0.2
)


# 全局变量（模块级）
feature_engineer = None
spots_df = None
spot_vectors = None
user_feature_manager = None

def initialize_recommendation_system():
    """初始化推荐系统组件"""
    global feature_engineer, spots_df, spot_vectors, user_feature_manager
    # 初始化时传入模型存储路径（建议使用绝对路径）
    models_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models')
    feature_engineer = FeatureEngineer(
        max_features=2000,
        model_dir=models_dir  # 模型将保存在项目根目录的models文件夹
    )
    
    # 获取数据（此时会自动检查是否需要训练新模型）
    spots_df = get_features(current_app.config['SQLALCHEMY_DATABASE_URI'])
    feature_engineer.fit_tfidf(spots_df['features'])  # 自动处理加载/训练
    
    # 后续处理
    spot_vectors = feature_engineer.transform_text_features(spots_df['features'])
    user_feature_manager = UserFeatureManager()
    # 数值归一化
    spots_df = feature_engineer.normalize_features(spots_df, ['popularity', 'rating'])
    # 将关键对象挂载到app上下文
    current_app.feature_engineer = feature_engineer
    current_app.spots_df = spots_df
    current_app.spot_vectors = spot_vectors
    current_app.user_feature_manager = user_feature_manager
    

def get_recommendation_components():
    """获取推荐系统组件"""
    return {
        'feature_engineer': feature_engineer,
        'spots_df': spots_df,
        'spot_vectors': spot_vectors,
        'user_feature_manager': user_feature_manager
    }

def get_recommendations_for_user(user_id, preferences, location='', top_n=5):
    """
    为用户生成推荐
    :param user_id: 用户ID
    :param preferences: 用户偏好关键词，空格分隔
    :param location: 位置筛选
    :param top_n: 返回推荐数量
    :return: 推荐结果DataFrame
    """
    # 筛选位置
    if location:
        filtered_spots = spots_df[spots_df['name'].str.contains(location) | 
                                spots_df['features'].str.contains(location)]
    else:
        filtered_spots = spots_df
    
    # 新用户或没有偏好的用户
    if not preferences:
        return recommender.recommend_for_new_user(filtered_spots, top_n=top_n)
    
    # 有偏好的用户
    user_vector = feature_engineer.transform_text_features(pd.Series([preferences]))[0]
    
    return recommender.generate_recommendations(
        user_vector=user_vector,
        spots_df=filtered_spots,
        spot_vectors=feature_engineer.transform_text_features(filtered_spots['features']),
        top_n=top_n
    )

