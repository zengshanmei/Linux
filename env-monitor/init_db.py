import os
import pymysql

DB_CONFIG = {
    'host': os.environ.get('DB_HOST', '127.0.0.1'),
    'port': 3306,
    'user': 'envuser',
    'password': 'envpass123',
    'database': 'env_monitor',
    'charset': 'utf8mb4'
}

def init_db():
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sensor_data (
        id INT AUTO_INCREMENT PRIMARY KEY,
        location VARCHAR(50) NOT NULL,
        temperature FLOAT NOT NULL,
        humidity FLOAT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)
    conn.commit()
    print("OK: sensor_data created")

    cursor.execute("""
    INSERT INTO sensor_data (location, temperature, humidity) VALUES
    ('机房A', 26.5, 48.2), ('机房A', 26.8, 49.1),
    ('机房B', 27.3, 51.0), ('机房B', 27.1, 50.5);
    """)
    conn.commit()
    print("OK: initial data inserted")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) NOT NULL UNIQUE,
        password VARCHAR(100) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)
    conn.commit()
    print("OK: users created")

    cursor.execute("SELECT COUNT(*) FROM users WHERE username='曾善美'")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            ('曾善美', '200610zsm')
        )
        conn.commit()
        print("OK: default account created (zengshanmei/200610zsm)")
    else:
        print("INFO: default account exists, skip")

    cursor.close()
    conn.close()
    print("ALL DONE")

if __name__ == '__main__':
    init_db()
