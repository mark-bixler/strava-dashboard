# Docker Deployment Guide

## 🐳 Quick Start

### Prerequisites
- Docker installed ([Get Docker](https://docs.docker.com/get-docker/))
- Docker Compose installed (included with Docker Desktop)
- Strava API credentials configured in `keys.py`

### Option 1: Docker Compose (Recommended)

**One command to run everything:**

```bash
docker-compose up -d
```

That's it! Visit http://localhost:5000

**To stop:**
```bash
docker-compose down
```

**To view logs:**
```bash
docker-compose logs -f
```

**To rebuild after changes:**
```bash
docker-compose up -d --build
```

---

### Option 2: Docker CLI

**Build the image:**
```bash
docker build -t strava-analytics .
```

**Run the container:**
```bash
docker run -d \
  --name strava-webapp \
  -p 5000:5000 \
  -v $(pwd)/strava_tokens.json:/app/strava_tokens.json \
  strava-analytics
```

**View logs:**
```bash
docker logs -f strava-webapp
```

**Stop and remove:**
```bash
docker stop strava-webapp
docker rm strava-webapp
```

---

## 📋 What's Included

### Dockerfile Features
- ✅ Python 3.11 slim base (smaller image)
- ✅ Optimized layer caching
- ✅ Non-root user for security
- ✅ Health checks
- ✅ Production-ready configuration

### docker-compose.yml Features
- ✅ Automatic restart on failure
- ✅ Volume mounting for persistent tokens
- ✅ Port mapping (5000:5000)
- ✅ Environment variables
- ✅ Health monitoring

---

## 🔧 Configuration

### Environment Variables

You can customize the deployment with environment variables:

```yaml
# docker-compose.yml
environment:
  - FLASK_ENV=production
  - FLASK_DEBUG=0
  - SECRET_KEY=your-secret-key  # Optional: for session security
```

### Volumes

The `strava_tokens.json` file is mounted as a volume so your authentication persists between container restarts:

```yaml
volumes:
  - ./strava_tokens.json:/app/strava_tokens.json
```

**Important:** The first time you run the container, `strava_tokens.json` won't exist yet. After you authorize once, it will be created and persist.

---

## 🌐 Production Deployment

### Update Strava API Settings

For production (not localhost), update your Strava API settings:

1. Go to https://www.strava.com/settings/api
2. Set "Authorization Callback Domain" to your domain (e.g., `myapp.com`)
3. Update `REDIRECT_URI` in `webapp.py`:

```python
# For production
REDIRECT_URI = "https://myapp.com/callback"
```

### Using a Reverse Proxy (Nginx/Traefik)

**Example with Nginx:**

```nginx
server {
    listen 80;
    server_name myapp.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**docker-compose.yml with Traefik:**

```yaml
version: '3.8'

services:
  strava-webapp:
    build: .
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.strava.rule=Host(`myapp.com`)"
      - "traefik.http.services.strava.loadbalancer.server.port=5000"
    networks:
      - traefik
    volumes:
      - ./strava_tokens.json:/app/strava_tokens.json

networks:
  traefik:
    external: true
```

---

## 🔒 Security Best Practices

### 1. Use Secrets for Production

Don't include `keys.py` in the image. Use environment variables or Docker secrets:

```yaml
# docker-compose.yml
services:
  strava-webapp:
    environment:
      - STRAVA_CLIENT_ID=${STRAVA_CLIENT_ID}
      - STRAVA_CLIENT_SECRET=${STRAVA_CLIENT_SECRET}
    secrets:
      - strava_client_id
      - strava_client_secret

secrets:
  strava_client_id:
    file: ./secrets/client_id.txt
  strava_client_secret:
    file: ./secrets/client_secret.txt
```

Then update `webapp.py` to read from environment:

```python
import os
CLIENT_ID = os.getenv('STRAVA_CLIENT_ID')
CLIENT_SECRET = os.getenv('STRAVA_CLIENT_SECRET')
```

### 2. Use HTTPS in Production

Always use SSL/TLS certificates for production:
- Let's Encrypt (free)
- Cloudflare
- AWS Certificate Manager

### 3. Set a Strong Secret Key

```python
import os
app.secret_key = os.getenv('SECRET_KEY', secrets.token_hex(32))
```

---

## 📊 Monitoring & Maintenance

### Check Container Health

```bash
docker ps
```

Look for "healthy" status.

### View Resource Usage

```bash
docker stats strava-webapp
```

### Update the Application

```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose up -d --build
```

### Backup Tokens

```bash
# Backup your tokens
cp strava_tokens.json strava_tokens.backup.json

# Restore if needed
cp strava_tokens.backup.json strava_tokens.json
docker-compose restart
```

---

## 🚀 Cloud Deployment

### Deploy to Fly.io

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Login
flyctl auth login

# Deploy
flyctl launch
flyctl deploy
```

### Deploy to Railway

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
railway init
railway up
```

### Deploy to Render

1. Connect your GitHub repo
2. Select "Docker" as environment
3. Render automatically detects `Dockerfile`
4. Set environment variables
5. Deploy!

### Deploy to DigitalOcean App Platform

1. Connect GitHub repo
2. Select repository
3. Choose "Docker" build
4. Configure environment variables
5. Deploy

---

## 🐛 Troubleshooting

### Container won't start

```bash
# Check logs
docker-compose logs

# Check if port 5000 is already in use
lsof -i :5000

# Use a different port
docker-compose up -d
# Edit docker-compose.yml: "8080:5000"
```

### "Permission denied" errors

```bash
# Fix token file permissions
chmod 644 strava_tokens.json

# Rebuild with proper permissions
docker-compose up -d --build
```

### Can't access from browser

```bash
# Check container is running
docker ps

# Check if port is mapped correctly
docker port strava-webapp

# Test from within container
docker exec strava-webapp curl http://localhost:5000
```

### Tokens not persisting

```bash
# Make sure volume is mounted
docker inspect strava-webapp | grep Mounts -A 10

# Check if token file exists in container
docker exec strava-webapp ls -la /app/strava_tokens.json
```

---

## 📦 Image Size Optimization

Current image is ~150-200MB with optimizations:

- ✅ Using `python:3.11-slim` (not full python image)
- ✅ Multi-stage builds (if needed)
- ✅ `.dockerignore` to exclude unnecessary files
- ✅ Combining RUN commands to reduce layers

**Further optimization:**

Use Alpine Linux for even smaller image (~50MB):

```dockerfile
FROM python:3.11-alpine
RUN apk add --no-cache gcc musl-dev
# ... rest of Dockerfile
```

---

## 🎯 Summary

**Local Development:**
```bash
docker-compose up -d
```

**Production:**
1. Set environment variables
2. Configure HTTPS
3. Update Strava callback URL
4. Deploy to cloud platform

**Maintenance:**
```bash
# Logs
docker-compose logs -f

# Restart
docker-compose restart

# Update
docker-compose up -d --build
```

Enjoy your containerized Strava analytics! 🏃‍♂️🐳

