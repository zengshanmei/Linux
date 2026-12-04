import os
import pymysql
import random
import time

DB_CONFIG = {
    'host': os.environ.get('DB_HOST', '127.0.0.1'),
    'port': 3306,
    'user': 'envuser',
    'password': 'envpass123',
    'database': 'env_monitor',
    'charset': 'utf8mb4'
}

LOCATIONS = ['机房A', '机房B', '教室301', '走廊']

def mock_sensor():
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor()
    print("mock sensor started, insert every 5s...")
    while True:
        loc = random.choice(LOCATIONS)
        temp = round(random.uniform(22.0, 30.0), 1)
        hum = round(random.uniform(35.0, 65.0), 1)
        cursor.execute(
            "INSERT INTO sensor_data (location, temperature, humidity) VALUES (%s, %s, %s)",
            (loc, temp, hum)
        )
        conn.commit()
        print(f"  [{time.strftime('%H:%M:%S')}] {loc} {temp}C {hum}%")
        time.sleep(5)

if __name__ == '__main__':
    mock_sensor()
