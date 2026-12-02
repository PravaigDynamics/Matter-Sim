# MatterSim Deployment Guide

## Quick Start - Deploy Now!

### Easiest Method (Windows - Double-Click)

1. Double-click: **`deploy-simple.bat`**
2. Follow the on-screen instructions
3. Access the app at: **http://192.168.0.236:8501**

### Recommended Method (PowerShell)

```powershell
cd D:\Mattersim
.\deploy.ps1
```

That's it! The script handles everything automatically.

---

## Server Information

**Target Server:** PDPLBLRPROD241
- **IP Address:** 192.168.0.236
- **OS:** Ubuntu 22.04 LTS Server
- **Username:** giritharan
- **Password:** <YOUR_SERVER_PASSWORD>
- **App URL:** http://192.168.0.236:8501

---

## What Gets Deployed

The MatterSim web application is a **Streamlit-based interface** for atomistic simulations using Microsoft's MatterSim machine learning force field.

**Features:**
- Interactive 3D molecular visualization
- Single-point energy/force calculations
- Structure optimization (BFGS, FIRE)
- Molecular dynamics simulations
- Multiple file format support (XYZ, CIF, POSCAR, PDB)
- Real-time results and analysis

**Requirements:**
- Python 3.10+
- ~2GB storage for application
- 4-8GB RAM
- CPU or optional CUDA GPU

---

## Deployment Methods

### Method 1: Automated PowerShell Script (Recommended)

**Best for:** Windows users comfortable with PowerShell

1. Open **PowerShell**
2. Navigate to project:
   ```powershell
   cd D:\Mattersim
   ```
3. Run deployment:
   ```powershell
   .\deploy.ps1
   ```

**What it does:**
- ✓ Tests SSH connectivity
- ✓ Transfers all files (mattersim, mattersim-app, deployment scripts)
- ✓ Runs server setup automatically
- ✓ Configures systemd service
- ✓ Starts the application

**Time:** ~10-15 minutes

---

### Method 2: Simple Batch Script

**Best for:** Users who prefer simple double-click execution

1. Double-click: **`deploy-simple.bat`**
2. Follow prompts

**What it does:**
- ✓ Uses WinSCP if available
- ✓ Provides manual instructions otherwise
- ✓ Guides through each step

**Time:** ~10-20 minutes (depending on manual steps)

---

### Method 3: Git Bash / WSL

**Best for:** Users familiar with Unix/Linux commands

1. Open **Git Bash** or **WSL**
2. Navigate to project:
   ```bash
   cd /d/Mattersim  # Git Bash
   # OR
   cd /mnt/d/Mattersim  # WSL
   ```
3. Run deployment:
   ```bash
   chmod +x deploy.sh
   ./deploy.sh
   ```

**Time:** ~10-15 minutes

---

### Method 4: Manual Deployment

**Best for:** Users who want full control or automated scripts fail

See detailed instructions in:
- **[deployment/WINDOWS-DEPLOYMENT.md](deployment/WINDOWS-DEPLOYMENT.md)** - Complete Windows guide
- **[deployment/README.md](deployment/README.md)** - Server-side details

**Steps:**
1. Transfer files using WinSCP/FileZilla
2. SSH into server
3. Run `bash deployment/server-setup.sh`

**Time:** ~15-30 minutes

---

## Post-Deployment

### Accessing the Application

Open a web browser and go to:
```
http://192.168.0.236:8501
```

### Managing the Service

SSH into the server:
```bash
ssh giritharan@192.168.0.236
```

**Common commands:**

```bash
# Check service status
sudo systemctl status mattersim

# View real-time logs
sudo journalctl -u mattersim -f

# Restart service
sudo systemctl restart mattersim

# Stop service
sudo systemctl stop mattersim

# Start service
sudo systemctl start mattersim

# View recent logs (last 100 lines)
sudo journalctl -u mattersim -n 100 --no-pager
```

### Verifying Deployment

1. **Check service is running:**
   ```bash
   sudo systemctl status mattersim
   ```
   Should show: `Active: active (running)`

2. **Test locally on server:**
   ```bash
   curl http://localhost:8501
   ```
   Should return HTML content

3. **Test from your Windows machine:**
   ```bash
   ping 192.168.0.236
   ```
   Then open: http://192.168.0.236:8501 in browser

4. **Check port is open:**
   ```bash
   sudo netstat -tlnp | grep 8501
   ```

---

## Updating the Application

### Quick Update (Code Changes Only)

If you only modified **`app.py`** or Python files:

```bash
# From Windows
scp -r mattersim-app\app.py giritharan@192.168.0.236:~/mattersim-deployment/mattersim-app/
ssh giritharan@192.168.0.236 "sudo systemctl restart mattersim"
```

### Full Update (Dependencies Changed)

If you modified **`requirements.txt`** or added dependencies:

