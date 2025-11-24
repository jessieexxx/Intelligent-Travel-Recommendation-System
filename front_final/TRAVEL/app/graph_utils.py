def find_shortest_path(start, end):
    """
    计算最短路径
    :param start: 起点坐标 [longitude, latitude]
    :param end: 终点坐标 [longitude, latitude]
    :return: 路径信息字典
    """
    # TODO: 实现实际的路径计算算法
    # 这里返回示例数据
    return {
        "distance": 39.0,
        "metadata": {
            "algorithm": "A*"
        },
        "node_count": 3,
        "path": [
            {
                "latitude": 40.32669046572127,
                "longitude": 115.53993959756366
            },
            {
                "latitude": 116.3483872,
                "longitude": 39.9567884
            },
            {
                "latitude": 33.52283884604513,
                "longitude": 122.11916240988855
            }
        ],
        "success": True
    } 