# facility_cache.py
from typing import Dict, List, Optional
from .models import Facility
from .a_star import a_star  # 导入您之前实现的A*算法
from .graph import Graph  # 导入图结构
import heapq
from collections import defaultdict

class FacilityCache:
    def __init__(self, db_url: str, road_graph: Graph):
        self.db_url = db_url
        self.graph = road_graph
        self.facilities: Dict[int, Facility] = {}
        self.amenity_index: Dict[str, List[Facility]] = defaultdict(list)
        self.spatial_index = {}  # 简单空间索引 {(lon, lat): facility}
        
    def load_from_db(self):
        """从数据库加载所有设施到内存"""
        from sqlalchemy import create_engine, text
        
        engine = create_engine(self.db_url)
        with engine.connect() as conn:
            result = conn.execute(
                text("SELECT * FROM multipolygons WHERE amenity IS NOT NULL")
            )
            
            for row in result:
                facility = Facility.from_db_row(row)
                self.facilities[facility.id] = facility
                self.amenity_index[facility.amenity].append(facility)
                
                # 如果有中心点坐标，添加到空间索引
                if facility.center_lon and facility.center_lat:
                    self.spatial_index[(facility.center_lon, facility.center_lat)] = facility
        
        print(f"已加载 {len(self.facilities)} 个设施到内存缓存")
    
    def find_nearby_facilities(
        self,
        current_lon: float,
        current_lat: float,
        radius: float = 500.0,  # 默认500米范围
        amenity_filter: Optional[str] = None,
        max_results: int = 10
    ) -> List[Dict]:
        """
        查找附近的设施并按步行距离排序
        :param current_lon: 当前经度
        :param current_lat: 当前纬度
        :param radius: 搜索半径(米)
        :param amenity_filter: 设施类型过滤
        :param max_results: 最大返回结果数
        :return: 排序后的设施列表
        """
        # 1. 初步筛选符合条件的设施
        candidates = self._get_candidates(current_lon, current_lat, radius, amenity_filter)
        
        # 2. 计算步行距离并排序
        ranked_facilities = []
        current_coord = [current_lon, current_lat]
        
        for facility in candidates:
            # 使用中心点作为设施坐标
            facility_coord = [facility.center_lon, facility.center_lat]
            
            try:
                # 调用A*算法计算步行距离
                path, distance = a_star(
                    self.graph,
                    current_coord,
                    facility_coord,
                    mode=2,  # 时间/距离模式
                    allowed_vehicles=['walking']  # 仅步行
                )
                
                if distance <= radius:
                    heapq.heappush(ranked_facilities, (distance, facility))
                    
                    # 维持堆大小以优化性能
                    if len(ranked_facilities) > max_results * 2:
                        heapq.heappop(ranked_facilities)
                        
            except Exception as e:
                print(f"路径计算失败 {facility.name}: {str(e)}")
                continue
        
        # 3. 提取并格式化结果
        results = []
        for distance, facility in sorted(ranked_facilities, key=lambda x: x[0])[:max_results]:
            results.append({
                'id': facility.id,
                'name': facility.name,
                'amenity': facility.amenity,
                'distance': round(distance, 1),
                'coordinates': [facility.center_lon, facility.center_lat],
                'tags': facility.tags
            })
        
        return results
    
    def _get_candidates(
        self,
        current_lon: float,
        current_lat: float,
        radius: float,
        amenity_filter: Optional[str]
    ) -> List[Facility]:
        """初步筛选候选设施"""
        # 如果有类型过滤，直接从类型索引获取
        if amenity_filter:
            return self.amenity_index.get(amenity_filter, [])
        
        # 否则从空间索引筛选附近的设施
        candidates = []
        for (lon, lat), facility in self.spatial_index.items():
            # 简单直线距离筛选(后续会用A*精确计算)
            if self._haversine_distance(current_lon, current_lat, lon, lat) <= radius * 1.5:
                candidates.append(facility)
        return candidates
    
    @staticmethod
    def _haversine_distance(lon1, lat1, lon2, lat2) -> float:
        """计算两个经纬度坐标之间的直线距离(单位:米)"""
        from math import radians, sin, cos, sqrt, atan2
        
        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        return 6371000 * 2 * atan2(sqrt(a), sqrt(1-a))  # 地球半径6371km