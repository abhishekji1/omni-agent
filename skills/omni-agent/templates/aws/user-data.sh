#!/bin/bash
# EC2 first boot (Amazon Linux 2023). Copy to <project>/deploy/ec2/user-data.sh.
# aws_ec2.sh fills the __PLACEHOLDERS__. Installs Docker, clones the repo, and registers a
# boot-time systemd unit that runs deploy.sh (so HTTPS follows the new IP after stop/start).
set -euxo pipefail
REPO_URL="__REPO_URL__"
APP_NAME="__APP_NAME__"
APP_PORT="__APP_PORT__"
APP_DIR="/opt/$APP_NAME"

# 1 GB swap: t3.micro has 1 GB RAM and docker builds spike.
if [ ! -f /swapfile ]; then
  dd if=/dev/zero of=/swapfile bs=1M count=1024
  chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
  echo '/swapfile swap swap defaults 0 0' >> /etc/fstab
fi

dnf install -y docker git
systemctl enable --now docker
[ -d "$APP_DIR/.git" ] || git clone --depth 1 "$REPO_URL" "$APP_DIR"

install -d -m 700 "/etc/$APP_NAME"
printf 'APP_NAME=%s\nAPP_PORT=%s\nAPP_DIR=%s\n' "$APP_NAME" "$APP_PORT" "$APP_DIR" > /etc/omni-app.conf

cat > "/etc/systemd/system/$APP_NAME.service" <<EOF
[Unit]
Description=$APP_NAME: pull, build and start containers at boot
Requires=docker.service
After=docker.service network-online.target
Wants=network-online.target

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/bin/bash $APP_DIR/deploy/ec2/deploy.sh
TimeoutStartSec=900

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now "$APP_NAME.service"
