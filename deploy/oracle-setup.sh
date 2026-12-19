#!/usr/bin/env bash
# One-time setup on a fresh Oracle Cloud Ubuntu 24.04 VM (Ampere A1, arm64).
#   curl -fsSL https://raw.githubusercontent.com/ADITYAGPT11/crypto_dashboard/main/deploy/oracle-setup.sh | bash
# Then fill in .env and start (deploy/README.md, steps 4-5).
set -euo pipefail

# Docker Engine + compose plugin (official convenience script).
if ! command -v docker >/dev/null; then
  curl -fsSL https://get.docker.com | sudo sh
  sudo usermod -aG docker "$USER"
fi

# Oracle's Ubuntu images block everything but SSH in iptables: open 80 and 443.
# (The VCN security list must allow them too: deploy/README.md, step 2.)
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 80 -j ACCEPT
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 443 -j ACCEPT
sudo iptables -I INPUT 6 -m state --state NEW -p udp --dport 443 -j ACCEPT
sudo apt-get install -y netfilter-persistent iptables-persistent
sudo netfilter-persistent save

# The code.
if [ ! -d crypto_dashboard ]; then
  git clone https://github.com/ADITYAGPT11/crypto_dashboard.git
fi
cd crypto_dashboard
[ -f .env ] || cp deploy/env.prod.example .env
echo "Done. Log out and back in (docker group), edit ~/crypto_dashboard/.env, then start it."
