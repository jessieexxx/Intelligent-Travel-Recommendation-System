# app/routes/compression.py
from flask import Blueprint, jsonify, request, current_app
from typing import Tuple
import zlib
import base64

bp = Blueprint('compression', __name__)

def compress_text(text: str) -> Tuple[str, int, int]:
    """压缩文本并返回base64数据、原始大小和压缩后大小"""
    original_size = len(text.encode('utf-8'))
    compressed = zlib.compress(text.encode('utf-8'), level=zlib.Z_BEST_COMPRESSION)
    encoded = base64.b64encode(compressed).decode('ascii')
    return encoded, original_size, len(compressed)

def decompress_text(encoded_data: str) -> str:
    """解压base64编码的压缩数据"""
    compressed = base64.b64decode(encoded_data.encode('ascii'))
    return zlib.decompress(compressed).decode('utf-8')

@bp.route('/compress', methods=['POST'])
def compress():
    """
    文本压缩API
    请求体:
    {
        "text": "需要压缩的文本内容"
    }
    """
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({
                "success": False,
                "error": "必须提供text字段"
            }), 400

        text = data['text']
        if not isinstance(text, str):
            return jsonify({
                "success": False,
                "error": "text必须是字符串"
            }), 400

        compressed_data, original_size, compressed_size = compress_text(text)
        
        return jsonify({
            "success": True,
            "compressed_data": compressed_data,
            "original_size": original_size,
            "compressed_size": compressed_size,
            "compression_ratio": round(original_size / compressed_size, 2)
        })

    except Exception as e:
        current_app.logger.error(f"压缩失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": "压缩过程中发生错误"
        }), 500

@bp.route('/decompress', methods=['POST'])
def decompress():
    """
    文本解压API
    请求体:
    {
        "compressed_data": "base64编码的压缩数据"
    }
    """
    try:
        data = request.get_json()
        if not data or 'compressed_data' not in data:
            return jsonify({
                "success": False,
                "error": "必须提供compressed_data字段"
            }), 400

        compressed_data = data['compressed_data']
        if not isinstance(compressed_data, str):
            return jsonify({
                "success": False,
                "error": "compressed_data必须是字符串"
            }), 400

        original_text = decompress_text(compressed_data)
        
        return jsonify({
            "success": True,
            "original_text": original_text,
            "original_size": len(original_text.encode('utf-8'))
        })

    except (base64.binascii.Error, zlib.error) as e:
        current_app.logger.error(f"解压失败: 数据可能已损坏 - {str(e)}")
        return jsonify({
            "success": False,
            "error": "解压失败: 数据可能已损坏或格式不正确"
        }), 400
    except Exception as e:
        current_app.logger.error(f"解压失败: {str(e)}")
        return jsonify({
            "success": False,
            "error": "解压过程中发生错误"
        }), 500

@bp.route('/health', methods=['GET'])
def health_check():
    """服务健康检查"""
    return jsonify({
        "success": True,
        "status": "healthy",
        "service": "text_compression"
    })
