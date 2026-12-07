import paramiko, sys
sys.stdout.reconfigure(encoding='utf-8')

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('31.97.207.239', username='root', password='Pentacloud@2026', timeout=30)

# Test 1: Direct to Hostinger IP with Host header (what nginx proxy does)
print("=== Test 1: Direct HTTPS to Hostinger IP ===")
_, o, _ = client.exec_command(
    'curl -sk -o /dev/null -w "Status: %{http_code}\\nLocation: %{redirect_url}\\n" '
    '-H "Host: pentacloudconsulting.com" '
    'https://82.180.142.220/wp-login.php 2>&1'
)
print(o.read().decode('utf-8', errors='replace'))

# Test 2: Direct HTTP to Hostinger IP
print("=== Test 2: Direct HTTP to Hostinger IP ===")
_, o, _ = client.exec_command(
    'curl -s -o /dev/null -w "Status: %{http_code}\\nLocation: %{redirect_url}\\n" '
    '-H "Host: pentacloudconsulting.com" '
    'http://82.180.142.220/wp-login.php 2>&1'
)
print(o.read().decode('utf-8', errors='replace'))

# Test 3: Check DNS — what does pentacloudconsulting.com resolve to?
print("=== Test 3: DNS Resolution ===")
_, o, _ = client.exec_command('dig +short pentacloudconsulting.com 2>&1')
print("pentacloudconsulting.com resolves to:", o.read().decode('utf-8', errors='replace'))

# Test 4: Check if nginx is actually routing wp-admin now
print("=== Test 4: Nginx config check for wp-admin ===")
_, o, _ = client.exec_command('grep -n "wp-admin\\|wp-login\\|82.180" /etc/nginx/sites-enabled/pentacloudconsulting.com | head -20')
print(o.read().decode('utf-8', errors='replace'))

client.close()
