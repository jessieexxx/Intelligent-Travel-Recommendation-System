from flask import Flask
from flask_cors import CORS
from app.routes import bp

app = Flask(__name__)
CORS(app)  # 添加 CORS 支持
app.register_blueprint(bp, url_prefix='/api/v1')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000) 