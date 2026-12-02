# Deploying MatterSim from Windows to Linux Server

This guide explains how to deploy the MatterSim web application from your Windows machine to the Ubuntu server.

## Quick Start (Recommended)

### Option 1: Using PowerShell Script (Recommended)

1. Open **PowerShell** (not PowerShell ISE)
2. Navigate to the project directory:
   ```powershell
   cd D:\Mattersim
   ```
3. Run the deployment script:
   ```powershell
   .\deploy.ps1
   ```

The script will:
- Test connectivity
- Transfer files
- Install dependencies
- Configure the service
- Start the application

### Option 2: Using Batch Script (Simpler)

1. Open **Command Prompt** or double-click the file
2. Navigate to the project directory:
   ```cmd
   cd /d D:\Mattersim
   ```
3. Run the batch script:
   ```cmd
   deploy-simple.bat
   ```

Follow the on-screen instructions.

### Option 3: Using Git Bash (Unix-like)

If you have Git for Windows installed:

1. Open **Git Bash**
2. Navigate to the project directory:
   ```bash
   cd /d/Mattersim
   ```
3. Make the script executable and run it:
   ```bash
   chmod +x deploy.sh
   ./deploy.sh
   ```

## Manual Deployment (If Scripts Fail)

### Step 1: Install Required Tools

#### Install OpenSSH Client (Windows 10/11)

1. Open **Settings** > **Apps** > **Optional Features**
2. Click **Add a feature**
3. Search for **OpenSSH Client**
4. Click **Install**

#### Install a File Transfer Tool

Choose one:

**WinSCP** (Recommended for beginners):
- Download: https://winscp.net/
- Free, user-friendly GUI
- Supports drag-and-drop

**FileZilla**:
- Download: https://filezilla-project.org/
- Free, cross-platform
- Good for large transfers

**PuTTY** (includes PSCP):
- Download: https://www.putty.org/
- Free, lightweight
- Command-line tool

### Step 2: Transfer Files to Server

#### Using WinSCP (GUI Method)

1. **Open WinSCP**

2. **Create a new connection:**
   - File protocol: `SFTP` or `SCP`
   - Host name: `192.168.0.236`
   - Port number: `22`
   - User name: `giritharan`
   - Password: `<YOUR_SERVER_PASSWORD>`

3. **Click Login** (ignore any warnings about host key)

4. **Create deployment directory:**
   - Right-click in the right pane (server side)
   - Select "New" > "Directory"
   - Name it: `mattersim-deployment`
   - Navigate into it

5. **Transfer files:**
   - In the left pane (your PC), navigate to `D:\Mattersim`
   - Select these folders:
     - `mattersim`
     - `mattersim-app`
     - `deployment`
   - Drag them to the right pane (server)
   - Wait for transfer to complete

#### Using Command Line (PSCP/SCP)

Open **Command Prompt** or **PowerShell** and run:

```cmd
cd /d D:\Mattersim

REM Create directory on server
echo <YOUR_SERVER_PASSWORD> | ssh giritharan@192.168.0.236 "mkdir -p ~/mattersim-deployment"

REM Transfer files
scp -r mattersim giritharan@192.168.0.236:~/mattersim-deployment/
scp -r mattersim-app giritharan@192.168.0.236:~/mattersim-deployment/
scp -r deployment giritharan@192.168.0.236:~/mattersim-deployment/
```

When prompted, enter the password: `<YOUR_SERVER_PASSWORD>`

### Step 3: SSH into the Server

#### Using Windows Terminal / PowerShell / Command Prompt

```cmd
ssh giritharan@192.168.0.236
```

Enter password when prompted: `<YOUR_SERVER_PASSWORD>`

#### Using PuTTY

1. **Open PuTTY**
2. **Enter settings:**
   - Host Name: `192.168.0.236`
   - Port: `22`
   - Connection type: `SSH`
3. **Click Open**
4. **Login:**
   - Username: `giritharan`
   - Password: `<YOUR_SERVER_PASSWORD>`

### Step 4: Run Setup Script on Server

Once connected via SSH, run:

```bash
cd ~/mattersim-deployment
chmod +x deployment/server-setup.sh
bash deployment/server-setup.sh
```

This will:
- Update system packages
- Install Python 3.10 and dependencies
- Create virtual environment
- Install MatterSim
- Install web app dependencies
- Configure systemd service
- Start the application

**Note:** This process takes 5-10 minutes depending on server speed.

### Step 5: Verify Deployment

1. **Check service status:**
   ```bash
   sudo systemctl status mattersim
   ```

   Should show: `Active: active (running)`

2. **View logs:**
   ```bash
   sudo journalctl -u mattersim -f
   ```

   Press `Ctrl+C` to exit

3. **Access the application:**
   - Open a web browser on your Windows machine
   - Navigate to: `http://192.168.0.236:8501`

## Troubleshooting

### Connection Issues

#### Cannot connect to server

**Check network connectivity:**
```cmd
ping 192.168.0.236
```

If ping fails:
- Verify server IP address
- Check if server is powered on
- Ensure you're on the same network
- Check firewall settings

**Check SSH is available:**
```cmd
telnet 192.168.0.236 22
```

If connection refused:
- SSH service may not be running on server
- Firewall may be blocking port 22

#### Authentication failed

