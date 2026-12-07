import paramiko, sys
sys.stdout.reconfigure(encoding='utf-8')

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('31.97.207.239', username='root', password='Pentacloud@2026', timeout=30)

# Test if wp-login is reachable
_, o, _ = client.exec_command(
    'curl -s -o /dev/null -w "%{http_code}" --connect-timeout 10 '
    'https://pentacloudconsulting.com/wp-login.php 2>&1'
)
print('wp-login.php HTTP status:', o.read().decode('utf-8', errors='replace'))

# Test wp-admin
_, o, _ = client.exec_command(
    'curl -s -o /dev/null -w "%{http_code}" --connect-timeout 10 '
    'https://pentacloudconsulting.com/wp-admin/ 2>&1'
)
print('wp-admin HTTP status:', o.read().decode('utf-8', errors='replace'))

# Test wp-json (REST API)
_, o, _ = client.exec_command(
    'curl -s -o /dev/null -w "%{http_code}" --connect-timeout 10 '
    'https://pentacloudconsulting.com/wp-json/wp/v2/posts?per_page=1 2>&1'
)
print('wp-json API status:', o.read().decode('utf-8', errors='replace'))

client.close()
