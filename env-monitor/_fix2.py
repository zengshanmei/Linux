# -*- coding: utf-8 -*-
import paramiko, time
cli = paramiko.SSHClient(); cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect('192.168.88.130', username='zengshanmei', password='zsm123456', timeout=15)

def run(cmd, timeout=30):
    i, o, e = cli.exec_command(cmd, timeout=timeout)
    return (o.read().decode('utf-8', 'ignore') + e.read().decode('utf-8', 'ignore')).strip()

print('[app.log]'); print(run('tail -15 /opt/env-monitor/app.log'))
# 重启并前台探测错误
run("pkill -f 'python3 app.py'; sleep 1; true")
print('[try start]', run('cd /opt/env-monitor && timeout 4 python3 app.py 2>&1 | head -20'))
ch = cli.get_transport().open_session()
ch.exec_command('cd /opt/env-monitor && nohup python3 app.py > app.log 2>&1 < /dev/null &')
time.sleep(3); ch.close()
print('[5000]', run("ss -tln | grep ':5000' ; curl -s http://127.0.0.1:5000/health"))
print('[80]', run('curl -s http://127.0.0.1/health'))
cli.close()
