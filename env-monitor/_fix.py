# -*- coding: utf-8 -*-
"""修复：1) 宿主机 Flask 重启 2) envuser@'%' 授权（用SQL文件避免引号问题）"""
import paramiko, time

HOST, USER, PWD = '192.168.88.130', 'zengshanmei', 'zsm123456'
cli = paramiko.SSHClient(); cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect(HOST, username=USER, password=PWD, timeout=15)

def run(cmd, sudo=False, timeout=60):
    if sudo:
        cmd = "echo %s | sudo -S bash -c '%s'" % (PWD, cmd.replace("'", "'\\''"))
    i, o, e = cli.exec_command(cmd, timeout=timeout, get_pty=sudo)
    return (o.read().decode('utf-8', 'ignore') + e.read().decode('utf-8', 'ignore')).strip()

# 1. 重启宿主机 Flask
run("pkill -f 'python3 app.py'; sleep 1; true")
ch = cli.get_transport().open_session()
ch.exec_command('cd /opt/env-monitor && nohup python3 app.py > app.log 2>&1 < /dev/null &')
time.sleep(3); ch.close()
print('[flask 5000]', run('curl -s http://127.0.0.1:5000/health'))

# 2. 用 SQL 文件授权 envuser@'%'
SQL = """CREATE USER IF NOT EXISTS 'envuser'@'%' IDENTIFIED BY 'envpass123';
GRANT ALL PRIVILEGES ON env_monitor.* TO 'envuser'@'%';
FLUSH PRIVILEGES;
SELECT user, host FROM mysql.user WHERE user='envuser';
"""
sftp = cli.open_sftp()
with sftp.open('/tmp/grant.sql', 'w') as f:
    f.write(SQL)
sftp.close()
print('[grant]', run('mysql < /tmp/grant.sql', sudo=True))

# 3. 验证容器内的数据接口（走数据库，验证 envuser@'%' 生效）
login = run('curl -s -c /tmp/ck.txt -X POST http://127.0.0.1:8080/api/login '
            '-H "Content-Type: application/json" '
            '-d "{\\"username\\":\\"曾善美\\",\\"password\\":\\"200610zsm\\"}"')
print('[container login]', login)
print('[container data]', run('curl -s -b /tmp/ck.txt http://127.0.0.1:8080/api/stats'))

# 4. 总状态
print('[procs]', run("ps aux | grep -E 'app.py|mock_sensor' | grep -v grep | awk '{print $11,$12}'"))
print('[ports]', run("ss -tln | grep -E ':80 |:5000|:8080'"))
cli.close()
print('FIX DONE')
