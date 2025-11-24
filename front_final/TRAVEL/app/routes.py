from flask import Blueprint, request, jsonify
from app.graph_utils import find_shortest_path

bp = Blueprint('api', __name__)

@bp.route('/shortest-path', methods=['POST', 'OPTIONS'])
def shortest_path():
    if request.method == 'OPTIONS':
        # 处理预检请求
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:3000')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type, Accept')
        response.headers.add('Access-Control-Allow-Methods', 'POST, OPTIONS')
        response.headers.add('Access-Control-Allow-Credentials', 'true')
        return response
        
    try:
        data = request.get_json()
        if not data:
            response = jsonify({
                "success": False,
                "error": "无效的请求数据"
            })
            response.headers.add('Access-Control-Allow-Origin', 'http://localhost:3000')
            return response, 400
            
        start = data.get('start')
        end = data.get('end')
        
        if not start or not end:
            response = jsonify({
                "success": False,
                "error": "缺少起点或终点坐标"
            })
            response.headers.add('Access-Control-Allow-Origin', 'http://localhost:3000')
            return response, 400
            
        # 调用路径计算函数
        result = find_shortest_path(start, end)
        
        response = jsonify(result)
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:3000')
        return response
        
    except Exception as e:
        response = jsonify({
            "success": False,
            "error": str(e)
        })
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:3000')
        return response, 500 