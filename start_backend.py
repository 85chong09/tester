import sys
import os
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

import uvicorn

if __name__ == "__main__":
    print("Starting Bug Tracker Backend Server...")
    print("=" * 50)
    print(f"Backend URL: http://127.0.0.1:8000")
    print(f"API Docs: http://127.0.0.1:8000/docs")
    print("=" * 50)
    
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
