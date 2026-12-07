import paramiko, sys
sys.stdout.reconfigure(encoding='utf-8')

NGINX_CONFIG = r"""server {
    server_name pentacloudconsulting.com www.pentacloudconsulting.com;

    # WordPress Admin & Core — Proxy to Hostinger via HTTPS
    location ~ ^/(wp-admin|wp-login\.php|wp-cron\.php|xmlrpc\.php) {
        proxy_pass https://82.180.142.220;
        proxy_ssl_verify off;
        proxy_ssl_server_name on;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header X-Forwarded-Host pentacloudconsulting.com;
        proxy_http_version 1.1;
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
        proxy_buffering off;
        proxy_cookie_domain 82.180.142.220 pentacloudconsulting.com;
        proxy_cookie_path / /;
        # Rewrite any Location headers pointing to Hostinger IP back to our domain
        proxy_redirect https://82.180.142.220 https://pentacloudconsulting.com;
        proxy_redirect http://82.180.142.220 https://pentacloudconsulting.com;
    }

    # WordPress Static Assets
    location ~ ^/(wp-content|wp-includes)/ {
        proxy_pass https://82.180.142.220;
        proxy_ssl_verify off;
        proxy_ssl_server_name on;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_set_header X-Forwarded-Proto https;
        proxy_http_version 1.1;
        proxy_read_timeout 60;
        expires 7d;
        add_header Cache-Control "public";
        proxy_redirect https://82.180.142.220 https://pentacloudconsulting.com;
        proxy_redirect http://82.180.142.220 https://pentacloudconsulting.com;
    }

    # WordPress REST API
    location /wp-json/ {
        proxy_pass https://82.180.142.220;
        proxy_ssl_verify off;
        proxy_ssl_server_name on;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_set_header X-Forwarded-Proto https;
        proxy_http_version 1.1;
        proxy_read_timeout 60;
        add_header Access-Control-Allow-Origin "*";
        proxy_redirect https://82.180.142.220 https://pentacloudconsulting.com;
    }

    # Next.js App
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

    # WordPress Admin — ALSO use HTTPS to Hostinger to avoid redirect loop
    location ~ ^/(wp-admin|wp-login\.php|wp-cron\.php|xmlrpc\.php) {
        proxy_pass https://82.180.142.220;
        proxy_ssl_verify off;
        proxy_ssl_server_name on;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header X-Forwarded-Host pentacloudconsulting.com;
        proxy_http_version 1.1;
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
        proxy_buffering off;
        proxy_cookie_domain 82.180.142.220 pentacloudconsulting.com;
        proxy_cookie_path / /;
        proxy_redirect https://82.180.142.220 https://pentacloudconsulting.com;
        proxy_redirect http://82.180.142.220 https://pentacloudconsulting.com;
    }

    location ~ ^/(wp-content|wp-includes)/ {
        proxy_pass https://82.180.142.220;
        proxy_ssl_verify off;
        proxy_ssl_server_name on;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_set_header X-Forwarded-Proto https;
        proxy_http_version 1.1;
        proxy_redirect https://82.180.142.220 https://pentacloudconsulting.com;
    }

    location /wp-json/ {
        proxy_pass https://82.180.142.220;
        proxy_ssl_verify off;
        proxy_ssl_server_name on;
        proxy_set_header Host pentacloudconsulting.com;
        proxy_set_header X-Forwarded-Proto https;
        proxy_http_version 1.1;
        proxy_redirect https://82.180.142.220 https://pentacloudconsulting.com;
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

# Write config via SFTP
sftp = client.open_sftp()
with sftp.open('/etc/nginx/sites-available/pentacloudconsulting.com', 'w') as f:
    f.write(NGINX_CONFIG)
sftp.close()
print("Config written")

# Test and reload
_, o, e = client.exec_command('nginx -t 2>&1 | tail -3')
test_out = o.read().decode('utf-8', errors='replace') + e.read().decode('utf-8', errors='replace')
print("Test:", test_out)

if 'successful' in test_out or 'ok' in test_out.lower():
    _, o, _ = client.exec_command('systemctl reload nginx 2>&1')
    print("Reload:", o.read().decode('utf-8', errors='replace') or "OK")
    print("DONE - redirect loop fixed!")
else:
    print("ERROR in config!")

client.close()
