from math import radians, sin, cos, sqrt, atan2

#速度定义
SPEED_PROFILE = {
    'motorway': 100,         # 高速公路 (km/h)
    'motorway_link': 70,    # 高速公路连接线
    'trunk': 70,            # 主干道
    'trunk_link':50,        # 主干道连接
    'primary': 40,          # 一级道路
    'residential': 30,      # 住宅区道路
    'living_street':20,     # 居住区道路，行人优先
    'secondary': 50,        # 二级道路
    'secondary_link': 40,   # 二级连接 
    'construction':20,      # 施工
    'path' : 15,            # 混合小路
    'tertiary': 30,         # 三级道路
    'tertiary_link':20,     # 三级道路连接
    'service': 10,          # 服务道路
    'cycleway': 15,         # 自行车道
    'footway': 5,           # 人行道
    'pedestrian': 5,        # 人行道            
    'default': 10           # 默认值
}

# 交通工具允许的道路类型
VEHICLE_CONSTRAINTS = {
    'walking': {'motorway',         # 高速公路 (km/h)
    'motorway_link',    # 高速公路连接线
    'trunk',            # 主干道
    'trunk_link',        # 主干道连接
    'primary',          # 一级道路
    'residential',      # 住宅区道路
    'living_street',     # 居住区道路，行人优先
    'secondary',        # 二级道路
    'secondary_link',   # 二级连接 
    'construction',      # 施工
    'path' ,            # 混合小路
    'tertiary',         # 三级道路
    'tertiary_link',     # 三级道路连接
    'service',          # 服务道路
    'cycleway',         # 自行车道
    'footway',           # 人行道
    'pedestrian',        # 人行道            
    'default' },  # 步行
    'bicycle': {'motorway',         # 高速公路 (km/h)
    'motorway_link',    # 高速公路连接线
    'trunk',            # 主干道
    'trunk_link',        # 主干道连接
    'primary',          # 一级道路
    'residential',      # 住宅区道路
    'living_street',     # 居住区道路，行人优先
    'secondary',        # 二级道路
    'secondary_link',   # 二级连接 
    'path' ,            # 混合小路
    'cycleway',         # 自行车道        
    'default'}                       # 自行车
}

# 交通工具基础速度（km/h）
VEHICLE_SPEED = {
    'walking': 5,
    'bicycle': 20
}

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