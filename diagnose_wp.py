import paramiko, sys
sys.stdout.reconfigure(encoding='utf-8')

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('31.97.207.239', username='root', password='Pentacloud@2026', timeout=30)

# Follow redirects and see final URL + status
_, o, _ = client.exec_command(
    'curl -s -L -o /dev/null -w "Final status: %{http_code}\\nFinal URL: %{url_effective}\\n" '
    '--max-redirs 5 --connect-timeout 15 '
    'https://pentacloudconsulting.com/wp-login.php 2>&1'
)
print('wp-login.php follow redirects:')
print(o.read().decode('utf-8', errors='replace'))

# See the actual redirect location header
_, o, _ = client.exec_command(
    'curl -s -I --connect-timeout 10 '
    'https://pentacloudconsulting.com/wp-login.php 2>&1 | head -20'
)
print('wp-login.php headers:')
print(o.read().decode('utf-8', errors='replace'))

# Also check what WordPress thinks its URL is
_, o, _ = client.exec_command(
    'curl -s --connect-timeout 10 '
    '-H "Host: pentacloudconsulting.com" '
    'https://82.180.142.220/wp-json/ 2>&1 | python3 -c '
    '"import sys,json; d=json.load(sys.stdin); print(d.get(\'url\', \'N/A\'))" 2>&1 || echo "json parse failed"'
)
print('WordPress site URL:', o.read().decode('utf-8', errors='replace'))

client.close()
