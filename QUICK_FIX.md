# Quick Fix Guide - Getting Your Application Working

## Problem Summary
Your documents are failing because **Qdrant vector database is not running**. Qdrant is required to store document embeddings for semantic search.

## Solution Steps

### Step 1: Start Docker Desktop
1. Open Docker Desktop application
2. Wait for it to fully start (whale icon in system tray should be steady)

### Step 2: Start Qdrant
Run this command in PowerShell:
```powershell
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

Or use the provided script:
```powershell
.\start_qdrant.ps1
```

### Step 3: Verify Qdrant is Running
Check: http://localhost:6333/health
Should return: `{"status":"ok"}`

### Step 4: Restart Backend API
Stop your current backend (Ctrl+C) and restart:
```powershell
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 5: Reprocess Documents
1. Refresh your browser
2. Go to Documents section
3. Click "Reprocess All Pending" button
4. Documents should now process successfully!

## Alternative: Use Qdrant Cloud (No Docker Required)

If you don't want to use Docker, you can use Qdrant Cloud:
1. Sign up at https://cloud.qdrant.io
2. Create a cluster
3. Get your API key and URL
4. Update `.env` file:
   ```
   QDRANT_HOST=your-cluster-url.qdrant.io
   QDRANT_PORT=443
   ```

## Troubleshooting

### If documents still fail:
1. Check backend logs for specific errors
2. Verify OPENAI_API_KEY is set in `.env` (needed for embeddings)
3. Check Qdrant connection: http://localhost:6333/health
4. Verify Docker is running: `docker ps`

### Common Issues:
- **"Connection refused"**: Qdrant not running - start Docker and Qdrant
- **"Embedding generation failed"**: Check OPENAI_API_KEY in `.env`
- **"Failed to process document"**: Check backend logs for specific error

## Current Status
- ✅ Backend API: Working
- ✅ Frontend UI: Working  
- ❌ Qdrant: **NOT RUNNING** (needs Docker)
- ✅ Embedding Service: Configured (needs OPENAI_API_KEY)
- ✅ Document Storage: Working

Once Qdrant is running, everything should work!

