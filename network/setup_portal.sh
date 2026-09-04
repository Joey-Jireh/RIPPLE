#!/bin/bash
# RIPPLE One-Click Linux Captive Portal Setup Script
# Run with sudo on Ubuntu / Debian Linux

set -e

echo "============================================================"
echo "  RIPPLE — Captive Portal & Server Setup Script (Linux)"
echo "============================================================"

if [ "$EUID" -ne 0 ]; then
  echo "Please run as root using: sudo ./setup_portal.sh"
  exit 1
fi

# 1. Install required system dependencies
echo "[1/5] Installing hostapd, dnsmasq, and iptables..."
apt update && apt install -y hostapd dnsmasq iptables python3-pip python3-venv nodejs npm

# 2. Configure Wireless Interface IP
echo "[2/5] Setting up wlan0 IP address (192.168.4.1)..."
ip link set wlan0 down || true
ip addr flush dev wlan0 || true
ip addr add 192.168.4.1/24 dev wlan0
ip link set wlan0 up

# 3. Configure HTTP Port 80 redirection to RIPPLE port 8000
echo "[3/5] Setting up iptables port redirection (80 -> 8000)..."
sysctl -w net.ipv4.ip_forward=1
iptables -t nat -A PREROUTING -i wlan0 -p tcp --dport 80 -j REDIRECT --to-port 8000

# 4. Start DNS & Access Point Services
echo "[4/5] Starting dnsmasq and hostapd..."
systemctl stop dnsmasq || true
systemctl stop hostapd || true

dnsmasq -C ./dnsmasq.conf &
hostapd ./hostapd.conf &

# 5. Start RIPPLE Unified Application Server
echo "[5/5] Launching RIPPLE Backend & Frontend..."
cd ..
python3 -m pip install -r requirements.txt
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
