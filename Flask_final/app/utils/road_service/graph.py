import json
from collections import defaultdict
from itertools import combinations
from math import radians, sin, cos, sqrt, atan2
from .utils import SPEED_PROFILE

class SpatialIndex:
    """空间索引类，用于快速查找近似坐标节点"""
    def __init__(self, precision=7):
        self.precision = precision  # 坐标精度（小数点后位数）
        self.coord_map = defaultdict(list)  # {(r_lon, r_lat): [node_ids]}
    
    def _round_coord(self, coord):
        """坐标四舍五入到指定精度"""
        return (round(coord[0], self.precision), round(coord[1], self.precision))
    
    def add_node(self, node_id, coord):
        """添加节点到空间索引"""
        key = self._round_coord(coord)
        self.coord_map[key].append(node_id)
    
    def find_candidates(self, coord):
        """查找可能近似匹配的候选节点"""
        key = self._round_coord(coord)
        return self.coord_map.get(key, [])

class Graph:
    def __init__(self):
        self.nodes = {}           # 节点ID: 坐标 {id: [lon, lat]}
        self.edges = defaultdict(dict)  # 邻接表 {id: {neighbor_id: {'time': t, 'distance': d, 'highway_type': h}}}
        self.spatial_index = SpatialIndex()
        self._next_id = 0
    
    def add_node(self, node_id, coord):
        """添加节点并维护空间索引"""
        self.nodes[node_id] = coord
        self.spatial_index.add_node(node_id, coord)
    
    def add_edge(self, start_id, end_id, distance, highway_type):
        """添加双向边，并计算时间"""
        # 获取速度（单位转换为米/秒）
        speed_kmh = SPEED_PROFILE.get(highway_type, SPEED_PROFILE['default'])
        speed_mps = speed_kmh * 1000 / 3600
        
        # 计算时间（秒）
        time = distance / speed_mps if speed_mps > 0 else float('inf')
        
        # 存储边属性
        self.edges[start_id][end_id] = {
            'time': time,
            'distance': distance,
            'highway_type': highway_type
        }
        self.edges[end_id][start_id] = {  # 双向边
            'time': time,
            'distance': distance,
            'highway_type': highway_type
        }

    def _generate_new_id(self):
        new_id = self._next_id
        self._next_id += 1
        return new_id

    def find_nearest_edge(self, target_coord):
        """找到距离目标坐标最近的道路边, 并返回投影点及分割后的节点ID"""
        min_distance = float('inf')
        nearest_edge = None
        projection = None

        # 遍历所有边
        for start_id, neighbors in self.edges.items():
            for end_id, distance in neighbors.items():
                start_coord = self.nodes[start_id]
                end_coord = self.nodes[end_id]
                
                # 计算投影点
                proj = self._project_point_on_segment(start_coord, end_coord, target_coord)
                if proj is None:
                    continue
                
                # 计算距离
                lon1, lat1 = target_coord
                lon2, lat2 = proj
                dist = haversine_distance(lon1, lat1, lon2, lat2)
                if dist < min_distance:
                    min_distance = dist
                    nearest_edge = (start_id, end_id)
                    projection = proj

        return nearest_edge, projection

    def _project_point_on_segment(self, p1, p2, q):
        """计算点q在线段(p1,p2)上的投影坐标,若投影在线段外则返回None"""
        # 向量计算
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        t = ((q[0] - p1[0]) * dx + (q[1] - p1[1]) * dy) / (dx**2 + dy**2 + 1e-9)
        return (p1[0] + t * dx, p1[1] + t * dy)

def build_graph_from_osm(json_file):
    """从OSM JSON文件构建图结构"""
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    roads = data["data"]  # 获取所有道路数据
    graph = Graph()       # 初始化图
    node_id_map = {}      # 坐标到节点ID的映射 {(lon, lat): id}
    current_id = 0        # 当前节点ID计数器

    # 处理每条道路
    for road in roads:
        if not road:  # 跳过空数据
            continue
        # 获取道路类型（默认为 'default'）
        highway_type = road.get('highway', 'default') 
         # 特殊处理：将常见None值转换为默认值
        if highway_type in (None, 'none', 'unknown'):
            highway_type = 'default'  # 或其他合适的默认值
        # 提取坐标点并转换为[lon, lat]格式
        coordinates = [
            [point["latitude"], point["longitude"]] 
            for point in road["coordinates"]
        ]

        # 处理当前道路的每个点
        prev_node_id = None
        for point in coordinates:
            # 检查是否已存在近似节点
            existing_id = None
            for existing_coord, node_id in node_id_map.items():
                if is_close(point, existing_coord):
                    existing_id = node_id
                    break

            # 如果不存在，创建新节点
            if existing_id is None:
                node_id = current_id
                graph.add_node(node_id, point)
                node_id_map[tuple(point)] = node_id
                current_id += 1
            else:
                node_id = existing_id

            if prev_node_id is not None and prev_node_id != node_id:
                # 计算距离
                lon1, lat1 = graph.nodes[prev_node_id]
                lon2, lat2 = graph.nodes[node_id]
                distance = haversine_distance(lon1, lat1, lon2, lat2)
                
                # 添加边（传入距离和道路类型）
                graph.add_edge(prev_node_id, node_id, distance, highway_type)

            prev_node_id = node_id

    graph._next_id = current_id  # 更新ID计数器
    return graph