- Double-check username: `giritharan`
- Verify password: `<YOUR_SERVER_PASSWORD>`
- Ensure caps lock is off

### Transfer Issues

#### SCP/PSCP fails

Try using a GUI tool like WinSCP instead.

#### Transfer is very slow

- Check network speed
- Ensure you're on local network, not VPN
- Try compressing files first:
  ```cmd
  tar -czf mattersim.tar.gz mattersim mattersim-app deployment
  ```

### Installation Issues

#### Python dependencies fail to install

On the server, manually install problem packages:
```bash
source ~/mattersim-deployment/venv/bin/activate
pip install --upgrade pip
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r ~/mattersim-deployment/mattersim-app/requirements.txt
```

#### Service won't start

Check detailed logs:
```bash
sudo journalctl -u mattersim -n 100 --no-pager
```

Common issues:
- Port 8501 already in use
- Permission issues
- Missing dependencies

Try running manually to see errors:
```bash
source ~/mattersim-deployment/venv/bin/activate
cd ~/mattersim-deployment/mattersim-app
streamlit run app.py
```

### Application Issues

#### Cannot access application in browser

**Check if service is running:**
```bash
sudo systemctl status mattersim
```

**Check if port is listening:**
```bash
sudo netstat -tlnp | grep 8501
```

**Check firewall:**
```bash
sudo ufw status
```

If port 8501 is blocked:
```bash
sudo ufw allow 8501/tcp
```

**Try accessing from server itself:**
```bash
curl http://localhost:8501
```

#### Application loads but doesn't work

Check browser console for errors (F12 in most browsers).

Check application logs:
```bash
sudo journalctl -u mattersim -f
```

## Windows-Specific Path Considerations

### Paths in Scripts

When running commands from Windows:

**Windows paths:**
```
D:\Mattersim\mattersim-app
```

**WSL/Git Bash paths:**
```
/d/Mattersim/mattersim-app
```

**Server (Linux) paths:**
```
/home/giritharan/mattersim-deployment/mattersim-app
```

### Line Endings

If you edit deployment scripts on Windows:

**Convert line endings to Unix format:**
```bash
dos2unix deployment/server-setup.sh
```

Or use an editor that supports Unix line endings (VS Code, Notepad++).

## Updating the Deployment

### To update the application code:

1. **Transfer updated files:**
   ```cmd
   scp -r mattersim-app\app.py giritharan@192.168.0.236:~/mattersim-deployment/mattersim-app/
   ```

2. **Restart the service:**
   ```cmd
   ssh giritharan@192.168.0.236 "sudo systemctl restart mattersim"
   ```

### To update Python dependencies:

1. **SSH to server:**
   ```cmd
   ssh giritharan@192.168.0.236
   ```

2. **Update dependencies:**
   ```bash
   source ~/mattersim-deployment/venv/bin/activate
   cd ~/mattersim-deployment/mattersim-app
   pip install -r requirements.txt --upgrade
   sudo systemctl restart mattersim
   ```

## Alternative: Using WSL (Windows Subsystem for Linux)

If you have WSL installed, you can use the Linux deployment script:

1. **Open WSL terminal:**
   ```cmd
   wsl
   ```

2. **Navigate to project:**
   ```bash
   cd /mnt/d/Mattersim
   ```

3. **Run deployment:**
   ```bash
   chmod +x deploy.sh
   ./deploy.sh
   ```

This provides a more Unix-like experience on Windows.

## Quick Reference Commands

### From Windows (PowerShell/CMD):

```cmd
# SSH to server
ssh giritharan@192.168.0.236

# Copy single file
scp file.txt giritharan@192.168.0.236:~/destination/

# Copy directory
scp -r folder giritharan@192.168.0.236:~/destination/

# Run remote command
ssh giritharan@192.168.0.236 "command"
```

### On Server (via SSH):

```bash
# Check service
sudo systemctl status mattersim
sudo systemctl restart mattersim
sudo systemctl stop mattersim

# View logs
sudo journalctl -u mattersim -f

# Activate Python environment
source ~/mattersim-deployment/venv/bin/activate

# Check running processes
ps aux | grep streamlit

# Check port usage
sudo netstat -tlnp | grep 8501
```

## Next Steps

After successful deployment:

1. **Bookmark the application URL:**
   `http://192.168.0.236:8501`

2. **Set up monitoring** (optional):
   - Install monitoring tools
   - Set up email alerts for service failures

3. **Configure backups** (optional):
   - Back up calculation outputs
   - Back up configuration files

4. **Improve security:**
   - Change default password
   - Set up SSH key authentication
   - Configure SSL/HTTPS

5. **Consider adding:**
   - NGINX reverse proxy
   - Domain name
   - SSL certificate (Let's Encrypt)
   - User authentication

## Support

If you encounter issues not covered here:

1. Check the main deployment README: [deployment/README.md](deployment/README.md)
2. Review application documentation: [mattersim-app/README.md](mattersim-app/README.md)
3. Check MatterSim documentation: https://github.com/microsoft/mattersim

## Summary

**Simplest method:** Double-click `deploy-simple.bat`

**Most automated:** Run `.\deploy.ps1` in PowerShell

**Most control:** Manual deployment using WinSCP + PuTTY

Choose the method that best fits your comfort level with command-line tools!
