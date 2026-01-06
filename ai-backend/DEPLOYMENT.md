# Deployment Guide for Hostinger VPS (Ubuntu/Debian)

This guide details how to deploy the **Central AI Backend** on a Hostinger VPS.

## Prerequisites

- A VPS running **Ubuntu 22.04** or **Debian 11/12**.
- SSH access to your VPS (`ssh root@your_vps_ip`).
- Basic knowledge of terminal commands.

---

## Step 1: System Update & Dependencies

Login to your VPS and update the system packages:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv git curl ufw
```

---

## Step 2: Install Ollama

Ollama is required to run the local LLMs.

1. **Install Ollama**:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ```

2. **Verify Installation**:
   ```bash
   systemctl status ollama
   ```
   (It should be `active (running)`).

3. **Pull Required Models**:
   This step might take some time depending on your internet speed.
   ```bash
   ollama pull llama3
   ollama pull codellama
   ollama pull phi3
   ```

---

## Step 3: Deploy Application Code

You can either `git clone` your repository or upload the files using SFTP/SCP. We will assume you are deploying to `/opt/ai-backend`.

1. **Create Directory**:
   ```bash
   mkdir -p /opt/ai-backend
   cd /opt/ai-backend
   ```

2. **Upload Files**:
   Upload the `app/` folder, `requirements.txt`, `config.py` (if separate), etc., so the structure looks like:
   ```
   /opt/ai-backend/
   ├── app/
   │   ├── main.py
   │   └── ...
   ├── requirements.txt
   └── ...
   ```

3. **Set Permissions**:
   ```bash
   # Create a user for the app (optional but recommended for security)
   useradd -m -s /bin/bash aiuser
   chown -R aiuser:aiuser /opt/ai-backend
   ```

---

## Step 4: Python Environment Setup

Switch to the app user (or stay as root if testing) and set up the environment.

```bash
# If using the 'aiuser' created above:
su - aiuser
cd /opt/ai-backend

# Create Virtual Environment
python3 -m venv venv

# Activate and Install Dependencies
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Step 5: Create Systemd Service

To keep the application running in the background and restart on failure, create a systemd service.

**Run this as root (exit `su` if needed):**

1. **Create Service File**:
   `nano /etc/systemd/system/ai-backend.service`

2. **Paste the following content**:
   (Replace `User=root` with `User=aiuser` if you created the user)

   ```ini
   [Unit]
   Description=Central AI Backend (FastAPI)
   After=network.target ollama.service

   [Service]
   User=root
   WorkingDirectory=/opt/ai-backend
   ExecStart=/opt/ai-backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
   Restart=always
   Environment="API_KEY=your-secure-production-key-here"
   Environment="OLLAMA_BASE_URL=http://localhost:11434"

   [Install]
   WantedBy=multi-user.target
   ```

3. **Start and Enable Service**:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl start ai-backend
   sudo systemctl enable ai-backend
   ```

4. **Check Status**:
   ```bash
   sudo systemctl status ai-backend
   ```

---

## Step 6: Configure Firewall (Security)

Hostinger VPS usually comes with a firewall, but you should configure `ufw` inside Ubuntu as well.

1. **Allow SSH (Important!)**:
   ```bash
   sudo ufw allow ssh
   ```

2. **Allow API Port (8000)**:
   ```bash
   sudo ufw allow 8000
   ```

3. **Enable Firewall**:
   ```bash
   sudo ufw enable
   ```

Now you can access your API at: `http://<YOUR_VPS_IP>:8000/ai/execute`

---

## Step 7: (Optional) Nginx Reverse Proxy

For a production URL (e.g., `http://api.yourdomain.com`) and standard port 80/443:

1. **Install Nginx**:
   ```bash
   sudo apt install -y nginx
   ```

2. **Configure Site**:
   `nano /etc/nginx/sites-available/ai-backend`

   ```nginx
   server {
       listen 80;
       server_name YOUR_VPS_IP_OR_DOMAIN;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       }
   }
   ```

3. **Enable Site**:
   ```bash
   sudo ln -s /etc/nginx/sites-available/ai-backend /etc/nginx/sites-enabled/
   sudo rm /etc/nginx/sites-enabled/default  # Remove default site if not needed
   sudo nginx -t
   sudo systemctl restart nginx
   ```

4. **Update Firewall**:
   ```bash
   sudo ufw allow 'Nginx Full'
   sudo ufw delete allow 8000  # Close direct access to 8000
   ```
