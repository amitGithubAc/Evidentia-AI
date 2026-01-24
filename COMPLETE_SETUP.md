# Complete Setup Guide - Get Your Application Working

## Current Status
- ✅ Backend API: Running
- ✅ Frontend UI: Running  
- ❌ Qdrant: **NOT CONNECTED** (Docker not running)
- ✅ Embedding Service: Ready (needs OPENAI_API_KEY)
- ✅ Document Storage: Working

## Quick Fix: Use Qdrant Cloud (No Docker!)

Since Docker Desktop is not running, use **Qdrant Cloud** instead:

### Steps:

1. **Sign up for Qdrant Cloud** (FREE):
   - Visit: https://cloud.qdrant.io
   - Sign up with email
   - Create a new cluster (free tier available)

2. **Get your cluster URL**:
   - After creating cluster, you'll get a URL like:
   - `xxxxx-xxxxx.us-east-1-0.aws.cloud.qdrant.io`

3. **Update your `.env` file**:
   ```env
   # Replace localhost with your Qdrant Cloud URL
   QDRANT_HOST=xxxxx-xxxxx.us-east-1-0.aws.cloud.qdrant.io
   QDRANT_PORT=443
   ```

4. **Restart Backend API**:
   - Stop current backend (Ctrl+C)
   - Restart: `python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000`

5. **Reprocess Documents**:
   - Refresh browser
   - Go to Documents section
   - Click "Reprocess All Pending"
   - Documents should now process successfully!

---

## Alternative: Start Docker Desktop

If you prefer local Qdrant:

1. **Install Docker Desktop**:
   - Download: https://www.docker.com/products/docker-desktop/
   - Install and restart computer

2. **Start Docker Desktop**:
   - Open Docker Desktop application
   - Wait until it shows "Docker Desktop is running"

3. **Start Qdrant**:
   ```powershell
   docker run -d --name qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant
   ```

4. **Verify**:
   - Visit: http://localhost:6333/health
   - Should return: `{"status":"ok"}`

5. **Restart backend and reprocess documents**

---

## Verify Setup

After configuring Qdrant (Cloud or Local), test:

```powershell
# For Qdrant Cloud:
curl https://your-cluster-url.qdrant.io/health

# For Local Qdrant:
curl http://localhost:6333/health
```

Both should return: `{"status":"ok"}`

---

## Troubleshooting

### Documents still failing?
1. Check backend logs for specific errors
2. Verify OPENAI_API_KEY is set in `.env` (needed for embeddings)
3. Verify QDRANT_HOST and QDRANT_PORT in `.env`
4. Check Qdrant connection: Visit health endpoint
5. Restart backend after changing `.env`

### Common Errors:
- **"Connection refused"**: Qdrant not running/configured
- **"Embedding generation failed"**: Check OPENAI_API_KEY
- **"Failed to process document"**: Check backend logs

---

## Next Steps After Setup

1. ✅ Qdrant connected
2. ✅ Backend restarted
3. ✅ Click "Reprocess All Pending" in UI
4. ✅ Documents should process successfully
5. ✅ Query your documents!

Your application will be fully working once Qdrant is connected!

