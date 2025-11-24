import json
import numpy as np
from datetime import datetime
from sqlalchemy import create_engine, text
from config import config
import pandas as pd

class UserFeatureManager:
    def __init__(self):
        self.engine = create_engine(config.SQLALCHEMY_DATABASE_URI)
    
    def get_user_features(self, user_id: str) -> np.ndarray:
        """从数据库获取用户特征向量"""
        with self.engine.connect() as conn:
            result = conn.execute(
                text("SELECT feature_vector FROM user_features WHERE user_id = :user_id"),
                {"user_id": user_id}
            ).fetchone()
            
            if result:
                return np.array(json.loads(result[0]))
            return None
    
    def update_user_features(self, user_id: str, attraction_vector: np.ndarray, decay_factor: float = 0.9):
        """
        更新用户特征向量(带时间衰减)
        :param user_id: 用户ID
        :param attraction_vector: 当前点击景点的特征向量
        :param decay_factor: 历史特征衰减系数(0-1)
        """
        current_time = datetime.now()
        current_vector = attraction_vector
        
        # 获取现有特征
        existing_features = self.get_user_features(user_id)
        
        if existing_features is not None:
            # 应用时间衰减
            current_vector = decay_factor * existing_features + attraction_vector
        
        # 归一化
        norm = np.linalg.norm(current_vector)
        if norm > 0:
            current_vector = current_vector / norm
        
        # 更新数据库
        with self.engine.connect() as conn:
            conn.execute(
                text("""
                INSERT INTO user_features (user_id, feature_vector, last_updated, click_count)
                VALUES (:user_id, :feature_vector, :last_updated, 1)
                ON DUPLICATE KEY UPDATE
                    feature_vector = VALUES(feature_vector),
                    last_updated = VALUES(last_updated),
                    click_count = click_count + 1
                """),
                {
                    "user_id": user_id,
                    "feature_vector": json.dumps(current_vector.tolist()),
                    "last_updated": current_time
                }
            )
            conn.commit()
    
    def get_or_initialize_features(self, user_id: str, preferences: str = '', feature_engineer=None) -> np.ndarray:
        """
        获取或初始化用户特征向量
        :param user_id: 用户ID
        :param preferences: 用户偏好文本(用于新用户)
        :param feature_engineer: FeatureEngineer实例
        :return: 用户特征向量
        """
        features = self.get_user_features(user_id)
        
        if features is not None:
            return features
        
        # 新用户处理
        if preferences and feature_engineer:
            # 使用显式偏好初始化
            return feature_engineer.transform_text_features(pd.Series([preferences]))[0]
        
        # 返回空向量
        return np.zeros(feature_engineer.tfidf.get_feature_names_out().shape[0])