import io

for f in ['init_db.py', 'app.py', 'mock_sensor.py']:
    p = r'D:\env-monitor\\' + f
    s = io.open(p, encoding='utf-8').read()
    if 'import os' not in s:
        s = s.replace('import pymysql', 'import os\nimport pymysql', 1)
    s = s.replace("'host': '127.0.0.1'",
                  "'host': os.environ.get('DB_HOST', '127.0.0.1')")
    io.open(p, 'w', encoding='utf-8').write(s)
    print(f, 'patched')
