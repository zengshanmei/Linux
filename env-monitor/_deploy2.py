# -*- coding: utf-8 -*-
"""阶段3：Nginx 反向代理上线（80端口 -> Flask 5000）"""
import paramiko, time

HOST, USER, PWD = '192.168.88.130', 'zengshanmei', 'zsm123456'
cli = paramiko.SSHClient(); cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect(HOST, username=USER, password=PWD, timeout=15)
print('[ssh] connected')

def run(cmd, sudo=False, timeout=90):
    if sudo:
        cmd = "echo %s | sudo -S bash -c '%s'" % (PWD, cmd.replace("'", "'\\''"))
    i, o, e = cli.exec_command(cmd, timeout=timeout, get_pty=sudo)
    return (o.read().decode('utf-8', 'ignore') + e.read().decode('utf-8', 'ignore')).strip()

# 1. 确认 nginx 状态
print('[nginx ver]', run('nginx -v 2>&1'))
print('[nginx svc]', run('systemctl is-active nginx; systemctl is-enabled nginx'))

# 2. 写反向代理配置 /etc/nginx/conf.d/env-monitor.conf
NGINX_CONF = """server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
"""
sftp = cli.open_sftp()
with sftp.open('/tmp/env-monitor.conf', 'w') as f:
    f.write(NGINX_CONF)
sftp.close()
run('cp /tmp/env-monitor.conf /etc/nginx/conf.d/env-monitor.conf', sudo=True)
print('[conf]', run('nginx -t 2>&1'))

# 3. SELinux 放行 httpd 网络连接（关键，否则502）
print('[selinux]', run('setsebool -P httpd_can_network_connect 1 && getsebool httpd_can_network_connect', sudo=True, timeout=120))

# 4. 启动/重载 nginx
print('[reload]', run('systemctl enable nginx --now; systemctl reload nginx || systemctl restart nginx; systemctl is-active nginx', sudo=True))

time.sleep(2)
# 5. 通过80端口验证
print('[80 health]', run('curl -s http://127.0.0.1/health'))
print('[80 login code]', run('curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1/login'))

cli.close()
print('STAGE3 DONE')
