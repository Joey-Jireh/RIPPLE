#!/usr/bin/env bash

# Stop on any error
set -e

PROJECT_DIR=$(pwd)
IMAGE_NAME="ripple-portal-test"
CONTAINER_NAME="ripple_portal_test"
LOG_FILE="portal_test_results.txt"

# Build Docker image
echo "[BUILD] Building Docker image $IMAGE_NAME..."

docker build -t $IMAGE_NAME -f Dockerfile.portal-test . > "$LOG_FILE" 2>&1

echo "[RUN] Starting privileged container..."
# Run container in background (detached)

docker run --name $CONTAINER_NAME --rm -d \
  --privileged \
  --cap-add=NET_ADMIN \
  --network=host \
  -v "$PROJECT_DIR":/app \
  $IMAGE_NAME >> "$LOG_FILE" 2>&1

# Give services a moment to start
sleep 10

# Helper to log command output
log_cmd() {
  echo "[CMD] $*" >> "$LOG_FILE"
  "$@" >> "$LOG_FILE" 2>&1
}

# Check interface configuration
log_cmd docker exec $CONTAINER_NAME ip addr show wlan0

# Verify iptables NAT rule
log_cmd docker exec $CONTAINER_NAME iptables -t nat -L PREROUTING -n -v

# Verify dnsmasq and hostapd processes are running
log_cmd docker exec $CONTAINER_NAME pgrep dnsmasq || echo "dnsmasq not running" >> "$LOG_FILE"
log_cmd docker exec $CONTAINER_NAME pgrep hostapd || echo "hostapd not running" >> "$LOG_FILE"

# Test backend health endpoint (assumes /health returns 200)
log_cmd docker exec $CONTAINER_NAME curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/health

# Cleanup container
echo "[CLEANUP] Stopping container..." >> "$LOG_FILE"

docker stop $CONTAINER_NAME >> "$LOG_FILE" 2>&1

echo "[DONE] Test completed. Results are in $LOG_FILE" >> "$LOG_FILE"
