# routes/path_planning.py
from flask import Blueprint, jsonify, request
from ..utils.road_service.path_planner import PathPlanner

bp = Blueprint('path_planning', __name__)
planner = None

def init_path_planner(osm_data_path: str):
    """初始化路径规划器"""
    global planner
    planner = PathPlanner(osm_data_path)

def get_planner() -> PathPlanner:
    """获取路径规划器实例"""
    return planner

@bp.route('/shortest-path', methods=['POST'])
def shortest_path():
    """
    最短路径API
    请求体:
    {
        "start": [lon, lat],
        "end": [lon, lat],
        "mode": 1/2/3,
        "vehicles": ["walking", "bicycle"] (mode=3时必需)
    }
    """
    if not planner:
        return jsonify({"success": False, "error": "Path planner not initialized"}), 500
        
    data = request.get_json()
    try:
        print(f"Received request for shortest path: {data}")
        result = planner.find_shortest_path(
            start_coord=data['start'],
            end_coord=data['end'],
            mode=data.get('mode', 1),
            allowed_vehicles=data.get('vehicles')
        )
        print(f"Path planning result: {result}") 
        return jsonify(result)
    except Exception as e:
        print(f"Full error: {e.__class__.__name__}: {e}", flush=True)
        return jsonify({"success": False, "error": "Internal server error"}), 500

@bp.route('/multi-point-route', methods=['POST'])
def multi_point_route():
    """
    多点路线规划API
    请求体:
    {
        "waypoints": [[lon,lat], ...],
        "return_to_start": true/false
    }
    """
    if not planner:
        return jsonify({"success": False, "error": "Path planner not initialized"}), 500
        
    data = request.get_json()
    try:
        result = planner.plan_multi_point_route(
            waypoints=data['waypoints'],
            return_to_start=data.get('return_to_start', True)
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@bp.route('/road-network-info', methods=['GET'])
def road_network_info():
    """获取道路网络信息"""
    if not planner:
        return jsonify({"success": False, "error": "Path planner not initialized"}), 500
        
    return jsonify({"success": True, **planner.get_road_network_info()})