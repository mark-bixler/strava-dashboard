# 🐳 Docker Quick Start - 3 Commands

## Prerequisites
✅ Docker installed ([Get Docker](https://docs.docker.com/get-docker/))

## Run the App

### 1️⃣ Build
```bash
docker-compose build
```

### 2️⃣ Run
```bash
docker-compose up -d
```

### 3️⃣ Open
Visit http://localhost:5000 in your browser! 🎉

---

## Common Commands

### View Logs
```bash
docker-compose logs -f
```

### Stop
```bash
docker-compose down
```

### Restart
```bash
docker-compose restart
```

### Rebuild After Changes
```bash
docker-compose up -d --build
```

---

## Using the Makefile (Even Easier!)

If you have `make` installed:

```bash
make help          # See all commands
make build         # Build image
make run           # Start container
make logs          # View logs
make stop          # Stop container
make restart       # Restart
make rebuild       # Rebuild and restart
make test          # Check if app is running
```

---

## First Time Setup

1. **Make sure `keys.py` exists** with your Strava credentials
   ```python
   CLIENT_ID = "your_client_id"
   CLIENT_SECRET = "your_client_secret"
   ```

2. **Build and run:**
   ```bash
   docker-compose up -d
   ```

3. **Visit http://localhost:5000**
   - Click "Connect with Strava"
   - Authorize the app
   - Your tokens will be saved to `strava_tokens.json`

4. **Next time:**
   - Just run `docker-compose up -d`
   - Dashboard loads instantly (no authorization needed!)

---

## Troubleshooting

**Container won't start?**
```bash
docker-compose logs
```

**Port 5000 already in use?**

Edit `docker-compose.yml`:
```yaml
ports:
  - "8080:5000"  # Use port 8080 instead
```

**Want to start fresh?**
```bash
docker-compose down
rm strava_tokens.json
docker-compose up -d
```

---

## Production Deployment

**Deploy to any cloud platform:**

- Fly.io: `flyctl launch && flyctl deploy`
- Railway: `railway init && railway up`
- Render: Connect GitHub → Auto-deploy
- DigitalOcean: App Platform → Select repo

See `DOCKER.md` for detailed production instructions!

---

## That's It!

Your Strava analytics app is now containerized and ready to deploy anywhere! 🚀🏃‍♂️

