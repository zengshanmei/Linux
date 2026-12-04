# -*- coding: utf-8 -*-
import paramiko, time
HOST, USER, PWD = '192.168.88.130', 'zengshanmei', 'zsm123456'
cli = paramiko.SSHClient(); cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
cli.connect(HOST, username=USER, password=PWD, timeout=15)

def run(cmd, sudo=False, timeout=30):
    if sudo:
        cmd = "echo %s | sudo -S bash -c '%s'" % (PWD, cmd.replace("'", "'\\''"))
    i, o, e = cli.exec_command(cmd, timeout=timeout, get_pty=sudo)
    return (o.read().decode('utf-8', 'ignore') + e.read().decode('utf-8', 'ignore')).strip()

print('[journal]', run('journalctl -u env-monitor --no-pager -n 15', sudo=True))
print('[ss all]', run("ss -tlnp 2>/dev/null | grep python"))
cli.close()
