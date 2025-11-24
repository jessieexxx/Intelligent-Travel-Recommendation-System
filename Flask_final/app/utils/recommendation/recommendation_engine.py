import numpy as np
import pandas as pd
from typing import Dict, Tuple

class RecommendationEngine:
    def __init__(self, content_weight: float = 0.6, 
                 pop_weight: float = 0.2, 
                 rating_weight: float = 0.2):
        self.weights = {
            'content': content_weight,
            'pop': pop_weight,
            'rating': rating_weight
        }
    
    def calculate_similarity(self, user_vector: np.ndarray, 
                           spot_vectors: np.ndarray) -> np.ndarray:
        """
        计算用户向量与所有景点向量的余弦相似度
        :param user_vector: 用户特征向量
        :param spot_vectors: 景点特征向量矩阵
        :return: 相似度数组
        """
        # 向量化计算提升效率
        user_norm = np.linalg.norm(user_vector)
        spot_norms = np.linalg.norm(spot_vectors, axis=1)
        
        dot_products = np.dot(spot_vectors, user_vector)
        norms = spot_norms * user_norm
        
        # 处理除零情况
        similarities = np.divide(
            dot_products, 
            norms, 
            out=np.zeros_like(dot_products), 
            where=norms != 0
        )
        
        return similarities
    
    def generate_recommendations(self, user_vector: np.ndarray,
                               spots_df: pd.DataFrame,
                               spot_vectors: np.ndarray,
                               top_n: int = 3) -> pd.DataFrame:
        """
        生成推荐结果
        :param user_vector: 用户特征向量
        :param spots_df: 景点数据DataFrame
        :param spot_vectors: 景点特征向量矩阵
        :param top_n: 返回推荐数量
        :return: 推荐结果DataFrame
        """
        # 计算相似度
        similarities = self.calculate_similarity(user_vector, spot_vectors)
        
        # 创建结果副本
        results = spots_df.copy()
        results['content_similarity'] = similarities
        
        # 计算综合得分
        results['composite_score'] = (
            self.weights['content'] * results['content_similarity'] +
            self.weights['pop'] * results['norm_popularity'] +
            self.weights['rating'] * results['norm_rating']
        )
        
        # 排序并返回TopN
        return results.sort_values('composite_score', ascending=False).head(top_n)
    
    def recommend_for_new_user(self, spots_df: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
        """
        新用户推荐(仅基于热度+评分)
        :param spots_df: 景点数据DataFrame
        :param top_n: 返回推荐数量
        :return: 推荐结果DataFrame
        """
        results = spots_df.copy()
        results['content_similarity'] = 0.0  # 新增默认列
        results['composite_score'] = (
            0.5 * results['norm_popularity'] +
            0.5 * results['norm_rating']
        )
        return results.sort_values('composite_score', ascending=False).head(top_n)


        
