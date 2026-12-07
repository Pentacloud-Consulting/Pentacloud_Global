import paramiko, sys
sys.stdout.reconfigure(encoding='utf-8')

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('31.97.207.239', username='root', password='Pentacloud@2026', timeout=30)

# Check all nginx configs with pentacloudconsulting.com
print("=== All nginx configs containing pentacloudconsulting.com ===")
_, o, _ = client.exec_command('grep -rl "pentacloudconsulting.com" /etc/nginx/sites-enabled/ 2>&1')
print(o.read().decode('utf-8', errors='replace'))

# List all files in sites-enabled
print("=== All files in sites-enabled ===")
_, o, _ = client.exec_command('ls -la /etc/nginx/sites-enabled/ 2>&1')
print(o.read().decode('utf-8', errors='replace'))

# Check which config nginx is actually using (first match wins alphabetically)
print("=== nginx.conf include path ===")
_, o, _ = client.exec_command('grep -n "sites-enabled" /etc/nginx/nginx.conf 2>&1')
print(o.read().decode('utf-8', errors='replace'))

client.close()
