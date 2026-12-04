# -*- coding: utf-8 -*-
"""最终验证：VM 内部 + Windows 外部 全链路"""
import paramiko
cli = paramiko.SSHClient(); cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect('192.168.88.130', username='zengshanmei', password='zsm123456', timeout=15)

def run(cmd, timeout=30):
    i, o, e = cli.exec_command(cmd, timeout=timeout)
    return (o.read().decode('utf-8', 'ignore') + e.read().decode('utf-8', 'ignore')).strip()

print('== VM 内部 ==')
print('[80 health]', run('curl -s http://127.0.0.1/health'))
print('[5000 health]', run('curl -s http://127.0.0.1:5000/health'))
print('[8080 health]', run('curl -s http://127.0.0.1:8080/health'))
cli.close()

print('== Windows 外部 ==')
import urllib.request
for url in ['http://192.168.88.130/health', 'http://192.168.88.130:5000/health',
            'http://192.168.88.130:8080/health', 'http://192.168.88.130/login']:
    try:
        r = urllib.request.urlopen(url, timeout=8)
        body = r.read()[:80].decode('utf-8', 'ignore').replace('\n', ' ')
        print('OK', r.status, url, '->', body)
    except Exception as ex:
        print('FAIL', url, ex)
print('VERIFY DONE')
