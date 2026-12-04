# -*- coding: utf-8 -*-
"""最终全链路验证 + 采集报告所需的真实证据"""
import paramiko

HOST, USER, PW = '192.168.88.130', 'zengshanmei', 'zsm123456'

SECTIONS = [
    ("services_active",  "systemctl is-active env-monitor env-sensor nginx mariadb docker"),
    ("services_enabled", "systemctl is-enabled env-monitor env-sensor nginx"),
    ("unit_env_monitor", "cat /etc/systemd/system/env-monitor.service"),
    ("unit_env_sensor",  "cat /etc/systemd/system/env-sensor.service"),
    ("nginx_conf",       "cat /etc/nginx/conf.d/env-monitor.conf"),
    ("docker_ps",        "echo zsm123456 | sudo -S docker ps --format 'table {{.Names}}\\t{{.Image}}\\t{{.Ports}}\\t{{.Status}}' 2>/dev/null"),
    ("docker_images",    "echo zsm123456 | sudo -S docker images env-monitor --format 'table {{.Repository}}\\t{{.Tag}}\\t{{.Size}}' 2>/dev/null"),
    ("curl_nginx_root",  "curl -s -o /dev/null -w 'HTTP %{http_code}' http://127.0.0.1/"),
    ("curl_health_flask","curl -s http://127.0.0.1:5000/health"),
    ("curl_health_docker","curl -s http://127.0.0.1:8080/health"),
    ("db_count",  "mysql -uenvuser -penvpass123 env_monitor -e 'SELECT COUNT(*) AS sensor_rows FROM sensor_data; SELECT COUNT(*) AS user_rows FROM users;' 2>/dev/null"),
    ("db_latest", "mysql -uenvuser -penvpass123 env_monitor -e 'SELECT id,location,temperature,humidity,created_at FROM sensor_data ORDER BY id DESC LIMIT 3;' 2>/dev/null"),
    ("firewall_ports", "echo zsm123456 | sudo -S firewall-cmd --list-ports 2>/dev/null"),
    ("selinux_bool",   "getsebool httpd_can_network_connect"),
    ("sys_info", "hostname && hostname -I && uptime"),
]

cli = paramiko.SSHClient()
cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect(HOST, username=USER, password=PW, timeout=10)
for name, cmd in SECTIONS:
    _, out, err = cli.exec_command(cmd, timeout=20)
    o = out.read().decode(errors='replace').strip()
    e = err.read().decode(errors='replace').strip()
    print(f"===== {name} =====")
    print(o if o else f"(stderr) {e}")
cli.close()
print("===== ALL CHECKS DONE =====")
