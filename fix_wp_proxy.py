import paramiko
import sys
sys.stdout.reconfigure(encoding='utf-8')

NGINX_CONFIG = r"""server {
    server_name pentacloudconsulting.com www.pentacloudconsulting.com;

    # WordPress Admin & Core — Proxy to Hostinger (82.180.142.220)
    location ~ ^/(wp-admin|wp-login\.php|wp-cron\.php|xmlrpc\.php) {
        proxy_pass https://82.180.142.220;
        proxy_ssl_verify off;
        proxy_ssl_server_name on;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_http_version 1.1;
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
        proxy_buffering off;
        proxy_cookie_domain 82.180.142.220 pentacloudconsulting.com;
        proxy_cookie_path / /;
    }

    # WordPress Static Assets — Proxy to Hostinger
    location ~ ^/(wp-content|wp-includes)/ {
        proxy_pass https://82.180.142.220;
        proxy_ssl_verify off;
        proxy_ssl_server_name on;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_http_version 1.1;
        proxy_read_timeout 60;
        expires 7d;
        add_header Cache-Control "public";
    }

    # WordPress REST API — Proxy to Hostinger
    location /wp-json/ {
        proxy_pass https://82.180.142.220;
        proxy_ssl_verify off;
        proxy_ssl_server_name on;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_http_version 1.1;
        proxy_read_timeout 60;
        add_header Access-Control-Allow-Origin "*";
    }

    # Next.js App — Everything else
    location / {
        proxy_pass http://localhost:4002;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
    }

    listen 443 ssl;
    ssl_certificate /etc/letsencrypt/live/pentacloudconsulting.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/pentacloudconsulting.com/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;
}

server {
    listen 80;
    listen [::]:80;
    server_name pentacloudconsulting.com www.pentacloudconsulting.com;

    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }

    # WordPress Admin & Core — HTTP proxy to Hostinger
    location ~ ^/(wp-admin|wp-login\.php|wp-cron\.php|xmlrpc\.php) {
        proxy_pass http://82.180.142.220;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_http_version 1.1;
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
        proxy_buffering off;
        proxy_cookie_domain 82.180.142.220 pentacloudconsulting.com;
        proxy_cookie_path / /;
    }

    location ~ ^/(wp-content|wp-includes)/ {
        proxy_pass http://82.180.142.220;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_http_version 1.1;
    }

    location /wp-json/ {
        proxy_pass http://82.180.142.220;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_http_version 1.1;
    }

    location / {
        proxy_pass http://localhost:4002;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $http_x_forwarded_proto;
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
    }
}
"""

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('31.97.207.239', username='root', password='Pentacloud@2026', timeout=30)
print("Connected to VPS")

# Backup old config
_, o, _ = client.exec_command('cp /etc/nginx/sites-enabled/pentacloudconsulting.com /etc/nginx/sites-enabled/pentacloudconsulting.com.bak.$(date +%Y%m%d%H%M%S) 2>&1')
print("Backup:", o.read().decode('utf-8', errors='replace') or "done")

# Write new config via SFTP
sftp = client.open_sftp()
with sftp.open('/etc/nginx/sites-enabled/pentacloudconsulting.com', 'w') as f:
    f.write(NGINX_CONFIG)
sftp.close()
print("Config written successfully")

# Test nginx config
_, o, e = client.exec_command('nginx -t 2>&1')
test_out = o.read().decode('utf-8', errors='replace') + e.read().decode('utf-8', errors='replace')
print("NGINX TEST:", test_out)

if 'successful' in test_out or 'ok' in test_out.lower():
    # Reload nginx
    _, o, e = client.exec_command('systemctl reload nginx 2>&1')
    reload_out = o.read().decode('utf-8', errors='replace') + e.read().decode('utf-8', errors='replace')
    print("NGINX RELOAD:", reload_out or "OK - reloaded successfully")
    print("\nDONE! wp-admin is now proxied to Hostinger WordPress!")
else:
    print("Nginx config has errors — restoring backup...")
    _, o, _ = client.exec_command('ls /etc/nginx/sites-enabled/pentacloudconsulting.com.bak.* | tail -1 | xargs -I{} cp {} /etc/nginx/sites-enabled/pentacloudconsulting.com 2>&1')
    print("Restored:", o.read().decode('utf-8', errors='replace'))

client.close()
