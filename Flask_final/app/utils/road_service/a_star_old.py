import heapq
from math import radians, sin, cos, sqrt, atan2
from .utils import VEHICLE_CONSTRAINTS, VEHICLE_SPEED

def heuristic(coord1, coord2):
    """启发式函数，直接返回两坐标的 Haversine 距离"""
    return haversine_distance(coord1[0], coord1[1], coord2[0], coord2[1])

def heuristic_time(coord1, coord2):
    """启发式函数: Haversine 距离 / 最大可能速度"""
    max_speed_kmh = 50  # 按道路最大可能速度（如高速公路50km/h）
    max_speed_mps = max_speed_kmh * 1000 / 3600
    distance = haversine_distance(coord1[0], coord1[1], coord2[0], coord2[1])
    return distance / max_speed_mps  # 返回时间估计（秒）

def a_star(graph, start_coord, end_coord, mode, allowed_vehicles=None):
    """
    使用 A* 算法在图中寻找从起点到终点的最短路径
    参数:
        graph: 图对象
        start_coord: 起点的经纬度 [lon, lat]
        end_coord: 终点的经纬度 [lon, lat]
    返回:
        path: 最短路径上的节点列表
        total_cost: 最短路径的总距离
    """
    # 使用空间索引查找最近节点
    def find_nearest_node(target_coord):
        base_key = graph.spatial_index._round_coord(target_coord)
        candidates = []
        offsets =[(-1e-7, -1e-7), (-1e-7, 0), (-1e-7, 1e-7),
               (0, -1e-7), (0, 0), (0, 1e-7),
               (1e-7, -1e-7), (1e-7, 0), (1e-7, 1e-7)]
        for dx, dy in offsets:
            search_key = (round(base_key[0] + dx, 6), round(base_key[1] + dy, 6))
            candidates.extend(graph.spatial_index.coord_map.get(search_key, []))
        # 去重
        candidates = list(set(candidates))
        min_dist = float('inf')
        nearest_node = None
        for node_id in candidates:
            node_coord = graph.nodes[node_id]
            dist = haversine_distance(*node_coord, *target_coord)
            if dist < min_dist:
                min_dist = dist
                nearest_node = node_id
        return nearest_node

    # 查找起点最近的边及投影点
    start_edge, start_proj = graph.find_nearest_edge(start_coord)
    end_edge, end_proj = graph.find_nearest_edge(end_coord)
    
    # 动态添加投影点作为新节点
    def add_projection(edge, proj):
        if edge is None:
            return None
        start_id, end_id = edge

        # 查找是否已有节点与投影点坐标重合
        existing_id = None
        for candidate_id in graph.spatial_index.find_candidates(proj):
            if is_close(proj, graph.nodes[candidate_id]):
                existing_id = candidate_id
                break

        # 若存在重合节点，直接使用现有节点
        if existing_id:
            new_id = existing_id
            print(f"found existing node {new_id} for projection {proj}")
            return new_id,[(start_id, new_id), (new_id, end_id)]
        else:
            # 生成新节点ID并添加到图
            new_id = graph._generate_new_id()
            graph.add_node(new_id, proj)

         # 安全删除双向边（忽略不存在的情况）
        graph.edges[start_id].pop(end_id, None)
        graph.edges[end_id].pop(start_id, None)
    
        # 获取原始边的道路类型
        original_edge_data = graph.edges[start_id].get(end_id, None)
        if original_edge_data is None:
            original_edge_data = graph.edges[end_id].get(start_id, None)
    
        highway_type = original_edge_data['highway_type'] if original_edge_data else 'default'

        # 计算距离并添加新边
        d1 = haversine_distance(*graph.nodes[start_id], *proj)
        d2 = haversine_distance(*proj, *graph.nodes[end_id])
        print(f"edge start node {start_id} end node {end_id} projection {new_id}")
        graph.add_edge(start_id, new_id, d1, highway_type)
        graph.add_edge(new_id, end_id, d2, highway_type)
        # 在add_projection函数中添加
        print(f"projloc: {proj}, exist node: {existing_id if existing_id else 'none'}")
        return new_id, [(start_id, new_id), (new_id, end_id)]
    
    def _a_star_core(graph, start_node, end_node):
        open_set = []
        closed_set = set()  # 显式管理已访问节点
        heapq.heappush(open_set, (0, start_node, [start_node], 0))
        print(f"search start: {start_node} -> {end_node}")
        while open_set:
            f_cost, current_node, path, g_cost = heapq.heappop(open_set)
            if current_node in closed_set:
                continue
            closed_set.add(current_node)

            if current_node == end_node:
                return path, g_cost
            
            for neighbor, distance in graph.edges[current_node].items():
                if neighbor in closed_set:
                    continue
                new_g = g_cost + distance['distance']
                h = heuristic(graph.nodes[neighbor], graph.nodes[end_node])  # 使用终点节点坐标
                new_f = new_g + h
                heapq.heappush(open_set, (new_f, neighbor, path + [neighbor], new_g))
        return None, float('inf')
    
    def _a_star_core_time(graph, start_node, end_node):
        open_set = []
        heapq.heappush(open_set, (0, start_node, [start_node], 0))  # (f_cost, node, path, g_cost)
        closed_set = set()

        while open_set:
            f_cost, current_node, path, g_cost = heapq.heappop(open_set)
            if current_node in closed_set:
                continue
            closed_set.add(current_node)

            if current_node == end_node:
                return path, g_cost

            for neighbor, edge_data in graph.edges[current_node].items():
                if neighbor in closed_set:
                    continue
            
                # 使用时间作为实际代价
                time_cost = edge_data['time']
                new_g = g_cost + time_cost
                h = heuristic_time(graph.nodes[neighbor], graph.nodes[end_node])
                new_f = new_g + h

                heapq.heappush(open_set, (new_f, neighbor, path + [neighbor], new_g))

        return None, float('inf')
    
    def a_star_multimode(graph, start_node, end_node, allowed_vehicles):
        """支持多交通工具的A*算法"""
        # 初始化多模式状态
        open_set = []
        initial_path = [{
            "node": start_node, 
            "vehicle": None, 
            "time": 0
        }]
        heapq.heappush(open_set, (0, start_node, initial_path, 0, None))  # (f_cost, node, path, g_cost, current_vehicle)
        closed_set = set()

        while open_set:
            f_cost, current_node, path, g_cost, current_vehicle = heapq.heappop(open_set)

            if current_node in closed_set:
                continue
            closed_set.add(current_node)

            if current_node == end_node:
                return path, g_cost

            # 尝试所有允许的交通工具
            for vehicle in allowed_vehicles:
                for neighbor, edge_data in graph.edges[current_node].items():
                    # 计算切换交通工具的时间成本（如取车/还车时间）
                    last_vehicle = path[-1]["vehicle"]
                    switch_cost = 45 if vehicle != current_vehicle else 0  # 假设切换耗时60秒
                
                    # 计算通行时间
                    move_time = calculate_edge_time(
                        edge_data['distance'],
                        edge_data['highway_type'],
                        vehicle
                    )
                    if move_time == float('inf'):
                        continue  # 不可通行

                    # 创建新路径段
                    new_segment = {
                        "node": neighbor,
                        "vehicle": vehicle,
                        "time": move_time + switch_cost
                    }

                    # 更新总时间和路径
                    new_path = path + [new_segment]
                    new_g = g_cost + move_time + switch_cost
                    h = heuristic_time(graph.nodes[neighbor], graph.nodes[end_node])  # 根据vehicle选择启发式
                    heapq.heappush(
                        open_set,
                        (new_g + h, neighbor, new_path, new_g, vehicle)
                    )
        return None, float('inf')

    modified_edges = []  # 新增：存储所有因投影生成的边
    
    # 处理起点投影点
    if start_edge and start_proj:
        start_node, edges = add_projection(start_edge, start_proj)
        modified_edges.extend(edges)
    
    # 处理终点投影点
    if end_edge and end_proj:
        end_node, edges = add_projection(end_edge, end_proj)
        modified_edges.extend(edges)

    # 如果无法找到投影点，回退到最近节点
    if start_node is None:
        start_node = find_nearest_node(start_coord)  # 原查找逻辑
    if end_node is None:
        end_node = find_nearest_node(end_coord)

    if start_node is None or end_node is None:
        raise ValueError("start or end coordinate not found in graph")
    
    # 打印调试信息
    print(f"start node id {start_node}, location:{graph.nodes[start_node]}")
    print(f"end node id{end_node}, location{graph.nodes[end_node]}")
    print(f"Start Node Neighbors: {graph.edges[start_node]}")
    print(f"End Node Neighbors: {graph.edges[end_node]}")

    # 执行A*搜索
    if mode == 1:
        path, total_cost = _a_star_core(graph, start_node, end_node)
    elif mode == 2:
        path, total_cost = _a_star_core_time(graph, start_node, end_node)
    else:
        path, total_cost = a_star_multimode(graph, start_node, end_node, VEHICLE_CONSTRAINTS.keys())

    return path, total_cost, start_proj, end_proj, modified_edges

