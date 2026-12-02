#!/bin/bash

# MatterSim Server Setup - Automated with sudo password
# This script handles sudo password automatically

set -e

# Configuration
APP_DIR="$HOME/mattersim-deployment"
VENV_DIR="$APP_DIR/venv"
SERVICE_NAME="mattersim"
STREAMLIT_CONFIG_DIR="$HOME/.streamlit"
SUDO_PASSWORD="<YOUR_SERVER_PASSWORD>"

echo "========================================="
echo "MatterSim Server Setup (Automated)"
echo "========================================="

# Ensure we're in the right directory
if [ ! -d "$APP_DIR" ]; then
    echo "ERROR: Application directory not found: $APP_DIR"
    exit 1
fi

cd "$APP_DIR"

echo ""
echo "Step 1: Updating system packages..."
echo "$SUDO_PASSWORD" | sudo -S apt-get update

echo ""
echo "Step 2: Installing system dependencies..."
echo "$SUDO_PASSWORD" | sudo -S apt-get install -y \
    python3.10 \
    python3.10-venv \
    python3-pip \
    git \
    build-essential \
    cmake \
    libopenblas-dev \
    liblapack-dev \
    gfortran \
    wget \
    curl

echo ""
echo "Step 3: Creating Python virtual environment..."
python3.10 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"

echo ""
echo "Step 4: Upgrading pip..."
pip install --upgrade pip setuptools wheel

echo ""
echo "Step 5: Installing PyTorch (CPU-only version) FIRST..."
# CRITICAL: Install CPU-only PyTorch BEFORE MatterSim to prevent CUDA installation
echo "Installing PyTorch CPU-only (this avoids huge CUDA packages)..."
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

echo ""
echo "Step 6: Installing MatterSim core library..."
cd "$APP_DIR/mattersim"
# Install without dependencies to avoid reinstalling torch
pip install -e . --no-deps
# Now install MatterSim's other dependencies (torch is already installed)
pip install ase numpy scipy matplotlib pymatgen

echo ""
echo "Step 7: Installing remaining web app dependencies..."
cd "$APP_DIR/mattersim-app"
# Use CPU-only requirements if available
if [ -f "requirements-cpu.txt" ]; then
    echo "Using CPU-optimized requirements..."
    pip install -r requirements-cpu.txt
else
    echo "Using standard requirements..."
    pip install -r requirements.txt
fi

echo ""
echo "Step 8: Creating Streamlit configuration..."
mkdir -p "$STREAMLIT_CONFIG_DIR"
cp "$APP_DIR/deployment/streamlit-config.toml" "$STREAMLIT_CONFIG_DIR/config.toml" 2>/dev/null || echo "Note: Using default Streamlit config"

echo ""
echo "Step 9: Creating systemd service..."
if [ -f "$APP_DIR/deployment/mattersim.service" ]; then
    echo "$SUDO_PASSWORD" | sudo -S cp "$APP_DIR/deployment/mattersim.service" /etc/systemd/system/${SERVICE_NAME}.service
else
    echo "$SUDO_PASSWORD" | sudo -S tee /etc/systemd/system/${SERVICE_NAME}.service > /dev/null <<EOF
[Unit]
Description=MatterSim Web Application
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$APP_DIR/mattersim-app
Environment="PATH=$VENV_DIR/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
Environment="PYTHONPATH=$APP_DIR/mattersim/src:\$PYTHONPATH"
ExecStart=$VENV_DIR/bin/streamlit run app.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
fi

echo ""
echo "Step 10: Configuring firewall..."
if command -v ufw &> /dev/null; then
    if echo "$SUDO_PASSWORD" | sudo -S ufw status | grep -q "Status: active"; then
        echo "Firewall is active, adding rule for port 8501..."
        echo "$SUDO_PASSWORD" | sudo -S ufw allow 8501/tcp
    else
        echo "Firewall is not active, skipping configuration"
    fi
else
    echo "UFW not installed, skipping firewall configuration"
fi

echo ""
echo "Step 11: Creating log directory..."
echo "$SUDO_PASSWORD" | sudo -S mkdir -p /var/log/mattersim
echo "$SUDO_PASSWORD" | sudo -S chown $USER:$USER /var/log/mattersim

echo ""
echo "Step 12: Enabling and starting the service..."
echo "$SUDO_PASSWORD" | sudo -S systemctl daemon-reload
echo "$SUDO_PASSWORD" | sudo -S systemctl enable ${SERVICE_NAME}
echo "$SUDO_PASSWORD" | sudo -S systemctl restart ${SERVICE_NAME}

echo ""
echo "Step 13: Checking service status..."
sleep 5
echo "$SUDO_PASSWORD" | sudo -S systemctl status ${SERVICE_NAME} --no-pager || true

echo ""
echo "Step 14: Verifying application is responding..."
sleep 3
if curl -s http://localhost:8501 > /dev/null; then
    echo "✓ Application is responding!"
else
    echo "⚠ Warning: Application may not be fully started yet. Check logs with:"
    echo "  sudo journalctl -u ${SERVICE_NAME} -f"
fi

echo ""
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "Service is running at:"
echo "  http://$(hostname -I | awk '{print $1}'):8501"
echo ""
echo "Useful commands:"
echo "  Check status:  sudo systemctl status ${SERVICE_NAME}"
echo "  View logs:     sudo journalctl -u ${SERVICE_NAME} -f"
echo "  Restart:       sudo systemctl restart ${SERVICE_NAME}"
echo "  Stop:          sudo systemctl stop ${SERVICE_NAME}"
echo ""
