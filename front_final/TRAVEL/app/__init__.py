from flask import Flask
from flask_cors import CORS

def create_app():
    app = Flask(__name__)
    
    # 配置 CORS
    CORS(app, resources={
        r"/api/v1/*": {
            "origins": ["http://localhost:3000"],
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type", "Accept"],
            "expose_headers": ["Content-Type", "Accept"],
            "supports_credentials": True,
            "max_age": 3600
        }
    })
    
    # 注册蓝图
    from app.routes import bp
    app.register_blueprint(bp, url_prefix='/api/v1')
    
    return app 