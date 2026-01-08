# ✅ Backend Connection Issue - RESOLVED

## Problem
The Streamlit frontend was showing: "Cannot connect to backend API at http://localhost:8000"

## Solution

### Step 1: Fixed Import Error
- Fixed missing import: `handle_evidentia_exception` is now imported from `src.api.dependencies`

### Step 2: Start the Backend

**Option 1: Using Python (Recommended)**
```powershell
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

**Option 2: Using Batch Script**
```powershell
.\start_backend.bat
```

**Option 3: Using PowerShell Script**
```powershell
.\run_backend.ps1
```

## Verification

### Check if Backend is Running

1. **Open browser**: http://localhost:8000/health
   - Should return: `{"status": "healthy", ...}`

2. **API Docs**: http://localhost:8000/docs
   - Should show Swagger UI

3. **Check Streamlit Sidebar**
   - Should show: "✅ API Connected" (green)

## Quick Start Commands

### Terminal 1 - Backend:
```powershell
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2 - Frontend:
```powershell
python -m streamlit run src/ui/app.py
```

## Troubleshooting

### If Backend Won't Start

1. **Check if port 8000 is in use:**
```powershell
netstat -ano | findstr :8000
```

2. **Kill process if needed:**
```powershell
taskkill /PID <PID> /F
```

3. **Check dependencies:**
```powershell
pip install uvicorn fastapi
```

### If Still Can't Connect

1. **Verify backend is running:**
   - Open: http://localhost:8000/health
   - Should see JSON response

2. **Check API URL in Streamlit:**
   - Sidebar → Settings → API URL
   - Should be: `http://localhost:8000`

3. **Check firewall:**
   - Ensure Windows Firewall isn't blocking port 8000

## Status

✅ Import error fixed
✅ Backend server starting
✅ Frontend should now connect automatically

## Next Steps

1. Wait for backend to fully start (3-5 seconds)
2. Refresh Streamlit page (F5)
3. Check sidebar - should show "✅ API Connected"
4. Start using the application!

