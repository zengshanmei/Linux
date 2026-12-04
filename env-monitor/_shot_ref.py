# -*- coding: utf-8 -*-
"""采集报告第4~8张截图的真实预期输出"""
import paramiko

HOST, USER, PW = '192.168.88.130', 'zengshanmei', 'zsm123456'
cli = paramiko.SSHClient()
cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect(HOST, username=USER, password=PW, timeout=10)

def run(cmd, t=25):
    _, out, err = cli.exec_command(cmd, timeout=t)
    return out.read().decode(errors='replace').strip(), err.read().decode(errors='replace').strip()

# 第4张：服务状态（带名字）
o, _ = run('for s in env-monitor env-sensor nginx mariadb docker; do printf "%-12s %s\\n" "$s" "$(systemctl is-active $s)"; done')
print("===== SHOT4 systemctl =====\n" + o)

# 第5张：两个健康接口
o1, _ = run('curl -s http://127.0.0.1:5000/health')
o2, _ = run('curl -s http://127.0.0.1:8080/health')
print("===== SHOT5 curl =====\n:5000 -> " + o1 + "\n:8080 -> " + o2)

# 第6张：容器
o, _ = run("echo zsm123456 | sudo -S docker ps --filter name=env-monitor --format 'table {{.Names}}\\t{{.Status}}\\t{{.Ports}}' 2>/dev/null")
print("===== SHOT6 docker ps =====\n" + o)
o, _ = run("echo zsm123456 | sudo -S docker images env-monitor 2>/dev/null")
print("--- docker images ---\n" + o)

# 第7张：数据库
o, _ = run("mysql -uenvuser -penvpass123 env_monitor -e \"SELECT COUNT(*) AS total FROM sensor_data; SELECT id,location,temperature,humidity,created_at FROM sensor_data ORDER BY id DESC LIMIT 3;\" 2>/dev/null")
print("===== SHOT7 mysql =====\n" + o)

# 第8张：防火墙 + SELinux
o1, _ = run("echo zsm123456 | sudo -S firewall-cmd --list-ports 2>/dev/null")
o2, _ = run("getsebool httpd_can_network_connect")
print("===== SHOT8 firewall/selinux =====\nports: " + o1 + "\nselinux: " + o2)

cli.close()
