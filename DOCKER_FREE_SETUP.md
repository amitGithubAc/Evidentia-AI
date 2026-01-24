# Docker-Free Qdrant Setup Guide

## Problem
Docker Desktop is not running, so we can't use local Qdrant. 

## Solution: Use Qdrant Cloud (FREE - No Docker Required!)

### Step 1: Sign up for Qdrant Cloud
1. Go to: https://cloud.qdrant.io
2. Sign up (free tier available)
3. Create a new cluster
4. Get your cluster URL (looks like: `xxxxx-xxxxx.us-east-1-0.aws.cloud.qdrant.io`)

### Step 2: Update .env file
Add these lines to your `.env` file:

```env
# Qdrant Cloud Configuration (No Docker needed!)
QDRANT_HOST=your-cluster-url.qdrant.io
QDRANT_PORT=443
```

Replace `your-cluster-url.qdrant.io` with your actual cluster URL from Qdrant Cloud.

### Step 3: Restart Backend
Restart your backend API to load the new configuration.

### Step 4: Reprocess Documents
Click "Reprocess All Pending" in the UI.

---

## Alternative: Start Docker Desktop

If you prefer to use local Qdrant:

1. **Install Docker Desktop** (if not installed):
   - Download: https://www.docker.com/products/docker-desktop/
   - Install and restart computer

2. **Start Docker Desktop**:
   - Open Docker Desktop app
   - Wait until it says "Docker Desktop is running"

3. **Start Qdrant**:
   ```powershell
   docker run -d --name qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant
   ```

4. **Verify**:
   - Visit: http://localhost:6333/health
   - Should show: `{"status":"ok"}`

5. **Restart backend and reprocess documents**

---

## Quick Test

After setup, test Qdrant connection:
```powershell
# For Qdrant Cloud:
curl https://your-cluster-url.qdrant.io/health

# For Local Qdrant:
curl http://localhost:6333/health
```

Both should return: `{"status":"ok"}`

