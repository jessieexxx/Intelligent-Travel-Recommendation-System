from flask import Blueprint, jsonify, request, current_app
from ..utils.search_system import Attraction, AttractionSearch
# API路由
bp = Blueprint('search', __name__)
# 初始化搜索引擎部分改为：
db_url = None

@bp.before_app_first_request
def init_search_engine():
    """在第一个请求前初始化搜索引擎"""
    global db_url
    db_url = current_app.config['SQLALCHEMY_DATABASE_URI']

@bp.route('/attractions', methods=['GET'])
def search_attractions():
    """
    景点搜索API
    参数:
    - q: 搜索关键词 (必需)
    - province: 省份筛选
    - min_rating: 最低评分 (0-5)
    - page: 页码 (从1开始，默认1)
    - page_size: 每页数量 (默认10)
    """
    try:
        # 获取查询参数
        query = request.args.get('q', '').strip()
        if not query:
            return jsonify({"success": False, "error": "搜索关键词不能为空"}), 400
        
        province = request.args.get('province')
        min_rating = float(request.args.get('min_rating', 0))
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 4))
        

         # 参数校验
        if page < 1:
            return jsonify({"success": False, "error": "页码必须大于等于1"}), 400
        if page_size < 1:
            return jsonify({"success": False, "error": "每页数量必须大于等于1"}), 400
        
        search_engine = AttractionSearch(db_url)


        # 执行搜索
        results = search_engine.combined_search(
            query=query,
            province=province,
            min_rating=min_rating
        )
        
        # 计算分页范围
        start = (page - 1) * page_size
        end = start + page_size
        paginated_results = results[start:end]
        
        return jsonify({
            "success": True,
            "count": len(paginated_results),
            "total": len(results),
            "page": page,
            "page_size": page_size,
            "results": paginated_results
        })
    
    except ValueError as e:
        return jsonify({"success": False, "error": "参数类型错误"}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
    
# 手动刷新名称缓存的API
@bp.route('/refresh-cache', methods=['POST'])
def refresh_cache():
    """手动刷新名称缓存"""
    try:
        
        search_engine = AttractionSearch(db_url)
        search_engine.refresh_name_cache()
        return jsonify({"success": True, "message": "名称缓存刷新成功"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500