import pymysql
try:
    conn = pymysql.connect(
        host='120.0.0.1',
        user='root',
        password='101050aC@',  # Replace with actual password
        database='travel_system'   # Replace with actual DB name
    )
    print("Connection successful!")
except pymysql.Error as e:
    print(f"Connection failed: {e}")
