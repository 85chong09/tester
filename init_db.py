import sys
import os
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

import asyncio
from app.init_data import init_all

if __name__ == "__main__":
    print("Initializing Bug Tracker Database...")
    print("=" * 50)
    
    asyncio.run(init_all())
    
    print("\n" + "=" * 50)
    print("Database initialization completed!")
    print("=" * 50)
