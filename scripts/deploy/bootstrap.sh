#!/usr/bin/env bash
# =============================================================================
# Aether — Hetzner CPX31 Bootstrap Script
# =============================================================================
# Runs once on a fresh Ubuntu 22.04 / 24.04 Hetzner box.
# Idempotent: safe to re-run; skips completed steps.
#
# Usage (from your laptop, after creating the box and adding your SSH key):
#   scp scripts/deploy/bootstrap.sh root@<hetzner-ip>:/root/
#   ssh root@<hetzner-ip> "bash /root/bootstrap.sh"
#
# Then SSH back in as `aether` user with your key.
# =============================================================================

set -euo pipefail

AETHER_USER="aether"
TIMEZONE="Asia/Kolkata"
HOSTNAME_NEW="aether-prod-1"

log() { echo -e "\033[1;34m[bootstrap]\033[0m $*"; }
warn() { echo -e "\033[1;33m[bootstrap]\033[0m $*"; }
fail() { echo -e "\033[1;31m[bootstrap]\033[0m $*"; exit 1; }

# -----------------------------------------------------------------------------
# Sanity checks
# -----------------------------------------------------------------------------
[[ "$(id -u)" -eq 0 ]] || fail "Must run as root."
[[ -f /etc/os-release ]] && . /etc/os-release
[[ "$ID" == "ubuntu" ]] || fail "Expected Ubuntu; found $ID."

log "Starting Aether bootstrap on $PRETTY_NAME"

# -----------------------------------------------------------------------------
# 1. Hostname + timezone
# -----------------------------------------------------------------------------
log "Setting hostname → $HOSTNAME_NEW"
hostnamectl set-hostname "$HOSTNAME_NEW"
if ! grep -q "$HOSTNAME_NEW" /etc/hosts; then
    echo "127.0.1.1 $HOSTNAME_NEW" >> /etc/hosts
fi

log "Setting timezone → $TIMEZONE"
timedatectl set-timezone "$TIMEZONE"

# -----------------------------------------------------------------------------
# 2. System updates + base packages
# -----------------------------------------------------------------------------
log "Updating apt + installing base packages"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get upgrade -y -qq
apt-get install -y -qq \
    curl wget git vim htop tmux jq unzip \
    ufw fail2ban \
    ca-certificates gnupg lsb-release \
    python3 python3-pip \
    restic \
    prometheus-node-exporter

# -----------------------------------------------------------------------------
# 3. Aether non-root user
# -----------------------------------------------------------------------------
if ! id "$AETHER_USER" &>/dev/null; then
    log "Creating user → $AETHER_USER"
    useradd -m -s /bin/bash "$AETHER_USER"
    usermod -aG sudo "$AETHER_USER"
    echo "$AETHER_USER ALL=(ALL) NOPASSWD:ALL" > "/etc/sudoers.d/$AETHER_USER"
    chmod 440 "/etc/sudoers.d/$AETHER_USER"
else
    log "User $AETHER_USER already exists; skipping."
fi

# Copy root's SSH key to aether user (so you can SSH in as aether immediately)
if [[ -f /root/.ssh/authorized_keys && ! -f "/home/$AETHER_USER/.ssh/authorized_keys" ]]; then
    log "Copying SSH keys to $AETHER_USER"
    mkdir -p "/home/$AETHER_USER/.ssh"
    cp /root/.ssh/authorized_keys "/home/$AETHER_USER/.ssh/authorized_keys"
    chown -R "$AETHER_USER:$AETHER_USER" "/home/$AETHER_USER/.ssh"
    chmod 700 "/home/$AETHER_USER/.ssh"
    chmod 600 "/home/$AETHER_USER/.ssh/authorized_keys"
fi

# -----------------------------------------------------------------------------
# 4. SSH hardening
# -----------------------------------------------------------------------------
log "Hardening SSH"
SSHD_CONFIG=/etc/ssh/sshd_config
sed -i 's/^#*PermitRootLogin.*/PermitRootLogin no/' "$SSHD_CONFIG"
sed -i 's/^#*PasswordAuthentication.*/PasswordAuthentication no/' "$SSHD_CONFIG"
sed -i 's/^#*ChallengeResponseAuthentication.*/ChallengeResponseAuthentication no/' "$SSHD_CONFIG"
systemctl restart ssh || systemctl restart sshd

