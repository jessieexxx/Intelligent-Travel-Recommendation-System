# -*- coding: utf-8 -*-
from pypinyin import lazy_pinyin
from Levenshtein import distance as levenshtein_distance
from collections import defaultdict
import sys
import json
import io
from sqlalchemy import Column, Integer, String, Text, Numeric, JSON, DateTime
from sqlalchemy.sql import func
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

# 定义Base类
Base = declarative_base()


sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class Attraction(Base):
    __tablename__ = 'attractions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    rating = Column(Numeric(2, 1), server_default="0.0")
    province = Column(String(50))
    features = Column(JSON)
    image_url = Column(String(255), nullable=True)
    hot = Column(Integer, default=0)

class AttractionSearch:
    def __init__(self, db_url):
        self.engine = create_engine(db_url)
        self.Session = sessionmaker(bind=self.engine)
        
        # 内存缓存名称和ID
        self.refresh_name_cache()
    
    def refresh_name_cache(self):
        """刷新内存中的名称缓存"""
        session = self.Session()
        attractions = session.query(Attraction).all()
        print(f"🔍 从数据库加载了 {len(attractions)} 个景点名称到缓存")
        self.name_cache = {att.id: att.name for att in attractions}
        session.close()

    
    def fuzzy_search_name(self, query):
        """内存模糊搜索景点名称"""
        query_py = ''.join(lazy_pinyin(query))
        results = []
        
        for att_id, name in self.name_cache.items():
            # 使用n-gram+编辑距离算法
            name_score = self._calculate_similarity(query, name)
            py_score = self._calculate_similarity(query_py, ''.join(lazy_pinyin(name)))
            total_score = 0.7 * name_score + 0.3 * py_score
            
            if total_score > 0.1:  # 相似度阈值
                results.append({
                    "attraction_id": att_id,
                    "name": name,
                    "score": total_score,
                    "match_type": "name"
                })
        
        return sorted(results, key=lambda x: -x["score"])
    
    @staticmethod
    def _calculate_similarity(query, target):
        """计算查询字符串和目标字符串的相似度得分"""
        # 计算编辑距离相似度
        lev_dist = levenshtein_distance(query, target)
        max_len = max(len(query), len(target))
        lev_sim = 1 - (lev_dist / max_len) if max_len > 0 else 0
    
        # 计算n-gram相似度（2-gram）
        query_grams = set(query[i:i+2] for i in range(len(query)-1))
        target_grams = set(target[i:i+2] for i in range(len(target)-1))
    
        # Jaccard相似度
        intersection = query_grams & target_grams
        union = query_grams | target_grams
        gram_sim = len(intersection) / len(union) if union else 0
    
        # 综合得分（可调整权重）
        return 0.7 * lev_sim + 0.3 * gram_sim
    
    def exact_match_features(self, query):
        """数据库精确匹配关键词"""
        session = self.Session()
        try:
            # 使用 JSON_CONTAINS 函数直接查询
            results = session.query(Attraction).filter(
                text(f"JSON_CONTAINS(features, :query)").bindparams(query=json.dumps([query]))
            ).all()
        
            return [{
                "attraction_id": att.id,
                "name": att.name,
                "score": 1.0,
                "match_type": "feature"
            } for att in results]
        finally:
            session.close()

    
    def combined_search(self, query, province=None, min_rating=0):
        """综合搜索，支持地区筛选和评分筛选"""
        session = self.Session()
        print(f"\n🔎 开始搜索: '{query}' (省份: {province}, 最低评分: {min_rating})")
        try:
            # 1. 名称模糊搜索
            name_results = self.fuzzy_search_name(query)
            
            # 2. 特征精确匹配
            feature_results = self.exact_match_features(query)
            
            print(f"找到 {len(name_results)} 个名称匹配结果")
            print(f"找到 {len(feature_results)} 个特征匹配结果")

            # 3. 合并结果
            combined = {}
            for result in name_results + feature_results:
                att_id = result["attraction_id"]
                if att_id not in combined or result["score"] > combined[att_id]["score"]:
                    combined[att_id] = result
            
            # 4. 获取完整信息并筛选
            final_results = []
            for att_id, result in combined.items():
                att = session.query(Attraction).get(att_id)
                
                # 应用筛选条件
                if (province is None or att.province == province) and \
                   att.rating >= min_rating:
                    
                    final_results.append({
                        **result,
                        "description": att.description,
                        "rating": float(att.rating),
                        "hot": att.hot,
                        "location": f"{att.province}",
                        "image_url": att.image_url if att.image_url else None
                    })
            print(f"合并后得到 {len(final_results)} 个最终结果")
            return sorted(final_results, key=lambda x: -x["score"])

        finally:
            session.close()
    
    
        pass

    
def inspect_features_data(db_url):
    engine = create_engine(db_url)
    with engine.connect() as conn:
        # 查看前5条记录的features
        results = conn.execute(text("SELECT id, name, features FROM attractions LIMIT 5")).fetchall()
        print("\n🔍 Features数据样本检查:")
        for row in results:
            print(f"ID: {row[0]}, 名称: {row[1]}, 特征: {row[2]} (类型: {type(row[2])})")
