import os
import sys
import socket
import subprocess
import webbrowser
import uvicorn

# Force utf-8 encoding for standard output on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

def free_port(port=8000):
    """Automatically terminates any stale background process listening on port 8000."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(('127.0.0.1', port)) == 0:
                print(f"[Port Guard]: Port {port} is occupied. Freeing stale process...")
                if sys.platform == "win32":
                    out = subprocess.check_output(f"netstat -ano | findstr :{port}", shell=True).decode('utf-8', errors='ignore')
                    lines = out.strip().split('\n')
                    pids = set()
                    for line in lines:
                        if 'LISTENING' in line:
                            parts = line.strip().split()
                            if len(parts) >= 5:
                                pids.add(parts[-1])
                    for pid in pids:
                        subprocess.run(f"taskkill /F /PID {pid}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                print(f"[Port Guard]: Port {port} freed successfully!")
    except Exception as e:
        print(f"[Port Guard Note]: {e}")

def start():
    free_port(8000)

    print("=" * 60)
    print("   [+] STARTING NOVA AI VOICE OPERATING SYSTEM (v3.5)   ")
    print("=" * 60)
    print("   - Web UI: http://localhost:8000")
    print("   - WebSocket Neural Sync: ws://localhost:8000/ws")
    print("   - Multi-Agent Orchestrator: ACTIVE")
    print("   - Memory Graph & MCP Gateway: ONLINE")
    print("=" * 60)

    # Open UI in browser
    try:
        webbrowser.open("http://localhost:8000")
    except Exception as e:
        print(f"Browser launch note: {e}")

    # Start FastAPI server
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=False)

if __name__ == "__main__":
    start()