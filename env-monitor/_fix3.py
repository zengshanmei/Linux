# -*- coding: utf-8 -*-
"""用 systemd 托管 Flask 与传感器（持久运行 + 开机自启 + 崩溃重启）"""
import paramiko, time

HOST, USER, PWD = '192.168.88.130', 'zengshanmei', 'zsm123456'
cli = paramiko.SSHClient(); cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect(HOST, username=USER, password=PWD, timeout=15)

def run(cmd, sudo=False, timeout=60):
    if sudo:
        cmd = "echo %s | sudo -S bash -c '%s'" % (PWD, cmd.replace("'", "'\\''"))
    i, o, e = cli.exec_command(cmd, timeout=timeout, get_pty=sudo)
    return (o.read().decode('utf-8', 'ignore') + e.read().decode('utf-8', 'ignore')).strip()

APP_SVC = """[Unit]
Description=Env Monitor Flask App
After=network.target mariadb.service

[Service]
User=zengshanmei
WorkingDirectory=/opt/env-monitor
ExecStart=/usr/bin/python3 app.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
"""

SENSOR_SVC = """[Unit]
Description=Env Monitor Mock Sensor
After=network.target mariadb.service

[Service]
User=zengshanmei
WorkingDirectory=/opt/env-monitor
ExecStart=/usr/bin/python3 mock_sensor.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
"""

sftp = cli.open_sftp()
with sftp.open('/tmp/env-monitor.service', 'w') as f: f.write(APP_SVC)
with sftp.open('/tmp/env-sensor.service', 'w') as f: f.write(SENSOR_SVC)
sftp.close()

# 杀掉 nohup 旧进程，改用 systemd 托管
run("pkill -f 'python3 app.py'; pkill -f 'python3 mock_sensor.py'; sleep 1; true")
cmds = (
    "cp /tmp/env-monitor.service /etc/systemd/system/ && "
    "cp /tmp/env-sensor.service /etc/systemd/system/ && "
    "systemctl daemon-reload && "
    "systemctl enable --now env-monitor env-sensor && "
    "sleep 2 && systemctl is-active env-monitor env-sensor"
)
print('[systemd]', run(cmds, sudo=True))

time.sleep(2)
print('[5000]', run("ss -tln | grep ':5000'"))
print('[80 health]', run('curl -s http://127.0.0.1/health'))
print('[80 login]', run('curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1/login'))
print('[status]', run("systemctl status env-monitor --no-pager 2>/dev/null | head -6", sudo=False))
cli.close()
print('FIX3 DONE')
