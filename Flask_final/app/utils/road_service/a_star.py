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
    start_coord = list(map(float, start_coord))  # 强制转为列表
    end_coord = list(map(float, end_coord))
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
    
    # 存储原始图状态
    original_edges = {}
    added_nodes = []
    modified_edges = []
    
    # 动态添加投影点作为新节点
    def add_projection(edge, proj):
        if edge is None:
            return None, []
            
        start_id, end_id = edge
        original_edges[(start_id, end_id)] = graph.edges[start_id].get(end_id, None)
        original_edges[(end_id, start_id)] = graph.edges[end_id].get(start_id, None)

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
            return new_id, [(start_id, new_id), (new_id, end_id)]
        else:
            # 生成新节点ID并添加到图
            new_id = graph._generate_new_id()
            graph.add_node(new_id, proj)
            added_nodes.append(new_id)

        # 安全删除双向边（忽略不存在的情况）
        graph.edges[start_id].pop(end_id, None)
        graph.edges[end_id].pop(start_id, None)
    
        # 获取原始边的道路类型
        original_edge_data = original_edges[(start_id, end_id)]
        highway_type = original_edge_data['highway_type'] if original_edge_data else 'default'

        # 计算距离并添加新边
        d1 = haversine_distance(*graph.nodes[start_id], *proj)
        d2 = haversine_distance(*proj, *graph.nodes[end_id])
        print(f"edge start node {start_id} end node {end_id} projection {new_id}")
        graph.add_edge(start_id, new_id, d1, highway_type)
        graph.add_edge(new_id, end_id, d2, highway_type)
        
        modified_edges.extend([(start_id, new_id), (new_id, end_id)])
        return new_id, [(start_id, new_id), (new_id, end_id)]
    
    def restore_graph():
        """更完善的图恢复函数"""
        # 1. 恢复所有原始边
        for (u, v), data in original_edges.items():
            if data:  # 原始边存在数据
                graph.edges[u][v] = data
                graph.edges[v][u] = data.copy()

        # 2. 清理所有临时添加的边
        for u, v in modified_edges:
            if (u, v) not in original_edges:
                graph.edges[u].pop(v, None)
                graph.edges[v].pop(u, None)
    
        # 3. 删除所有临时添加的节点
        for node_id in added_nodes:
            if node_id in graph.nodes:
                # 从空间索引移除
                coord = graph.nodes[node_id]
                coord_key = graph.spatial_index._round_coord(coord)
                if coord_key in graph.spatial_index.coord_map:
                    graph.spatial_index.coord_map[coord_key] = [
                        nid for nid in graph.spatial_index.coord_map[coord_key] 
                        if nid != node_id
                    ]
                # 删除节点
                del graph.nodes[node_id]

    
    def _a_star_core(graph, start_node, end_node):
        open_set = []
        closed_set = set()  # 显式管理已访问节点
        heapq.heappush(open_set, (0, start_node, [start_node], 0))
        #print(f"search start: {start_node} -> {end_node}")
        while open_set:
            f_cost, current_node, path, g_cost = heapq.heappop(open_set)
            if current_node in closed_set:
                continue
            closed_set.add(current_node)
            #print(f"now node: {current_node}, now cost:{g_cost:.2f}m")
            if current_node == end_node:
                # 返回前将节点ID路径转为坐标路径
                coord_path = [
                    list(graph.nodes[node_id]) if isinstance(graph.nodes[node_id], tuple) 
                    else graph.nodes[node_id] 
                    for node_id in path
                ]
                return coord_path, g_cost  # 返回坐标路径和总代价
            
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
                 # 统一转换为列表格式 [lon, lat]
                coord_path = [
                    list(graph.nodes[node_id]) if isinstance(graph.nodes[node_id], tuple) 
                    else graph.nodes[node_id] 
                    for node_id in path
                ]   
                return coord_path, g_cost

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
        # 使用 (f_cost, unique_id, node, path, g_cost, current_vehicle) 作为优先队列项
        unique_counter = 0  # 用于生成唯一ID
        open_set = []
        initial_path = [{
            "node": start_node, 
            "vehicle": None, 
            "time": 0
        }]
        heapq.heappush(open_set, (0, unique_counter, start_node, initial_path, 0, None))
        unique_counter += 1
    
        closed_set = set()

        while open_set:
            f_cost, _, current_node, path, g_cost, current_vehicle = heapq.heappop(open_set)

            if current_node in closed_set:
                continue
            closed_set.add(current_node)

            if current_node == end_node:
                return path, g_cost

            for vehicle in allowed_vehicles:
                for neighbor, edge_data in graph.edges[current_node].items():
                    if neighbor in closed_set:
                        continue
                
                    # 计算切换交通工具的时间成本
                    last_vehicle = path[-1]["vehicle"]
                    switch_cost = 45 if vehicle != current_vehicle else 0
                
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
                    h = heuristic_time(graph.nodes[neighbor], graph.nodes[end_node])
                    heapq.heappush(
                        open_set,
                        (new_g + h, unique_counter, neighbor, new_path, new_g, vehicle)
                    )
                    unique_counter += 1
        return None, float('inf')

    # 处理起点投影点
    start_node = None
    end_node = None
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

    # try:
    #     if mode == 1:
    #         path, total_cost = _a_star_core(graph, start_node, end_node)
    #     elif mode == 2:
    #         path, total_cost = _a_star_core_time(graph, start_node, end_node)
    #     elif mode == 3:
    #         path_segments, total_cost = a_star_multimode(graph, start_node, end_node, VEHICLE_CONSTRAINTS.keys())
    #         path = [{"node": graph.nodes[seg["node"]], "vehicle": seg["vehicle"], "time": seg["time"]} for seg in path_segments]
    
    #     # 获取路径中使用的所有节点
    #     used_nodes = set()
    #     if mode in (1, 2):
    #         used_nodes = set(path)  # 普通路径是节点ID列表
    #     elif mode == 3:
    #         used_nodes = {seg["node"] for seg in path_segments}  # 多模式路径是字典列表
    
    #     return path, total_cost
    # finally:
    #     restore_graph(used_nodes)  # 传入已使用的节点集合
    #     print(f"search end: {start_node} -> {end_node}, cost: {total_cost:.2f}m")
    #     print(f"found path: {path}")
    #     print(f"Final path type: {[type(x) for x in path]}")  # 检查每个元素的类型
    #     print(f"mode{type(mode)}")


    
    if mode == 1:
        path, total_cost = _a_star_core(graph, start_node, end_node)
    elif mode == 2:
        path, total_cost = _a_star_core_time(graph, start_node, end_node)
    elif mode == 3:
        path_segments, total_cost = a_star_multimode(graph, start_node, end_node, allowed_vehicles)
        # 将节点ID路径转换为坐标路径（仅在此处转换一次）
        path = []
        for seg in path_segments:
            path.append({
                "node": list(graph.nodes[seg["node"]]),  # 将ID转为坐标
                "vehicle": seg["vehicle"],
                "time": seg["time"]
            })
    
    
    print(f"search end: {start_node} -> {end_node}, cost: {total_cost:.2f}m")
    print(f"found path: {path}")
    print(f"Final path type: {[type(x) for x in path]}")  # 检查每个元素的类型
    print(f"mode{type(mode)}")
    restore_graph()  # 传入已使用的节点集合
    return path, total_cost
    
    
    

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
    if highway_type is None:
        return float('inf')  # 无道路类型信息视为不可通行
    
    if vehicle not in VEHICLE_CONSTRAINTS:
        return float('inf')
        
    if highway_type not in VEHICLE_CONSTRAINTS[vehicle]:
        return float('inf')  # 该交通工具不能通行
    if highway_type not in VEHICLE_CONSTRAINTS[vehicle]:
        return float('inf')  # 该交通工具不能通行
    
    speed = VEHICLE_SPEED[vehicle] * 1000 / 3600  # 转换为m/s
    return distance / speed

def format_multimodal_path(path_segments):
    """处理多交通工具路径分段，确保安全索引访问"""
    if not path_segments:
        return []

    simplified = []
    current_vehicle = path_segments[0]["vehicle"]  # 允许初始为None
    
    # 初始化第一个分段
    simplified.append({
        "start_node": path_segments[0]["node"],
        "vehicle": current_vehicle,
        "duration": 0,
        "end_node": None  # 暂未确定结束点
    })

    for seg in path_segments[1:]:  # 从第二个点开始遍历
        if seg["vehicle"] != current_vehicle:
            # 结束当前分段
            simplified[-1]["end_node"] = seg["node"]
            # 开始新分段
            simplified.append({
                "start_node": seg["node"],
                "vehicle": seg["vehicle"],
                "duration": seg["time"],
                "end_node": None
            })
            current_vehicle = seg["vehicle"]
        else:
            # 累加时间到当前分段
            simplified[-1]["duration"] += seg["time"]

    # 设置最后一个分段的结束点
    if simplified:
        simplified[-1]["end_node"] = path_segments[-1]["node"]

    return simplified

