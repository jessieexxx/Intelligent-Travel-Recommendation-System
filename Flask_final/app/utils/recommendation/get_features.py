import pandas as pd
from sqlalchemy import create_engine, text
import json
import sys
import io
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text
from .recommendation import FeatureEngineer
import numpy as np


sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
def parse_features(features_json):
    """将JSON格式的特征词解析为空格分隔的字符串"""
    if not features_json:
        return ""
    
    try:
        features_list = json.loads(features_json)
        if isinstance(features_list, list):
            return " ".join(features_list)
        return ""
    except json.JSONDecodeError:
        return features_json  # 如果解析失败，返回原始字符串

def get_features(db_url):
    """从数据库中提取关键词"""
    engine = create_engine(db_url)
    
    with engine.connect() as conn:
        attractions = conn.execute(
            text("SELECT id, name, features, hot,rating,image_url, province, description FROM attractions")
        ).fetchall()

    df = pd.DataFrame(attractions, columns=['spot_id','name','features','popularity','rating','image_url','province','description'])
    # 解析JSON格式的特征词
    df['features'] = df['features'].apply(parse_features)
    return df
        
def get_attraction_vector(attraction_id: int, db_url: str, feature_engineer: FeatureEngineer) -> np.ndarray:
    """
    根据景点ID获取其特征向量
    :param attraction_id: 景点ID
    :param db_url: 数据库连接URL
    :param feature_engineer: 已训练的FeatureEngineer实例
    :return: 景点特征向量(numpy数组)
    """
    engine = create_engine(db_url)
    
    with engine.connect() as conn:
        # 获取该景点的特征文本
        result = conn.execute(
            text("SELECT features FROM attractions WHERE id = :attraction_id"),
            {"attraction_id": attraction_id}
        ).fetchone()
        
        if not result:
            raise ValueError(f"景点ID {attraction_id} 不存在")
        
        features_text = result[0]
    
    # 解析特征文本(复用您现有的parse_features函数)
    parsed_features = parse_features(features_text)
    
    # 转换为特征向量
    return feature_engineer.transform_text_features(pd.Series([parsed_features]))[0]