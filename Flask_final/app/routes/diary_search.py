# app/routes/diary_search.py
from flask import Blueprint, jsonify, request, current_app
from ..utils.diary.search_system import DiarySearchEngine

bp = Blueprint('diary_search', __name__)

# 全局搜索引擎实例
diary_search_engine = None

@bp.before_app_first_request
def init_diary_search_engine():
    """在第一个请求前初始化搜索引擎"""
    global diary_search_engine
    db_url = current_app.config['SQLALCHEMY_DATABASE_URI']
    diary_search_engine = DiarySearchEngine(db_url)

@bp.route('/search', methods=['GET'])
def search_diaries():
    """
    日记搜索API
    参数:
    - q: 搜索关键词 (内容搜索时必需)
    - spot: 目的地名称 (目的地搜索时必需)
    - min_rating: 最低评分 (0-5)
    - min_hot: 最低热度
    - page: 页码 (从1开始，默认1)
    - page_size: 每页数量 (默认10)
    """
    try:
        # 获取参数
        query = request.args.get('q', '').strip()
        spot = request.args.get('spot', '').strip()
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 10))

        # 参数校验
        if not query and not spot:
            return jsonify({
                "success": False,
                "error": "必须提供搜索关键词(q)或目的地(spot)"
            }), 400
        if page < 1:
            return jsonify({
                "success": False,
                "error": "页码必须大于等于1"
            }), 400
        if page_size < 1:
            return jsonify({
                "success": False,
                "error": "每页数量必须大于等于1"
            }), 400

        # 执行搜索
        if spot:
            # 目的地搜索模式
            results = diary_search_engine.search_by_spot(
                spot=spot,
                top_n=page * page_size  # 获取足够多的结果用于分页
            )
        else:
            # 内容搜索模式
            results = diary_search_engine.search_by_content(
                query=query,
                top_n=page * page_size  # 获取足够多的结果用于分页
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
        current_app.logger.error(f"搜索失败: {str(e)}")
        return jsonify({"success": False, "error": "内部服务器错误"}), 500

@bp.route('/refresh-index', methods=['POST'])
def refresh_index():
    """手动增量更新索引API"""
    try:
        diary_search_engine.refresh_index()  # 调用增量更新方法
        return jsonify({
            "success": True,
            "message": "日记索引增量更新成功"
        })
    except Exception as e:
        current_app.logger.error(f"索引更新失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": "索引更新失败"
        }), 500
    
@bp.route('/recommend', methods=['GET'])
def recommend_diaries():
    """
    日记推荐API
    参数:
    - page: 页码 (从1开始，默认1)
    - page_size: 每页数量 (默认10)
    """
    try:
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 4))
        
        # 参数校验
        if page_size <= 0:
            return jsonify({
                "success": False,
                "error": "limit必须大于0"
            }), 400
        
        # 获取推荐结果
        results = diary_search_engine.recommend_diaries(top_n=page * page_size)

        # 计算分页范围
        start = (page - 1) * page_size
        end = start + page_size
        paginated_results = results[start:end]
        
        return jsonify({
            "success": True,
            "count": len(results),
            "results": paginated_results
        })
    except ValueError as e:
        return jsonify({"success": False, "error": "参数类型错误"}), 400
    except Exception as e:
        current_app.logger.error(f"推荐失败: {str(e)}")
        return jsonify({"success": False, "error": "内部服务器错误"}), 500