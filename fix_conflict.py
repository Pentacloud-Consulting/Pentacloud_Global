import paramiko, sys
sys.stdout.reconfigure(encoding='utf-8')

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('31.97.207.239', username='root', password='Pentacloud@2026', timeout=30)

# Read the actual current config
print("=== Current config content (first 30 lines) ===")
_, o, _ = client.exec_command('head -30 /etc/nginx/sites-available/pentacloudconsulting.com 2>&1')
print(o.read().decode('utf-8', errors='replace'))

# Remove the .bak file that's causing conflict
print("\n=== Removing .bak files from sites-enabled ===")
_, o, _ = client.exec_command('rm -f /etc/nginx/sites-enabled/pentacloudconsulting.com.bak.* 2>&1 && echo "Removed"')
print(o.read().decode('utf-8', errors='replace'))

# Reload nginx
print("=== Reloading Nginx ===")
_, o, e = client.exec_command('nginx -t 2>&1 && systemctl reload nginx && echo "RELOAD OK"')
print(o.read().decode('utf-8', errors='replace'))
print(e.read().decode('utf-8', errors='replace'))

client.close()
