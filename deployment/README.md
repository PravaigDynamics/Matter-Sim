# MatterSim Deployment Guide

This directory contains scripts and configuration files for deploying the MatterSim web application to an Ubuntu server.

## Server Requirements

**Target Server: PDPLBLRPROD241**
- IP Address: 192.168.0.236
- OS: Ubuntu 22.04 LTS Server
- RAM: 4-8GB
- CPU: 4 cores
- Storage: 20GB SSD
- Network: 100Mbps+ connection

**Credentials:**
- Username: giritharan
- Password: <YOUR_SERVER_PASSWORD>

## Quick Deployment

### From Windows (Current System)

1. **Install Git Bash** (if not already installed):
   - Download from: https://git-scm.com/download/win
   - Git Bash provides a Unix-like terminal on Windows

2. **Open Git Bash** and navigate to the project directory:
   ```bash
   cd /d/Mattersim
   ```

3. **Make the deployment script executable:**
   ```bash
   chmod +x deploy.sh
   ```

4. **Run the deployment:**
   ```bash
   ./deploy.sh
   ```

The script will:
- Test SSH connection
- Transfer all necessary files
- Set up the Python environment
- Install dependencies
- Configure the service
- Start the application

### Manual Deployment (Alternative)

If you prefer to deploy manually or the automated script fails:

#### 1. Transfer Files to Server

Using WinSCP, FileZilla, or command line:

```bash
# Using SCP (from Git Bash or WSL)
scp -r mattersim mattersim-app deployment giritharan@192.168.0.236:~/mattersim-deployment/
```

#### 2. SSH into the Server

```bash
ssh giritharan@192.168.0.236
```

#### 3. Run the Setup Script

```bash
cd ~/mattersim-deployment
chmod +x deployment/server-setup.sh
./deployment/server-setup.sh
```

## Post-Deployment

### Accessing the Application

Open a web browser and navigate to:
```
http://192.168.0.236:8501
```

### Managing the Service

```bash
# Check status
sudo systemctl status mattersim

# View logs
sudo journalctl -u mattersim -f

# Restart service
sudo systemctl restart mattersim

# Stop service
sudo systemctl stop mattersim

# Start service
sudo systemctl start mattersim
```

### Updating the Application

To update the application after making changes:

1. **Transfer updated files:**
   ```bash
   scp -r mattersim-app/app.py giritharan@192.168.0.236:~/mattersim-deployment/mattersim-app/
   ```

2. **Restart the service:**
   ```bash
   ssh giritharan@192.168.0.236 "sudo systemctl restart mattersim"
   ```

## Troubleshooting

### Cannot Connect to Server

**Check network connectivity:**
```bash
ping 192.168.0.236
```

**Check if SSH is running on server:**
```bash
telnet 192.168.0.236 22
```

### Application Not Starting

**Check service logs:**
```bash
ssh giritharan@192.168.0.236
sudo journalctl -u mattersim -n 100 --no-pager
```

**Common issues:**
1. **Python dependencies missing:** Re-run the setup script
2. **Port 8501 already in use:** Change port in service file
3. **Permission issues:** Check file ownership and permissions

### Firewall Issues

**Check if port is open:**
```bash
sudo ufw status
```

**Open port if needed:**
```bash
sudo ufw allow 8501/tcp
```

### Service Won't Start

**Check Python environment:**
```bash
source ~/mattersim-deployment/venv/bin/activate
cd ~/mattersim-deployment/mattersim-app
streamlit run app.py
```

This will run Streamlit in foreground mode to see detailed error messages.

## Configuration Files

### Service File Location
```
/etc/systemd/system/mattersim.service
```

### Application Directory
```
/home/giritharan/mattersim-deployment/
├── mattersim/              # Core library
├── mattersim-app/          # Web application
│   ├── app.py              # Main application
│   ├── requirements.txt    # Dependencies
│   ├── utils/              # Utility modules
│   └── examples/           # Example structures
└── venv/                   # Python virtual environment
```

### Log Files
```
# Service logs
sudo journalctl -u mattersim

# Streamlit logs
~/mattersim-deployment/mattersim-app/.streamlit/
```

## Advanced Configuration

### Changing the Port

Edit the service file:
```bash
sudo nano /etc/systemd/system/mattersim.service
```

Change the port in the ExecStart line:
```
ExecStart=.../streamlit run app.py --server.port=8502 ...
```

Reload and restart:
```bash
sudo systemctl daemon-reload
sudo systemctl restart mattersim
```

### Using NGINX Reverse Proxy

If you want to serve on port 80/443 with SSL:

1. **Install NGINX:**
   ```bash
   sudo apt-get install nginx
   ```

2. **Create NGINX config:**
   ```bash
   sudo nano /etc/nginx/sites-available/mattersim
   ```

3. **Add configuration:**
   ```nginx
   server {
       listen 80;
       server_name 192.168.0.236;

       location / {
           proxy_pass http://localhost:8501;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

4. **Enable and restart:**
   ```bash
   sudo ln -s /etc/nginx/sites-available/mattersim /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

### GPU Support

If the server has an NVIDIA GPU:

1. **Install NVIDIA drivers:**
   ```bash
   sudo apt-get install nvidia-driver-535
   ```

2. **Install CUDA toolkit:**
   ```bash
   wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-ubuntu2204.pin
   sudo mv cuda-ubuntu2204.pin /etc/apt/preferences.d/cuda-repository-pin-600
   wget https://developer.download.nvidia.com/compute/cuda/12.2.0/local_installers/cuda-repo-ubuntu2204-12-2-local_12.2.0-535.54.03-1_amd64.deb
   sudo dpkg -i cuda-repo-ubuntu2204-12-2-local_12.2.0-535.54.03-1_amd64.deb
   sudo cp /var/cuda-repo-ubuntu2204-12-2-local/cuda-*-keyring.gpg /usr/share/keyrings/
   sudo apt-get update
   sudo apt-get -y install cuda
   ```

3. **Install PyTorch with CUDA:**
   ```bash
   source ~/mattersim-deployment/venv/bin/activate
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

## Security Considerations

1. **Change default password** for the giritharan user
2. **Set up SSH key authentication** instead of password
3. **Configure firewall** to only allow necessary ports
4. **Keep system updated:**
   ```bash
   sudo apt-get update && sudo apt-get upgrade
   ```
5. **Consider using HTTPS** with SSL certificates
6. **Implement authentication** in Streamlit if exposing to internet

## Backup and Recovery

### Backup Application Data

```bash
# Backup configuration and data
tar -czf mattersim-backup-$(date +%Y%m%d).tar.gz ~/mattersim-deployment/mattersim-app/outputs/
```

### Restore from Backup

```bash
tar -xzf mattersim-backup-YYYYMMDD.tar.gz -C ~/mattersim-deployment/mattersim-app/
sudo systemctl restart mattersim
```

## Support

For issues or questions:
- Check the logs: `sudo journalctl -u mattersim -f`
- Review the application README: [mattersim-app/README.md](../mattersim-app/README.md)
- MatterSim documentation: https://github.com/microsoft/mattersim

## Version History

- **v1.0.0**: Initial deployment configuration
  - Systemd service setup
  - Automated deployment scripts
  - Basic firewall configuration