```bash
# SSH to server
ssh giritharan@192.168.0.236

# Update code and dependencies
cd ~/mattersim-deployment/mattersim-app
source ../venv/bin/activate
pip install -r requirements.txt --upgrade

# Restart service
sudo systemctl restart mattersim
```

### Complete Redeployment

If major changes were made:

```powershell
# From Windows
.\deploy.ps1
```

---

## Troubleshooting

### Cannot Connect to Server

**Problem:** SSH connection fails

**Solutions:**
1. Check server is powered on
2. Verify you're on the same network:
   ```cmd
   ping 192.168.0.236
   ```
3. Check SSH is running:
   ```cmd
   telnet 192.168.0.236 22
   ```
4. Verify credentials are correct

### Application Not Loading

**Problem:** Browser shows "Cannot connect" or times out

**Solutions:**

1. **Check service is running:**
   ```bash
   ssh giritharan@192.168.0.236
   sudo systemctl status mattersim
   ```

2. **Check logs for errors:**
   ```bash
   sudo journalctl -u mattersim -n 50 --no-pager
   ```

3. **Verify port is listening:**
   ```bash
   sudo netstat -tlnp | grep 8501
   ```

4. **Check firewall:**
   ```bash
   sudo ufw status
   sudo ufw allow 8501/tcp
   ```

5. **Try restarting:**
   ```bash
   sudo systemctl restart mattersim
   ```

### Service Fails to Start

**Problem:** `systemctl status mattersim` shows failed state

**Solutions:**

1. **Check detailed logs:**
   ```bash
   sudo journalctl -u mattersim -n 100 --no-pager
   ```

2. **Run manually to see errors:**
   ```bash
   source ~/mattersim-deployment/venv/bin/activate
   cd ~/mattersim-deployment/mattersim-app
   streamlit run app.py
   ```
   Press `Ctrl+C` to stop when done debugging

3. **Check Python dependencies:**
   ```bash
   source ~/mattersim-deployment/venv/bin/activate
   pip install -r ~/mattersim-deployment/mattersim-app/requirements.txt
   ```

4. **Verify MatterSim is installed:**
   ```bash
   source ~/mattersim-deployment/venv/bin/activate
   python -c "import mattersim; print(mattersim.__version__)"
   ```

### File Transfer Issues

**Problem:** SCP/transfer fails from Windows

**Solutions:**

1. **Use WinSCP (GUI):**
   - Download: https://winscp.net/
   - Connect using credentials above
   - Drag and drop files

2. **Use FileZilla:**
   - Download: https://filezilla-project.org/
   - Protocol: SFTP
   - Transfer files via GUI

3. **Check network connectivity:**
   ```cmd
   ping 192.168.0.236
   ```

### Python Dependency Errors

**Problem:** Import errors or missing packages

**Solutions:**

```bash
# SSH to server
ssh giritharan@192.168.0.236

# Reinstall dependencies
cd ~/mattersim-deployment
source venv/bin/activate

# Reinstall MatterSim
cd mattersim
pip install -e .

# Reinstall web app dependencies
cd ../mattersim-app
pip install -r requirements.txt --force-reinstall

# Restart service
sudo systemctl restart mattersim
```

---

## File Structure

After deployment, the server will have:

```
/home/giritharan/mattersim-deployment/
├── mattersim/                  # Core MatterSim library
│   ├── src/
│   ├── setup.py
│   └── ...
├── mattersim-app/              # Web application
│   ├── app.py                  # Main Streamlit app
│   ├── requirements.txt
│   ├── utils/
│   ├── examples/
│   └── outputs/
├── deployment/                 # Deployment scripts
│   ├── server-setup.sh
│   ├── mattersim.service
│   ├── streamlit-config.toml
│   └── nginx-config.conf
└── venv/                       # Python virtual environment
```

**Configuration files:**
- Service: `/etc/systemd/system/mattersim.service`
- Streamlit config: `/home/giritharan/.streamlit/config.toml`
- Logs: `journalctl -u mattersim`

---

## Security Recommendations

After deployment, consider:

1. **Change default password:**
   ```bash
   ssh giritharan@192.168.0.236
   passwd
   ```

2. **Set up SSH keys** (disable password auth):
   ```bash
   # From Windows
   ssh-keygen -t ed25519
   ssh-copy-id giritharan@192.168.0.236
   ```

3. **Configure firewall properly:**
   ```bash
   sudo ufw enable
   sudo ufw allow 22/tcp    # SSH
   sudo ufw allow 8501/tcp  # MatterSim
   sudo ufw status
   ```

4. **Keep system updated:**
   ```bash
   sudo apt-get update
   sudo apt-get upgrade
   ```

5. **Consider HTTPS** (see nginx-config.conf for SSL setup)

6. **Add authentication** to Streamlit (requires code modification)

---

## Advanced Configuration

### Using NGINX Reverse Proxy

To serve on port 80 with SSL:

1. **Install NGINX:**
   ```bash
   sudo apt-get install nginx
   ```

