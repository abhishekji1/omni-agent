#!/bin/bash
# Idempotent deploy on the instance. Copy to <project>/deploy/ec2/deploy.sh (commit it executable).
# Runs at every boot (systemd) and from CI (SSM send-command). Pulls main, loads every secret under
# SSM path /<APP_NAME>/ into a root-only env file, rebuilds the Docker image (project Dockerfile must
# listen on APP_PORT), and (re)starts the app plus Caddy (HTTPS via <ip-dashed>.sslip.io).
set -euo pipefail
# shellcheck disable=SC1091
source /etc/omni-app.conf   # APP_NAME, APP_PORT, APP_DIR (written by user-data)
cd "$APP_DIR"
git fetch --quiet --depth 1 origin main && git reset --hard --quiet origin/main

IMDS=http://169.254.169.254/latest
TOKEN=$(curl -sf -X PUT "$IMDS/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
md() { curl -sf -H "X-aws-ec2-metadata-token: $TOKEN" "$IMDS/meta-data/$1"; }
REGION=$(md placement/region)
PUBLIC_IP=$(md public-ipv4)
DOMAIN="${PUBLIC_IP//./-}.sslip.io"

# Secrets -> root-only env file (never on a command line). KEY = last path segment.
umask 077
install -d -m 700 "/etc/$APP_NAME"
aws ssm get-parameters-by-path --region "$REGION" --path "/$APP_NAME/" --with-decryption \
  --query 'Parameters[].[Name,Value]' --output text \
  | while IFS=$'\t' read -r name value; do printf '%s=%s\n' "${name##*/}" "$value"; done \
  > "/etc/$APP_NAME/app.env"

cat > "/etc/$APP_NAME/Caddyfile" <<EOF
$DOMAIN {
	encode gzip
	reverse_proxy app:$APP_PORT
}

:80 {
	encode gzip
	reverse_proxy app:$APP_PORT
}
EOF

docker build -q -t "$APP_NAME" "$APP_DIR"
docker network inspect "$APP_NAME" >/dev/null 2>&1 || docker network create "$APP_NAME"
docker rm -f "$APP_NAME" "$APP_NAME-caddy" >/dev/null 2>&1 || true
docker run -d --name "$APP_NAME" --network "$APP_NAME" --network-alias app --restart unless-stopped \
  --memory "${APP_MEMORY:-700m}" --env-file "/etc/$APP_NAME/app.env" "$APP_NAME"
docker run -d --name "$APP_NAME-caddy" --network "$APP_NAME" --restart unless-stopped \
  -p 80:80 -p 443:443 -v "/etc/$APP_NAME/Caddyfile:/etc/caddy/Caddyfile:ro" \
  -v "$APP_NAME-caddy-data:/data" caddy:2
docker image prune -f >/dev/null
echo "Deployed $(git rev-parse --short HEAD): https://$DOMAIN  (or http://$PUBLIC_IP)"
