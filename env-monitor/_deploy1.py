# -*- coding: utf-8 -*-
"""阶段2收尾：上传代码 + 初始化数据库 + 启动 Flask/传感器 + 验证"""
import paramiko, time, sys

HOST, USER, PWD = '192.168.88.130', 'zengshanmei', 'zsm123456'

cli = paramiko.SSHClient()
cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect(HOST, username=USER, password=PWD, timeout=15)
print('[ssh] connected')

def run(cmd, sudo=False, timeout=60):
    if sudo:
        cmd = "echo %s | sudo -S bash -c '%s'" % (PWD, cmd.replace("'", "'\\''"))
    stdin, stdout, stderr = cli.exec_command(cmd, timeout=timeout, get_pty=sudo)
    out = stdout.read().decode('utf-8', 'ignore')
    err = stderr.read().decode('utf-8', 'ignore')
    return (out + err).strip()

# 1. SFTP 上传 4 个文件
sftp = cli.open_sftp()
for f in ['init_db.py', 'app.py', 'mock_sensor.py', 'requirements.txt']:
    sftp.put(r'D:\env-monitor\\' + f, '/opt/env-monitor/' + f)
    print('[sftp] uploaded', f)
sftp.close()

# 2. 数据库是否已有数据（避免重复初始化）
r = run("mysql -u envuser -penvpass123 -e 'SELECT COUNT(*) FROM env_monitor.sensor_data;' 2>/dev/null")
print('[db check]', r.replace('\n', ' | '))
if '4' not in r and 'count' not in r.lower():
    print(run('cd /opt/env-monitor && python3 init_db.py'))
else:
    print('[db] already initialized, skip init_db')

# 3. 重启 app.py 和 mock_sensor.py（先杀旧进程）
def fire_and_forget(cmd):
    t = cli.get_transport()
    ch = t.open_session()
    ch.exec_command(cmd)
    time.sleep(1)
    ch.close()

run("pkill -f 'python3 app.py'; pkill -f 'python3 mock_sensor.py'; sleep 1; true")
fire_and_forget('cd /opt/env-monitor && nohup python3 app.py > app.log 2>&1 < /dev/null &')
fire_and_forget('cd /opt/env-monitor && nohup python3 mock_sensor.py > sensor.log 2>&1 < /dev/null &')
time.sleep(3)

# 4. 验证
print('[health]', run('curl -s http://127.0.0.1:5000/health'))
print('[procs]', run("ps aux | grep -E 'app.py|mock_sensor' | grep -v grep | wc -l"), 'processes')
print('[login test]', run("curl -s -X POST http://127.0.0.1:5000/api/login -H 'Content-Type: application/json' -d '{\"username\":\"曾善美\",\"password\":\"200610zsm\"}'"))

cli.close()
print('STAGE2 DONE')
