from typing import Optional
from flask import Blueprint, jsonify, request, current_app

bp = Blueprint('facilities', __name__, url_prefix='/api/v1/facilities')

@bp.route('/nearby', methods=['GET'])
def get_nearby_facilities():
    """
    获取附近设施
    参数:
    - lon: 当前经度 (必需)
    - lat: 当前纬度 (必需)
    - radius: 搜索半径(米, 默认500)
    - amenity: 设施类型过滤
    - page : 页码 (默认1)
    - page_size: 每页结果数 (默认10)
    """
    try:
        lon = float(request.args.get('lon'))
        lat = float(request.args.get('lat'))
        radius = float(request.args.get('radius', 500))
        amenity = request.args.get('amenity')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 10))
        
        results = current_app.facility_cache.find_nearby_facilities(
            current_lon=lon,
            current_lat=lat,
            radius=radius,
            amenity_filter=amenity,
            max_results=page_size * page
        )

        # 计算分页范围
        start = (page - 1) * page_size
        end = start + page_size
        paginated_results = results[start:end]
        
        return jsonify({
            "success": True,
            "count": len(results),
            "results": paginated_results,
            "page": page
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@bp.route('/amenities', methods=['GET'])
def get_amenity_types():
    """获取所有设施类型列表"""
    amenities = list(current_app.facility_cache.amenity_index.keys())
    return jsonify({
        "success": True,
        "amenities": amenities
    })