def haversine_distance(lon1, lat1, lon2, lat2):
    """计算两个经纬度坐标之间的Haversine距离(单位: 米)"""
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return 6371000 * c  # 地球半径6371km，结果单位米

def is_close(a, b, threshold=1e-5):
    """检查两个坐标是否近似相同(用于节点去重)"""
    return abs(a[0] - b[0]) < threshold and abs(a[1] - b[1]) < threshold

def calculate_edge_time(distance, highway_type, vehicle):
    """根据交通工具计算边的实际时间"""
    if highway_type not in VEHICLE_CONSTRAINTS[vehicle]:
        return float('inf')  # 该交通工具不能通行
    
    speed = VEHICLE_SPEED[vehicle] * 1000 / 3600  # 转换为m/s
    return distance / speed

def format_multimodal_path(path_segments):
    """将路径段转换为带交通工具标记的简化路径"""
    simplified = []
    current_vehicle = None
    
    for seg in path_segments:
        if seg["vehicle"] != current_vehicle:
            if current_vehicle is not None:
                simplified[-1]["end_node"] = seg["node"]
            simplified.append({
                "start_node": seg["node"],
                "vehicle": seg["vehicle"],
                "duration": 0
            })
            current_vehicle = seg["vehicle"]
        simplified[-1]["duration"] += seg["time"]
    
    # 处理最后一段
    if simplified:
        simplified[-1]["end_node"] = path_segments[-1]["node"]
    
    return simplified