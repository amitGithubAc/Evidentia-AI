# Qdrant Setup Options

## Option 1: Use Qdrant Cloud (Recommended - No Docker Required)

### Steps:
1. Go to https://cloud.qdrant.io
2. Sign up for a free account
3. Create a new cluster (free tier available)
4. Get your cluster URL and API key
5. Update your `.env` file:

```env
# Qdrant Cloud Configuration
QDRANT_HOST=your-cluster-url.qdrant.io
QDRANT_PORT=443
# Optional: Add API key if required
# QDRANT_API_KEY=your-api-key-here
```

6. Restart your backend API

## Option 2: Start Docker Desktop

### Steps:
1. **Install Docker Desktop** (if not installed):
   - Download from: https://www.docker.com/products/docker-desktop/
   - Install and restart your computer

2. **Start Docker Desktop**:
   - Open Docker Desktop application
   - Wait for it to fully start (whale icon in system tray)
   - You'll see "Docker Desktop is running" when ready

3. **Start Qdrant**:
   ```powershell
   docker run -d --name qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant
   ```

4. **Verify**:
   - Check: http://localhost:6333/health
   - Should return: `{"status":"ok"}`

5. **Restart backend API**

## Option 3: Use Local Qdrant Binary (Advanced)

If you don't want Docker, you can download Qdrant binary:
1. Download from: https://github.com/qdrant/qdrant/releases
2. Extract and run: `qdrant.exe`
3. It will start on port 6333

## Quick Test

After setting up Qdrant (any option), test with:
```powershell
curl http://localhost:6333/health
```

Or visit in browser: http://localhost:6333/dashboard

