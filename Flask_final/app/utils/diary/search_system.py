# -*- coding: utf-8 -*-
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import jieba
from collections import defaultdict
import math
import sys
import io
from urllib.parse import quote_plus

Base = declarative_base()

class Diary(Base):
    __tablename__ = 'diary'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger)
    title = Column(String(255))
    content = Column(Text)
    created_at = Column(DateTime)
    image_url = Column(String(500))
    spots = Column(String(1000))
    hot = Column(Integer)
    rating = Column(Float)
    content_zip = Column(String(1000))  # 压缩后的内容

class DiarySearchEngine:
    def __init__(self, db_url):
        self.engine = create_engine(db_url)
        self.Session = sessionmaker(bind=self.engine)
        
        # 索引结构
        self.title_index = defaultdict(dict)    # {term: {doc_id: tf}}
        self.content_index = defaultdict(dict) 
        self.spots_index = defaultdict(set)    # {spot: {doc_id1, doc_id2}}
        self.doc_stats = {}                    # {doc_id: {"rating": 4.5, "hot": 100}}
        
        self.build_index()

    def build_index(self):
        """构建所有索引（标题、内容、目的地）"""
        session = self.Session()
        try:
            diaries = session.query(Diary).all()
            for diary in diaries:
                self._index_diary(diary)
        finally:
            session.close()


    def _index_diary(self, diary):
        """索引单篇日记"""
        doc_id = diary.id
        
        # 索引标题和内容
        for term in jieba.cut(diary.title):
            self.title_index[term][doc_id] = self.title_index[term].get(doc_id, 0) + 1
        for term in jieba.cut(diary.content):
            self.content_index[term][doc_id] = self.content_index[term].get(doc_id, 0) + 1
        
        # 索引目的地（spots）
        if diary.spots:
            for spot in diary.spots.split(","):
                clean_spot = spot.strip()
                if clean_spot:
                    self.spots_index[clean_spot].add(doc_id)
        
        # 存储评分和热度
        self.doc_stats[doc_id] = {
            "rating": float(diary.rating) if diary.rating else 0.0,
            "hot": int(diary.hot) if diary.hot else 0
        }
    def refresh_index(self):
        """增量更新索引：只处理新增/修改的日记"""
        session = self.Session()
        try:
            # 获取数据库中所有日记ID
            db_ids = set(d[0] for d in session.query(Diary.id).all())
            
            # 获取当前索引中的ID
            indexed_ids = set(self.doc_stats.keys())
            
            # 处理需要删除的日记（数据库已不存在）
            for doc_id in indexed_ids - db_ids:
                self._remove_diary(doc_id)
            
            # 处理需要新增/更新的日记
            for doc_id in db_ids - indexed_ids:
                diary = session.get(Diary, doc_id)
                if diary:
                    self.add_diary(diary)
            
        finally:
            session.close()
    def search_by_content(self, query, top_n=10):
        """
        常规搜索：基于标题和内容的相关性
        :param query: 搜索关键词
        :param top_n: 返回结果数量
        """
        query_terms = list(jieba.cut(query))
        scores = defaultdict(float)
        
        # 计算相关性得分（标题70% + 内容30%）
        for term in query_terms:
            for doc_id, tf in self.title_index.get(term, {}).items():
                scores[doc_id] += 0.7 * (1 + math.log(tf))
            for doc_id, tf in self.content_index.get(term, {}).items():
                scores[doc_id] += 0.3 * (1 + math.log(tf))
        
        return self._get_ranked_results(scores, top_n)

    def search_by_spot(self, spot, top_n=10):
        """
        目的地搜索：基于地点+评分/热度筛选
        :param spot: 目标地点（如"北京"）
        :param top_n: 返回结果数量
        """
        matched_ids = self.spots_index.get(spot, set())
        scored_ids = {}
        
        # 根据评分和热度计算得分
        for doc_id in matched_ids:
            stats = self.doc_stats.get(doc_id, {})
            scored_ids[doc_id] = 0.6 * stats["rating"] + 0.4 * math.log(stats["hot"] + 1)
        
        return self._get_ranked_results(scored_ids, top_n)

    def _get_ranked_results(self, scored_docs, top_n):
        """通用结果排序和格式化"""
        session = self.Session()
        try:
            # 按得分排序
            sorted_ids = sorted(scored_docs.items(), key=lambda x: -x[1])[:top_n]
            
            # 获取完整信息
            results = []
            for doc_id, score in sorted_ids:
                diary = session.get(Diary, doc_id)
                if diary:
                    results.append({
                        "id": diary.id,
                        "title": diary.title,
                        "spots": diary.spots,
                        "rating": diary.rating,
                        "hot": diary.hot,
                        "score": round(score, 2),
                        "image_url": diary.image_url,
                        "content_zip": diary.content_zip[:1000],  # 仅返回前1000字符
                        "created_at": diary.created_at.isoformat() if diary.created_at else None,
                        "user_id": diary.user_id
                    })
            return results
        finally:
            session.close()

    def add_diary(self, diary):
        """新增或更新日记索引"""
        doc_id = diary.id
        
        # 先清除旧索引（如果是更新操作）
        self._remove_diary(doc_id)
        
        # 重新索引
        self._index_diary(diary)

    def _remove_diary(self, doc_id):
        """从所有索引中移除指定日记"""
        # 从标题和内容索引中移除
        for index in [self.title_index, self.content_index]:
            for term in list(index.keys()):
                if doc_id in index[term]:
                    del index[term][doc_id]
                    if not index[term]:  # 清理空term
                        del index[term]
        
        # 从目的地索引中移除
        for spot in list(self.spots_index.keys()):
            if doc_id in self.spots_index[spot]:
                self.spots_index[spot].remove(doc_id)
                if not self.spots_index[spot]:  # 清理空spot
                    del self.spots_index[spot]
        
        # 移除统计信息
        self.doc_stats.pop(doc_id, None)

    def recommend_diaries(self, top_n=10):
        """
        推荐日记：按1:2比例混合新发布日记和高质量日记
        :param top_n: 返回结果数量
        :return: 推荐结果列表
        """
        session = self.Session()
        try:
            # 计算高质量日记和新发布日记的数量
            new_count = max(1, top_n // 3)  # 新日记占1/3
            quality_count = top_n - new_count  # 高质量日记占2/3
        
            # 获取新发布的日记（按创建时间降序）
            new_diaries = session.query(Diary).order_by(Diary.created_at.desc()).limit(new_count).all()
        
            # 获取高质量的日记（按评分和热度加权排序）
            quality_diaries = session.query(Diary).order_by(
                (0.6 * Diary.rating + 0.4 * Diary.hot).desc()
            ).limit(quality_count).all()
        
            # 合并结果
            combined = new_diaries + quality_diaries
        
            # 格式化结果
            results = []
            for diary in combined:
                # 计算得分用于排序
                if diary in new_diaries:
                    score = 1.0  # 新日记得分
                else:
                    score = 0.6 * (diary.rating or 0) + 0.4 * math.log((diary.hot or 0) + 1)

                results.append({
                    "id": diary.id,
                    "title": diary.title,
                    "spots": diary.spots,
                    "rating": diary.rating,
                    "hot": diary.hot,
                    "score": round(score, 2),
                    "image_url": diary.image_url,
                    "created_at": diary.created_at.isoformat() if diary.created_at else None,
                    "is_new": diary in new_diaries,  # 标记是否为新日记
                    "content_zip": diary.content_zip[:1000],  # 仅返回前1000字符
                    "user_id":diary.user_id
                })
        
            # 按得分降序排序
            results.sort(key=lambda x: -x['score'])
            return results[:top_n]  # 确保不超过请求数量
        finally:
            session.close()