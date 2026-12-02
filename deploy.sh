#!/bin/bash

# MatterSim Deployment Script
# Deploys the MatterSim web application to Ubuntu server

set -e

# Server configuration
SERVER_IP="192.168.0.236"
SERVER_USER="giritharan"
SERVER_PASSWORD="<YOUR_SERVER_PASSWORD>"
APP_DIR="/home/giritharan/mattersim"
REMOTE_APP_DIR="mattersim-deployment"

echo "========================================="
echo "MatterSim Deployment Script"
echo "========================================="
echo "Target Server: $SERVER_IP"
echo "User: $SERVER_USER"
echo "========================================="

# Check if sshpass is installed (for password-based SSH)
if ! command -v sshpass &> /dev/null; then
    echo "WARNING: sshpass not found. You'll need to enter password manually."
    echo "To install sshpass:"
    echo "  Ubuntu/Debian: sudo apt-get install sshpass"
    echo "  macOS: brew install hudochenkov/sshpass/sshpass"
    SSH_CMD="ssh"
    SCP_CMD="scp"
    RSYNC_CMD="rsync"
else
    SSH_CMD="sshpass -p '$SERVER_PASSWORD' ssh -o StrictHostKeyChecking=no"
    SCP_CMD="sshpass -p '$SERVER_PASSWORD' scp -o StrictHostKeyChecking=no"
    RSYNC_CMD="sshpass -p '$SERVER_PASSWORD' rsync -e 'ssh -o StrictHostKeyChecking=no'"
fi

echo ""
echo "Step 1: Testing SSH connection..."
$SSH_CMD ${SERVER_USER}@${SERVER_IP} "echo 'SSH connection successful!'" || {
    echo "ERROR: Cannot connect to server. Please check:"
    echo "  1. Server IP address is correct"
    echo "  2. Username and password are correct"
    echo "  3. Server is reachable from your network"
    exit 1
}

echo ""
echo "Step 2: Creating deployment directory on server..."
$SSH_CMD ${SERVER_USER}@${SERVER_IP} "mkdir -p ~/${REMOTE_APP_DIR}"

echo ""
echo "Step 3: Transferring application files..."
echo "This may take a few minutes depending on file size..."

# Create a temporary directory with files to deploy
TEMP_DIR=$(mktemp -d)
echo "Creating deployment package in $TEMP_DIR..."

# Copy mattersim-app directory
cp -r mattersim-app "$TEMP_DIR/"

# Copy mattersim core library
cp -r mattersim "$TEMP_DIR/"

# Copy deployment scripts
cp deployment/*.sh "$TEMP_DIR/" 2>/dev/null || echo "No deployment scripts found, skipping..."
cp deployment/*.service "$TEMP_DIR/" 2>/dev/null || echo "No service files found, skipping..."

# Transfer files using rsync (more efficient than scp)
$RSYNC_CMD -avz --progress "$TEMP_DIR/" ${SERVER_USER}@${SERVER_IP}:~/${REMOTE_APP_DIR}/

# Clean up temp directory
rm -rf "$TEMP_DIR"

echo ""
echo "Step 4: Running setup script on server..."
$SSH_CMD ${SERVER_USER}@${SERVER_IP} "bash ~/${REMOTE_APP_DIR}/server-setup.sh" || {
    echo "WARNING: Setup script failed. You may need to run it manually."
}

echo ""
echo "========================================="
echo "Deployment Complete!"
echo "========================================="
echo ""
echo "Application should be accessible at:"
echo "  http://$SERVER_IP:8501"
echo ""
echo "To check the service status:"
echo "  ssh ${SERVER_USER}@${SERVER_IP}"
echo "  sudo systemctl status mattersim"
echo ""
echo "To view logs:"
echo "  ssh ${SERVER_USER}@${SERVER_IP}"
echo "  sudo journalctl -u mattersim -f"
echo ""
echo "To restart the service:"
echo "  ssh ${SERVER_USER}@${SERVER_IP}"
echo "  sudo systemctl restart mattersim"
echo ""
