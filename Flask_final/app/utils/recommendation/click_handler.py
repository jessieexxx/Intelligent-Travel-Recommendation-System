from .user_features import UserFeatureManager
from .get_features import get_attraction_vector
from flask import current_app
from config import config
from .recommendation import get_recommendation_components  

user_feature_manager = UserFeatureManager()

def handle_user_click(user_id: str, attraction_id: int):
    """
    处理用户点击事件
    :param user_id: 用户ID
    :param attraction_id: 景点ID
    """
    components = get_recommendation_components()  # 获取组件字典
    feature_engineer = components['feature_engineer']  # 正确访问字典键

    try:
        # 获取景点特征向量
        attraction_vector = get_attraction_vector(
            attraction_id=attraction_id,
            db_url=config.SQLALCHEMY_DATABASE_URI,
            feature_engineer=feature_engineer
        )
        
        # 更新用户特征
        user_feature_manager.update_user_features(user_id, attraction_vector)
        
    except Exception as e:
        # 记录错误但不要阻断主流程
        current_app.logger.error(f"处理用户 {user_id} 点击景点 {attraction_id} 失败: {str(e)}")