import sys
import os
import threading
import time
import webbrowser
from pathlib import Path

backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

import uvicorn
import webview
from app.main import app

BACKEND_HOST = "127.0.0.1"
BACKEND_PORT = 8000
FRONTEND_PORT = 3000

backend_server_running = False
frontend_server_running = False

def run_backend():
    global backend_server_running
    try:
        config = uvicorn.Config(
            "app.main:app",
            host=BACKEND_HOST,
            port=BACKEND_PORT,
            log_level="info",
            reload=False
        )
        server = uvicorn.Server(config)
        backend_server_running = True
        server.run()
    except Exception as e:
        print(f"Backend server error: {e}")
        backend_server_running = False

def run_frontend():
    global frontend_server_running
    try:
        frontend_path = Path(__file__).parent.parent / "frontend"
        dist_path = frontend_path / "dist"
        
        if dist_path.exists():
            print("Using built frontend files...")
            frontend_server_running = True
            return
        
        import subprocess
        import platform
        
        if platform.system() == "Windows":
            npm_cmd = "npm"
        else:
            npm_cmd = "npm"
        
        process = subprocess.Popen(
            [npm_cmd, "run", "dev"],
            cwd=str(frontend_path),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            shell=True
        )
        
        frontend_server_running = True
        print(f"Frontend server started on port {FRONTEND_PORT}")
        
    except Exception as e:
        print(f"Frontend server error: {e}")
        frontend_server_running = False

def wait_for_server(host, port, timeout=30):
    import socket
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                result = s.connect_ex((host, port))
                if result == 0:
                    return True
        except:
            pass
        time.sleep(0.5)
    return False

class Api:
    def __init__(self):
        self.window = None
    
    def set_window(self, window):
        self.window = window
    
    def open_external(self, url):
        webbrowser.open(url)
    
    def get_backend_url(self):
        return f"http://{BACKEND_HOST}:{BACKEND_PORT}"
    
    def get_frontend_url(self):
        frontend_path = Path(__file__).parent.parent / "frontend" / "dist"
        if frontend_path.exists():
            return str(frontend_path)
        return f"http://{BACKEND_HOST}:{FRONTEND_PORT}"

def main():
    print("Starting Bug Tracker Desktop Application...")
    print("=" * 50)
    
    print("\n[1/3] Starting backend server...")
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    if wait_for_server(BACKEND_HOST, BACKEND_PORT, timeout=30):
        print(f"✓ Backend server is running on http://{BACKEND_HOST}:{BACKEND_PORT}")
    else:
        print("✗ Failed to start backend server")
        return
    
    print("\n[2/3] Starting frontend server...")
    frontend_path = Path(__file__).parent.parent / "frontend" / "dist"
    
    if not frontend_path.exists():
        frontend_thread = threading.Thread(target=run_frontend, daemon=True)
        frontend_thread.start()
        
        if wait_for_server(BACKEND_HOST, FRONTEND_PORT, timeout=60):
            print(f"✓ Frontend server is running on http://{BACKEND_HOST}:{FRONTEND_PORT}")
        else:
            print("✗ Failed to start frontend server")
            print("Please make sure to run 'npm install' and 'npm run build' in the frontend directory")
    else:
        print(f"✓ Using built frontend files from {frontend_path}")
    
    print("\n[3/3] Opening WebView window...")
    
    api = Api()
    
    window_title = "Bug Tracker - Bug追踪系统"
    window_width = 1400
    window_height = 900
    
    frontend_dist = Path(__file__).parent.parent / "frontend" / "dist"
    if frontend_dist.exists():
        html_path = frontend_dist / "index.html"
        window = webview.create_window(
            window_title,
            str(html_path),
            width=window_width,
            height=window_height,
            resizable=True,
            js_api=api
        )
    else:
        window = webview.create_window(
            window_title,
            f"http://{BACKEND_HOST}:{FRONTEND_PORT}",
            width=window_width,
            height=window_height,
            resizable=True,
            js_api=api
        )
    
    api.set_window(window)
    
    print("\n" + "=" * 50)
    print("Bug Tracker Desktop Application is ready!")
    print(f"Backend: http://{BACKEND_HOST}:{BACKEND_PORT}")
    print(f"Frontend: http://{BACKEND_HOST}:{FRONTEND_PORT}")
    print("=" * 50)
    print("\nDefault users:")
    print("  - admin / admin123 (超级管理员)")
    print("  - dev / dev123 (开发人员)")
    print("  - tester / tester123 (测试人员)")
    print("  - product / product123 (产品经理)")
    print("  - pm / pm123 (项目经理)")
    
    webview.start(debug=True)

if __name__ == "__main__":
    main()
