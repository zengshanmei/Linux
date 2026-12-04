# -*- coding: utf-8 -*-
"""修复1: 清理残留 mock_sensor 进程(与systemd双写)
   修复2: 重建容器并挂载 /etc/localtime 解决8小时时差"""
import paramiko, time

HOST, USER, PW = '192.168.88.130', 'zengshanmei', 'zsm123456'
cli = paramiko.SSHClient()
cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect(HOST, username=USER, password=PW, timeout=10)

def run(cmd, t=30):
    _, out, err = cli.exec_command(cmd, timeout=t)
    return out.read().decode(errors='replace').strip(), err.read().decode(errors='replace').strip()

# --- 1. 排查双写 ---
main_pid, _ = run("systemctl show env-sensor -p MainPID --value")
print(f"systemd MainPID = {main_pid}")
pids, _ = run("pgrep -f mock_sensor.py")
pid_list = [p for p in pids.splitlines() if p.strip()]
print(f"pgrep mock_sensor = {pid_list}")
strays = [p for p in pid_list if p != main_pid.strip()]
if strays:
    for p in strays:
        run(f"kill {p}")
        print(f"KILLED stray pid {p}")
else:
    print("NO stray process found")
time.sleep(1)
pids2, _ = run("pgrep -f mock_sensor.py")
print(f"after cleanup pgrep = {pids2.splitlines()}")

# --- 2. 重建容器(挂载宿主机时区) ---
o, e = run("echo zsm123456 | sudo -S docker rm -f env-monitor 2>/dev/null")
print(f"docker rm: {o}")
run_cmd = ("echo zsm123456 | sudo -S docker run -d --name env-monitor "
           "-p 8080:5000 --add-host=host.docker.internal:host-gateway "
           "-e DB_HOST=host.docker.internal "
           "-v /etc/localtime:/etc/localtime:ro "
           "--restart unless-stopped env-monitor:v1 2>/dev/null")
o, e = run(run_cmd)
print(f"docker run: {o[:20]}...")
time.sleep(3)
h_docker, _ = run("curl -s http://127.0.0.1:8080/health")
h_host, _ = run("date '+%Y-%m-%d %H:%M:%S'")
print(f"container health: {h_docker}")
print(f"host time       : {h_host}")

# --- 3. 复测单进程写入节奏 ---
r1, _ = run("mysql -uenvuser -penvpass123 env_monitor -e 'SELECT id,created_at FROM sensor_data ORDER BY id DESC LIMIT 2;' 2>/dev/null")
time.sleep(6)
r2, _ = run("mysql -uenvuser -penvpass123 env_monitor -e 'SELECT id,created_at FROM sensor_data ORDER BY id DESC LIMIT 2;' 2>/dev/null")
print(f"sample1:\n{r1}\nsample2(6s later):\n{r2}")

# --- 4. 总复测 ---
for name, cmd in [
    ("active", "systemctl is-active env-monitor env-sensor nginx mariadb docker"),
    ("docker", "echo zsm123456 | sudo -S docker ps --filter name=env-monitor --format '{{.Names}} {{.Status}} {{.Ports}}' 2>/dev/null"),
    ("nginx", "curl -s -o /dev/null -w 'HTTP %{http_code}' http://127.0.0.1/"),
    ("login_flow", "curl -s -c /tmp/c.txt -X POST -H 'Content-Type: application/json' -d '{\"username\":\"曾善美\",\"password\":\"200610zsm\"}' http://127.0.0.1/api/login"),
    ("authed_root", "curl -s -b /tmp/c.txt -o /dev/null -w 'HTTP %{http_code}' http://127.0.0.1/"),
]:
    o, _ = run(cmd)
    print(f"[{name}] {o}")
cli.close()
print("===== FIX DONE =====")