def add_intersections_to_graph(graph):
    """优化后的交叉点处理函数"""
    # 生成所有边数据 (避免重复处理)
    edges = []
    processed = set()
    for start_id, neighbors in graph.edges.items():
        for end_id, attrs in neighbors.items():
            if (start_id, end_id) not in processed and \
               (end_id, start_id) not in processed:
                edges.append((
                    start_id, 
                    end_id,
                    graph.nodes[start_id],
                    graph.nodes[end_id],
                    attrs['highway_type']  # 直接从边属性获取道路类型
                ))
                processed.add((start_id, end_id))
    
    # 遍历所有边组合检测交叉点
    intersections = defaultdict(list)  # {交叉点坐标: [相关边集合]}
    for (edge1, edge2) in combinations(edges, 2):
        (id1, id2, p1, p2, h_type1) = edge1  # 解包5个元素
        (id3, id4, q1, q2, h_type2) = edge2  # 解包5个元素
        
        # 排除同一道路的相邻线段
        if {id1, id2} & {id3, id4}:
            continue
        
        if is_intersecting(p1, p2, q1, q2):
            intersection = find_intersection(p1, p2, q1, q2)
            if intersection:
                intersections[tuple(intersection)].append((edge1, edge2))
    
    # 处理所有交叉点
    for intersection, related_edges in intersections.items():
        # 查找或创建交叉点节点
        existing_id = None
        for candidate_id in graph.spatial_index.find_candidates(intersection):
            if is_close(intersection, graph.nodes[candidate_id]):
                existing_id = candidate_id
                break
        
        if not existing_id:
            new_id = graph._generate_new_id()  # 使用图的内部ID生成方法
            graph.add_node(new_id, list(intersection))
            existing_id = new_id
        
        # 处理每条相关边
        for (edge1, edge2) in related_edges:
            for edge in [edge1, edge2]:
                s_id, e_id, s_coord, e_coord, h_type = edge  # 解包包含道路类型
                
                # 移除原始边
                if e_id in graph.edges[s_id]:
                    del graph.edges[s_id][e_id]
                if s_id in graph.edges[e_id]:
                    del graph.edges[e_id][s_id]
                
                # 添加分割后的新边（保留原始道路类型）
                d1 = haversine_distance(*s_coord, *intersection)
                d2 = haversine_distance(*intersection, *e_coord)
                graph.add_edge(s_id, existing_id, d1, h_type)
                graph.add_edge(existing_id, e_id, d2, h_type)
    
    return graph


def clean_zero_distance_edges(graph):
    """移除所有距离接近零的边"""
    removed_edges = []
    for start_id in list(graph.edges.keys()):
        for end_id in list(graph.edges[start_id].keys()):
            if graph.edges[start_id][end_id]['distance'] < 1.0:  # 阈值放宽到1米
                removed_edges.append((start_id, end_id))
                del graph.edges[start_id][end_id]
                if start_id in graph.edges[end_id]:
                    del graph.edges[end_id][start_id]
    print(f"clean invalid edges: {len(removed_edges)}")

# 工具函数
def haversine_distance(lon1, lat1, lon2, lat2):
    """计算两个经纬度坐标之间的Haversine距离(单位: 米)"""
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return 6371000 * c  # 地球半径6371km，结果单位米

def is_close(a, b, threshold=9e-5):
    """检查两个坐标是否近似相同(用于节点去重)"""
    return abs(a[0] - b[0]) < threshold and abs(a[1] - b[1]) < threshold

def is_intersecting(p1, p2, q1, q2):
    """判断两条线段 (p1, p2) 和 (q1, q2) 是否相交"""
    def cross_product(a, b):
        return a[0] * b[1] - a[1] * b[0]

    def vector(p1, p2):
        return (p2[0] - p1[0], p2[1] - p1[1])

    def is_point_on_segment(p, seg_start, seg_end):
        """判断点 p 是否在线段 (seg_start, seg_end) 上"""
        if min(seg_start[0], seg_end[0]) <= p[0] <= max(seg_start[0], seg_end[0]) and \
           min(seg_start[1], seg_end[1]) <= p[1] <= max(seg_start[1], seg_end[1]):
            return True
        return False
    
    v1 = vector(p1, p2)
    v2 = vector(q1, q2)
    v3 = vector(p1, q1)
    v4 = vector(p1, q2)

    # 判断是否相交
    d1 = cross_product(v1, v3)
    d2 = cross_product(v1, v4)
    d3 = cross_product(v2, vector(q1, p1))
    d4 = cross_product(v2, vector(q1, p2))

    if d1 * d2 < 0 and d3 * d4 < 0:
        return True

    # 检查是否共线且重叠
    if d1 == 0 and is_point_on_segment(q1, p1, p2):
        return True
    if d2 == 0 and is_point_on_segment(q2, p1, p2):
        return True
    if d3 == 0 and is_point_on_segment(p1, q1, q2):
        return True
    if d4 == 0 and is_point_on_segment(p2, q1, q2):
        return True

    return False

def find_intersection(p1, p2, q1, q2):
    """计算两条线段的交点"""
    def det(a, b):
        return a[0] * b[1] - a[1] * b[0]

    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = q1
    x4, y4 = q2

    denominator = det((x1 - x2, y1 - y2), (x3 - x4, y3 - y4))
    if denominator == 0:
        return None  # 平行或重叠

    px = det((det(p1, p2), x1 - x2), (det(q1, q2), x3 - x4)) / denominator
    py = det((det(p1, p2), y1 - y2), (det(q1, q2), y3 - y4)) / denominator
    return (px, py)