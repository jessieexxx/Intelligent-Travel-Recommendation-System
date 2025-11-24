from flask import Flask
from flask_cors import CORS
from config import config
import os

def create_app():
    app = Flask(__name__)
    CORS(app)  # 启用CORS
    
    # 加载配置
    app.config.from_object(config)

    # 获取项目根目录（server.py 所在目录）
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # 正确拼接路径
    ways_json_path = os.path.join(project_root, 'data', 'ways.json')
    

    # 初始化路径规划器
    from .routes.path_planning import init_path_planner
    init_path_planner(osm_data_path=ways_json_path)  # 传递绝对路径

    # 从路径规划器获取graph对象
    from .routes.path_planning import planner
    road_graph = planner.get_graph()
    
    # 初始化设施缓存
    from .utils.road_service.place_service import FacilityCache
    app.facility_cache = FacilityCache(app.config['SQLALCHEMY_DATABASE_URI'], road_graph)
    app.facility_cache.load_from_db()
    
    # 初始化推荐系统（添加应用上下文）
    with app.app_context():
        from .utils.recommendation.recommendation import initialize_recommendation_system
        initialize_recommendation_system()
    
    
    # 注册蓝图
    from .routes.path_planning import bp as path_planning_bp
    from .routes.recommendation_sys import bp as recommendation_bp
    from .routes.search import bp as search_bp
    from .routes.select_place import bp as select_place_bp
    from .routes.diary_search import bp as diary_search_bp
    from .routes.compress import bp as compression_bp    
    app.register_blueprint(path_planning_bp, url_prefix='/api/v1/path_planning')
    app.register_blueprint(recommendation_bp, url_prefix='/api/v1/recommendation')
    app.register_blueprint(search_bp, url_prefix='/api/v1/search')
    app.register_blueprint(select_place_bp, url_prefix='/api/v1/select_place')
    app.register_blueprint(diary_search_bp, url_prefix='/api/v1/diary_search')
    app.register_blueprint(compression_bp, url_prefix='/api/v1/compression')
    return app