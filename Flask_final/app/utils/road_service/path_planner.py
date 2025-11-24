# path_planner.py
from .graph import build_graph_from_osm, add_intersections_to_graph, clean_zero_distance_edges, Graph
from .a_star import a_star, format_multimodal_path
from .mutiple_node import TSPSolver
from typing import List, Tuple, Dict, Optional
import networkx as nx

class PathPlanner:
    def __init__(self, osm_data_path: str):
        """
        初始化路径规划器
        :param osm_data_path: OSM数据文件路径
        """
        self.graph = self._build_road_network(osm_data_path)
        self.tsp_solver = TSPSolver(self.graph)


        
    def _build_road_network(self, osm_data_path: str) -> 'Graph':
        """构建道路网络图"""
        print("Building road network...")
        graph = build_graph_from_osm(osm_data_path)
        graph = add_intersections_to_graph(graph)
        clean_zero_distance_edges(graph)
        
        # 验证图连通性
        G = nx.Graph()
        for u in graph.edges:
            for v in graph.edges[u]:
                G.add_edge(u, v)
        if not nx.is_connected(G):
            print(f"Warning: Road network has {nx.number_connected_components(G)} disconnected components")
        
        print(f"Road network built with {len(graph.nodes)} nodes and {sum(len(v) for v in graph.edges.values())//2} edges")
        return graph
    
    def get_graph(self) -> 'Graph':
        """获取当前的道路网络图"""
        return self.graph

    def find_shortest_path(
        self,
        start_coord: List[float],
        end_coord: List[float],
        mode: int = 1,
        allowed_vehicles: Optional[List[str]] = None
    ) -> Dict:
        """
        查找两点之间的最短路径
        :param start_coord: 起点坐标 [lon, lat]
        :param end_coord: 终点坐标 [lon, lat]
        :param mode: 1=距离优先, 2=时间优先, 3=多交通工具
        :param allowed_vehicles: 允许的交通工具列表 (mode=3时有效)
        :return: 包含路径信息的字典
        """
        path, cost= a_star(
            self.graph, 
            start_coord, 
            end_coord, 
            mode=mode,
            allowed_vehicles=allowed_vehicles
        )
        print(f"?Path found: {path}, cost: {cost:.2f}m")
        if not path:
            return {"success": False, "error": "Path not found"}
        print("path found")
        result = {
            "success": True,
            "path": path,
            "distance": cost if mode == 1 else None,
            "time": cost if mode in (2, 3) else None,
        }
        
        if mode == 3:
            result["vehicle_segments"] = format_multimodal_path(path)
            
        return result
    
    def plan_multi_point_route(
        self,
        waypoints: List[List[float]],
        return_to_start: bool = True
    ) -> Dict:
        """
        规划多点最优路线 (TSP问题)
        :param waypoints: 途经点列表 [[lon,lat], ...] (第一个点为起点)
        :param return_to_start: 是否返回起点形成闭环
        :return: 包含路线信息的字典
        """
        if len(waypoints) < 2:
            return {"success": False, "error": "At least 2 waypoints required"}
            
        order, cost, full_path = self.tsp_solver.solve_tsp(waypoints, return_to_start)
        
        # 转换 NumPy 类型为 Python 原生类型
        order = [int(i) for i in order]  # 将 np.int64 转为 int
        cost = float(cost)               # 将 np.float64 转为 float
        full_path = [list(map(float, point)) for point in full_path]  # 确保坐标是 list[float]

        return {
            "success": True,
            "visit_order": order,
            "waypoints": [waypoints[i] for i in order],
            "total_distance": cost,
            "path": full_path
        }
    
    
    
    def get_road_network_info(self) -> Dict:
        """获取道路网络基本信息"""
        G = nx.Graph()
        for u in self.graph.edges:
            for v in self.graph.edges[u]:
                G.add_edge(u, v)
                
        return {
            "node_count": len(self.graph.nodes),
            "edge_count": sum(len(v) for v in self.graph.edges.values()) // 2,
            "is_connected": nx.is_connected(G),
            "connected_components": nx.number_connected_components(G)
        }