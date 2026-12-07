import paramiko, sys
sys.stdout.reconfigure(encoding='utf-8')

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('31.97.207.239', username='root', password='Pentacloud@2026', timeout=30)

# Try to read wp-config.php from Hostinger via curl
print("=== Reading wp-config.php from Hostinger ===")
_, o, _ = client.exec_command(
    'curl -sk -H "Host: pentacloudconsulting.com" '
    'https://82.180.142.220/wp-config.php 2>&1 | head -50'
)
result = o.read().decode('utf-8', errors='replace')
print(result if result else "Empty (PHP file - not served directly)")

# Try to get WordPress admin user via WP REST API
print("\n=== WordPress Users via REST API ===")
_, o, _ = client.exec_command(
    'curl -sk -H "Host: pentacloudconsulting.com" '
    '"https://82.180.142.220/wp-json/wp/v2/users" 2>&1'
)
print(o.read().decode('utf-8', errors='replace')[:500])

# Try to find MySQL credentials from a known file
print("\n=== Check wp-config via Hostinger ===")
_, o, _ = client.exec_command(
    'curl -sk -H "Host: pentacloudconsulting.com" '
    '"https://82.180.142.220/wp-json/wp/v2/users?per_page=5" 2>&1'
)
print(o.read().decode('utf-8', errors='replace')[:500])

client.close()
