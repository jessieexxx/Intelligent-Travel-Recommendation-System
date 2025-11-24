from functools import lru_cache
import numpy as np
from .a_star import a_star

class TSPSolver:
    def __init__(self, graph):
        """
        TSP求解器初始化
        :param graph: 您的图对象（需包含a_star方法）
        """
        self.graph = graph
        self.dist_cache = {}  # 距离缓存（坐标元组为键）
    
    

        
    # def _get_distance(self, p1, p2):
    #     # 确保 p1 和 p2 是原生 Python 序列（list/tuple），而非 numpy 数组
    #     p1_tuple = tuple(map(float, p1))  # 强制转换为浮点元组，兼容 numpy 和 list
    #     p2_tuple = tuple(map(float, p2))
    #     key = (p1_tuple, p2_tuple)  # 使用元组作为字典键
    #     if key not in self.dist_cache:
    #         path, cost = a_star(self.graph, p1, p2, mode=1)
    #         if not path:
    #             raise ValueError(f"No path between {p1} and {p2}")
    #         self.dist_cache[key] = cost
    #         self.dist_cache[(p2_tuple, p1_tuple)] = cost  # 对称路径
    #     print(f"Input p1 type: {type(p1)}, value: {p1}")
    #     print(f"Input p2 type: {type(p2)}, value: {p2}")


    #     return self.dist_cache[key]
    def _get_distance(self, p1, p2):
        # 强制转换为可哈希的tuple
        print(f"[DEBUG] Enter _get_distance, p1 type: {type(p1)}, p2 type: {type(p2)}")
        p1_tuple = tuple(float(x) for x in p1)
        p2_tuple = tuple(float(x) for x in p2)
        print(f"[DEBUG] After conversion - p1_tuple type: {type(p1_tuple)}, p2_tuple type: {type(p2_tuple)}")
        key = (p1_tuple, p2_tuple)
        print(f"[DEBUG] Cache key type: {type(key)}")
        assert isinstance(p1, (tuple, list)), f"Expected tuple/list, got {type(p1)}"
        if key not in self.dist_cache:
            # 确保传入a_star的是list
            print(f"[DEBUG] Calculating new path {p1_tuple} -> {p2_tuple}")
            path, cost = a_star(self.graph, list(p1_tuple), list(p2_tuple), mode=2)
            print(f"[DEBUG] a_star returned - path type: {type(path)}, cost type: {type(cost)}")
            assert isinstance(path, list), "a_star should return list"
            assert isinstance(cost, (int, float)), "a_star should return numeric cost"
            
            self.dist_cache[key] = cost
            self.dist_cache[(p2_tuple, p1_tuple)] = cost
        return self.dist_cache[key]
        


    def precompute_matrix(self, points):
        """
        预计算距离矩阵
        :param points: 包含所有必经点的列表（含起点）
        :return: 距离矩阵（numpy数组）
        """
        print(f"[DEBUG] Precomputing matrix with {len(points)} points")
        print(f"[DEBUG] Sample point type: {type(points[0]) if points else 'empty'}")
        n = len(points)
        dist_matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(i+1, n):
                dist_matrix[i][j] = self._get_distance(points[i], points[j])
                dist_matrix[j][i] = dist_matrix[i][j]
        return dist_matrix

    def solve_tsp(self, points, return_to_start=True):
        """
        动态规划求解TSP
        :param points: 所有必经点列表（必须包含起点）
        :param return_to_start: 是否返回起点形成闭环
        :return: (最优路径顺序, 总成本, 完整路径节点列表)
        """
        try:
            normalized_points = [self._normalize_point(p) for p in points]
        except (TypeError, ValueError) as e:
            raise ValueError("坐标点必须包含两个可转换为浮点数的元素") from e
        
        
        # 参数校验
        if len(normalized_points) < 2:
            raise ValueError("至少需要2个点（起点+至少1个途经点）")
            
        # 2. 预计算距离矩阵
        n = len(normalized_points)
        dist_matrix = self.precompute_matrix(normalized_points)
        # 动态规划主逻辑
        dp = np.full((1 << n, n), np.inf)
        prev = np.zeros((1 << n, n), dtype=int)
        
        # 初始化：从起点出发
        dp[1][0] = 0  # mask=000...001, 位置=0
        
        for mask in range(1, 1 << n):
            for pos in range(n):
                if not (mask & (1 << pos)) or dp[mask][pos] == np.inf:
                    continue
                    
                # 尝试转移到下一个未访问的点
                for next_pos in range(n):
                    if not (mask & (1 << next_pos)):
                        new_mask = mask | (1 << next_pos)
                        new_cost = dp[mask][pos] + dist_matrix[pos][next_pos]
                        if new_cost < dp[new_mask][next_pos]:
                            dp[new_mask][next_pos] = new_cost
                            prev[new_mask][next_pos] = pos

        # 寻找最优路径终点
        if return_to_start:
            final_mask = (1 << n) - 1
            min_cost = np.inf
            best_end = 0
            for pos in range(1, n):
                current_cost = dp[final_mask][pos] + dist_matrix[pos][0]
                if current_cost < min_cost:
                    min_cost = current_cost
                    best_end = pos
        else:
            final_mask = (1 << n) - 1
            best_end = np.argmin(dp[final_mask])
            min_cost = dp[final_mask][best_end]

        # 回溯路径
        path_order = []
        current_mask = final_mask
        current_pos = best_end
        
        while current_mask != 1:  # 直到回到初始状态
            path_order.append(current_pos)
            prev_pos = prev[current_mask][current_pos]
            current_mask ^= (1 << current_pos)
            current_pos = prev_pos
        
        path_order.append(0)  # 添加起点
        path_order = path_order[::-1]  # 逆序得到正序
        
        if return_to_start:
            path_order.append(0)  # 闭环
            
        full_path = []
        for i in range(len(path_order)-1):
            start = normalized_points[path_order[i]]
            end = normalized_points[path_order[i+1]]
        
            # 添加断言确保类型
            assert isinstance(start, tuple), f"起点必须是tuple, 实际是 {type(start)}"
            assert isinstance(end, tuple), f"终点必须是tuple, 实际是 {type(end)}"
        
            segment, _ = a_star(self.graph, list(start), list(end), mode=2)
        
            if not full_path:
                full_path.extend(segment)
            else:
                full_path.extend(segment[1:])  # 跳过重复点

        return path_order, min_cost, full_path

    def _normalize_point(self, point):
        """严格的坐标点规范化"""
        if not isinstance(point, (list, tuple)) or len(point) != 2:
            raise ValueError("必须是长度为2的列表或元组")
        return tuple(map(float, point))