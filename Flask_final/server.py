from flask import Flask
from flask_cors import CORS
from app import create_app
import sys
import os

app = create_app()
CORS(app)

if __name__ == '__main__':
    # 更安全的标准输出恢复方案
    try:
        # 尝试直接访问当前 stdout
        sys.stdout.write('')  # 测试是否可写
    except (AttributeError, OSError, ValueError):
        # 如果出错，尝试恢复标准输出
        try:
            # 尝试使用文件描述符 1（标准输出的通用描述符）
            sys.stdout = open(1, 'w', buffering=1)
        except Exception:
            # 终极回退方案：使用标准错误输出
            sys.stdout = sys.stderr
    
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
