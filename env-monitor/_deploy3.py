# -*- coding: utf-8 -*-
"""阶段4：Docker 容器化部署"""
import paramiko, time

HOST, USER, PWD = '192.168.88.130', 'zengshanmei', 'zsm123456'
cli = paramiko.SSHClient(); cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect(HOST, username=USER, password=PWD, timeout=15)
print('[ssh] connected')

def run(cmd, sudo=False, timeout=120):
    if sudo:
        cmd = "echo %s | sudo -S bash -c '%s'" % (PWD, cmd.replace("'", "'\\''"))
    i, o, e = cli.exec_command(cmd, timeout=timeout, get_pty=sudo)
    return (o.read().decode('utf-8', 'ignore') + e.read().decode('utf-8', 'ignore')).strip()

# 0. 上传新版 app.py 和 Dockerfile
sftp = cli.open_sftp()
sftp.put(r'D:\env-monitor\app.py', '/opt/env-monitor/app.py')
sftp.put(r'D:\env-monitor\Dockerfile', '/opt/env-monitor/Dockerfile')
sftp.close()
print('[sftp] app.py + Dockerfile uploaded')

# 1. 重启宿主机 Flask（用新代码，生产模式）
run("pkill -f 'python3 app.py'; sleep 1; true")
t = cli.get_transport()
ch = t.open_session()
ch.exec_command('cd /opt/env-monitor && nohup python3 app.py > app.log 2>&1 < /dev/null &')
time.sleep(3); ch.close()
print('[flask]', run('curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:5000/health'))

# 2. 允许容器网段访问数据库：创建 envuser@'%'
sql = ("mysql -e \\\"CREATE USER IF NOT EXISTS 'envuser'@'%' IDENTIFIED BY 'envpass123';"
       " GRANT ALL PRIVILEGES ON env_monitor.* TO 'envuser'@'%'; FLUSH PRIVILEGES;\\\"")
print('[db user%]', run(sql, sudo=True))

# 3. 启动 docker 服务
print('[docker svc]', run('systemctl enable docker --now; systemctl is-active docker', sudo=True))
print('[docker ver]', run('docker --version', sudo=True))

# 4. 构建镜像
print('[build] start...')
out = run('cd /opt/env-monitor && docker build -t env-monitor:v1 . 2>&1 | tail -5', sudo=True, timeout=600)
print(out)

# 5. 运行容器（旧容器先删）
run('docker rm -f env-monitor 2>/dev/null; true', sudo=True)
print('[run]', run("docker run -d --name env-monitor --restart unless-stopped "
                   "-p 8080:5000 --add-host=host.docker.internal:host-gateway "
                   "-e DB_HOST=host.docker.internal env-monitor:v1", sudo=True))

# 6. 防火墙放行 8080
print('[fw]', run('firewall-cmd --permanent --add-port=8080/tcp && firewall-cmd --reload', sudo=True))

time.sleep(4)
# 7. 验证
print('[8080 health]', run('curl -s http://127.0.0.1:8080/health'))
print('[docker ps]', run("docker ps --format 'table {{.Names}}\\t{{.Image}}\\t{{.Status}}\\t{{.Ports}}'", sudo=True))
print('[logs]', run('docker logs --tail 5 env-monitor 2>&1', sudo=True))

cli.close()
print('STAGE4 DONE')