2. **Configure:**
   ```bash
   sudo cp ~/mattersim-deployment/deployment/nginx-config.conf /etc/nginx/sites-available/mattersim
   sudo ln -s /etc/nginx/sites-available/mattersim /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

3. **Access at:** http://192.168.0.236

### GPU Support

If server has NVIDIA GPU:

1. **Install CUDA:**
   Follow NVIDIA documentation for Ubuntu 22.04

2. **Install PyTorch with CUDA:**
   ```bash
   source ~/mattersim-deployment/venv/bin/activate
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   sudo systemctl restart mattersim
   ```

### Changing Port

1. **Edit service file:**
   ```bash
   sudo nano /etc/systemd/system/mattersim.service
   ```
   Change `8501` to desired port

2. **Update firewall:**
   ```bash
   sudo ufw allow NEWPORT/tcp
   ```

3. **Restart:**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl restart mattersim
   ```

---

## Monitoring

### Resource Usage

```bash
# CPU and memory usage
htop

# Specific to MatterSim process
ps aux | grep streamlit

# Disk usage
df -h
du -sh ~/mattersim-deployment/*
```

### Application Logs

```bash
# Real-time logs
sudo journalctl -u mattersim -f

# Last 100 lines
sudo journalctl -u mattersim -n 100 --no-pager

# Logs from today
sudo journalctl -u mattersim --since today

# Logs with specific priority (error and above)
sudo journalctl -u mattersim -p err
```

---

## Backup & Recovery

### Backup

```bash
# Backup outputs and configurations
tar -czf mattersim-backup-$(date +%Y%m%d).tar.gz \
    ~/mattersim-deployment/mattersim-app/outputs/ \
    ~/.streamlit/config.toml

# Transfer to Windows
scp giritharan@192.168.0.236:~/mattersim-backup-*.tar.gz .
```

### Restore

```bash
# Upload backup
scp mattersim-backup-YYYYMMDD.tar.gz giritharan@192.168.0.236:~/

# Extract
ssh giritharan@192.168.0.236
tar -xzf mattersim-backup-YYYYMMDD.tar.gz -C ~/mattersim-deployment/
sudo systemctl restart mattersim
```

---

## Performance Optimization

### For Large Structures (>500 atoms)

1. **Disable bond visualization** in the UI
2. **Use GPU** if available
3. **Increase memory limit** in service file:
   ```bash
   sudo nano /etc/systemd/system/mattersim.service
   # Change: MemoryLimit=8G
   sudo systemctl daemon-reload
   sudo systemctl restart mattersim
   ```

### For Multiple Users

Consider:
- Increase CPU quota in service file
- Add load balancer (NGINX)
- Deploy multiple instances

---

## Uninstalling

To completely remove:

```bash
# SSH to server
ssh giritharan@192.168.0.236

# Stop and disable service
sudo systemctl stop mattersim
sudo systemctl disable mattersim

# Remove service file
sudo rm /etc/systemd/system/mattersim.service
sudo systemctl daemon-reload

# Remove application
rm -rf ~/mattersim-deployment

# Remove configuration
rm -rf ~/.streamlit

# Close firewall port
sudo ufw delete allow 8501/tcp
```

---

## Support & Documentation

- **Deployment Issues:** See [deployment/WINDOWS-DEPLOYMENT.md](deployment/WINDOWS-DEPLOYMENT.md)
- **Server Setup:** See [deployment/README.md](deployment/README.md)
- **Application Help:** See [mattersim-app/README.md](mattersim-app/README.md)
- **MatterSim Docs:** https://github.com/microsoft/mattersim

---

## Quick Reference

### Essential Commands

```bash
# SSH to server
ssh giritharan@192.168.0.236

# Service management
sudo systemctl status mattersim      # Check status
sudo systemctl restart mattersim     # Restart
sudo systemctl stop mattersim        # Stop
sudo systemctl start mattersim       # Start

# Logs
sudo journalctl -u mattersim -f      # Real-time
sudo journalctl -u mattersim -n 50   # Last 50 lines

# Access application
http://192.168.0.236:8501
```

### Deployment Scripts

| Script | Purpose | Platform |
|--------|---------|----------|
| `deploy.ps1` | Automated deployment | Windows PowerShell |
| `deploy-simple.bat` | Simple guided deployment | Windows |
| `deploy.sh` | Unix-style deployment | Git Bash / WSL / Linux |
| `deployment/server-setup.sh` | Server-side setup | Ubuntu (runs on server) |

---

## Success Checklist

- [ ] Deployment script completed without errors
- [ ] Service status shows "active (running)"
- [ ] Application accessible at http://192.168.0.236:8501
- [ ] Can load example structures
- [ ] Can run calculations
- [ ] Logs show no errors

**If all checked, deployment is successful!** 🎉

---

*Last updated: 2024*
*For MatterSim v1.2.0+*
