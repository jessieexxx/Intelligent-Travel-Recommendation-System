import os
from urllib.parse import quote_plus

class Config:
    # 基础配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key')
    
    # 数据库配置
    DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
    DB_PORT = os.getenv('DB_PORT', '3306')
    DB_NAME = os.getenv('DB_NAME', 'travel_system')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'mypassword')
    DB_CHARSET = os.getenv('DB_CHARSET', 'utf8mb4')
    
    @property
    def SQLALCHEMY_DATABASE_URI(self):
        """动态生成数据库连接字符串"""
        encoded_password = quote_plus(self.DB_PASSWORD)
        return (
            f"mysql+pymysql://{self.DB_USER}:{encoded_password}@"
            f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?"
            f"charset={self.DB_CHARSET}"
        )

class DevelopmentConfig(Config):
    DEBUG = True
    # 开发环境特定配置
    DB_HOST = 'localhost'

class ProductionConfig(Config):
    DEBUG = False
    # 生产环境特定配置
    DB_HOST = 'production-db.example.com'
    DB_PASSWORD = os.getenv('PROD_DB_PASSWORD')  # 从环境变量获取

# 根据环境变量选择配置
env = os.getenv('FLASK_ENV', 'development')
if env == 'production':
    config = ProductionConfig()
else:
    config = DevelopmentConfig()