# -----------------------------------------------------------------------------
# 5. Firewall (UFW)
# -----------------------------------------------------------------------------
log "Configuring UFW firewall"
ufw --force reset
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp     comment 'SSH'
ufw allow 80/tcp     comment 'HTTP (Caddy)'
ufw allow 443/tcp    comment 'HTTPS (Caddy)'
ufw --force enable

# -----------------------------------------------------------------------------
# 6. fail2ban
# -----------------------------------------------------------------------------
log "Enabling fail2ban"
systemctl enable fail2ban
systemctl restart fail2ban

# -----------------------------------------------------------------------------
# 7. Docker + Compose
# -----------------------------------------------------------------------------
if ! command -v docker &>/dev/null; then
    log "Installing Docker"
    install -m 0755 -d /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    chmod a+r /etc/apt/keyrings/docker.gpg
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
        > /etc/apt/sources.list.d/docker.list
    apt-get update -qq
    apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    usermod -aG docker "$AETHER_USER"
    systemctl enable docker
else
    log "Docker already installed; skipping."
fi

# -----------------------------------------------------------------------------
# 8. Tailscale (optional but recommended)
# -----------------------------------------------------------------------------
if ! command -v tailscale &>/dev/null; then
    log "Installing Tailscale (run 'sudo tailscale up' after this script to join your tailnet)"
    curl -fsSL https://tailscale.com/install.sh | sh
else
    log "Tailscale already installed; skipping."
fi

# -----------------------------------------------------------------------------
# 9. Aether directory layout
# -----------------------------------------------------------------------------
AETHER_HOME="/home/$AETHER_USER/aether"
log "Creating Aether directory tree under $AETHER_HOME"
sudo -u "$AETHER_USER" mkdir -p \
    "$AETHER_HOME/infra/docker" \
    "$AETHER_HOME/infra/caddy" \
    "$AETHER_HOME/infra/prometheus" \
    "$AETHER_HOME/scripts/deploy" \
    "$AETHER_HOME/data/postgres" \
    "$AETHER_HOME/data/redis" \
    "$AETHER_HOME/data/qdrant" \
    "$AETHER_HOME/data/n8n" \
    "$AETHER_HOME/data/caddy" \
    "$AETHER_HOME/backups"

# -----------------------------------------------------------------------------
# 10. node-exporter (Prometheus baseline metrics)
# -----------------------------------------------------------------------------
log "Enabling prometheus-node-exporter"
systemctl enable prometheus-node-exporter
systemctl restart prometheus-node-exporter

# -----------------------------------------------------------------------------
# 11. Restic init for backups (placeholder; configure B2 credentials after)
# -----------------------------------------------------------------------------
log "Restic installed; configure B2 credentials and run 'restic init' later"

# -----------------------------------------------------------------------------
# 12. Summary
# -----------------------------------------------------------------------------
cat <<EOF

================================================================
✅ Aether bootstrap complete on $HOSTNAME_NEW.

Next steps (run as your laptop user):

  1. SSH in as the aether user:
       ssh aether@<hetzner-ip>

  2. Join Tailscale:
       sudo tailscale up

  3. Clone Aether repo into $AETHER_HOME (or scp infra/* files):
       cd ~/aether
       # place compose.prod.yml, Caddyfile, .env here

  4. Verify Docker:
       docker compose version

  5. Bring up the stack (after .env is configured):
       cd ~/aether/infra/docker
       docker compose -f compose.prod.yml up -d

  6. Apply schema:
       cat specs/DATABASE_SCHEMA.sql | docker compose exec -T postgres psql -U aether -d aether

  7. Configure restic for backups:
       export B2_ACCOUNT_ID=...
       export B2_ACCOUNT_KEY=...
       restic -r b2:aether-prod-backups:/ init

Day 2 of the Phase 0 playbook starts now.
================================================================
EOF
