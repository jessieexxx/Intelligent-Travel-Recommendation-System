from flask import Blueprint, request, jsonify
import pandas as pd
from ..utils.recommendation.user_features import UserFeatureManager
from ..utils.recommendation.feature_engine import FeatureEngineer
from ..utils.recommendation.recommendation_engine import RecommendationEngine
from config import config
from ..utils.recommendation.recommendation import get_recommendation_components, get_recommendations_for_user
# 初始化组件
recommender = RecommendationEngine()

bp = Blueprint('recommendation', __name__)

# 获取推荐系统组件
components = get_recommendation_components()
feature_engineer = components['feature_engineer']
spots_df = components['spots_df']
spot_vectors = components['spot_vectors']
user_feature_manager = components['user_feature_manager']

recommender = RecommendationEngine()


@bp.route('/recommend', methods=['POST'])
def recommend():
    try:
        data = request.get_json()
        user_id = data.get('user_id', 'new_user')
        preferences = data.get('preferences', '')
        location = data.get('location', '')
        page = data.get('page', 1)
        page_size = data.get('page_size', 10)
        
        # 获取用户特征向量
        user_vector = user_feature_manager.get_or_initialize_features(
            user_id=user_id,
            preferences=preferences,
            feature_engineer=feature_engineer
        )
        
        # 筛选位置
        if location:
            filtered_spots = spots_df[spots_df['name'].str.contains(location) | 
                                    spots_df['features'].str.contains(location)]
        else:
            filtered_spots = spots_df
        
        # 生成推荐
        recommendations = recommender.generate_recommendations(
            user_vector=user_vector,
            spots_df=filtered_spots,
            spot_vectors=feature_engineer.transform_text_features(filtered_spots['features']),
            top_n=page * page_size
        )
        # 计算分页范围
        start = (page - 1) * page_size
        end = start + page_size
        paginated_results = recommendations[start:end]
        return jsonify({
            "status": "success",
            "data": paginated_results.to_dict(orient='records'),
            "message": f"为用户 {user_id} 生成推荐成功"
        }), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"生成推荐失败: {str(e)}"
        }), 500

@bp.route('/popular', methods=['GET'])
def get_popular_spots():
    """
    获取热门景点推荐(用于新用户或未登录用户)
    查询参数:
    - location: 可选，筛选特定位置的景点
    - top_n: 可选，返回数量，默认10
    """
    try:
        location = request.args.get('location', '')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 10)) 
        
        # 获取热门推荐
        popular_spots = get_recommendations_for_user(
            user_id='new_user',
            preferences='',
            location=location,
            top_n=page*page_size,
        )

         # 计算分页范围
        start = (page - 1) * page_size
        end = start + page_size
        paginated_results = popular_spots[start:end]
        
        return jsonify({
            "status": "success",
            "data": paginated_results.to_dict(orient='records'),
            "message": "获取热门景点成功"
        }), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"获取热门景点失败: {str(e)}"
        }), 500
    
@bp.route('/track-click', methods=['POST'])
def track_click():
    """记录用户点击"""
    try:
        data = request.get_json()
        user_id = data['user_id']
        attraction_id = data['attraction_id']
        
        from ..utils.recommendation.click_handler import handle_user_click
        # 处理点击行为
        handle_user_click(user_id, attraction_id)
        
        # 可以同时将点击记录存入user_clicks表
        # ... (您原有的点击记录代码)
        
        return jsonify({"status": "success"}), 200
        
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    
    
