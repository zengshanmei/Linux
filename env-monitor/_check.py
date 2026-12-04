# -*- coding: utf-8 -*-
import paramiko
cli = paramiko.SSHClient(); cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect('192.168.88.130', username='zengshanmei', password='zsm123456', timeout=15)
cmds = [
    'tail -20 /opt/env-monitor/app.log',
    "ss -tlnp 2>/dev/null | grep -E ':5000|:80 '",
    'curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:5000/health',
    'curl -s http://127.0.0.1:5000/health',
]
for c in cmds:
    i, o, e = cli.exec_command(c, timeout=20)
    print('===', c)
    print(o.read().decode('utf-8', 'ignore'))
    err = e.read().decode('utf-8', 'ignore')
    if err.strip():
        print('[stderr]', err[:300])
cli.close()
