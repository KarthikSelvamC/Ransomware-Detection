import subprocess
import time
import sys
import os
import shutil

# ==============================
# AEGI MASTER LAUNCHER v2.5
# ==============================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SANDBOX_DIR = os.path.join(BASE_DIR, "ransomware_test")

def sanitize():
    print("[*] Sanitizing environment and clearing ports...")
    os.system("lsof -ti:5001 | xargs kill -9 > /dev/null 2>&1")
    os.system("ps aux | grep -E 'file_monitor.py|app.py' | grep -v grep | awk '{print $2}' | xargs kill -9 > /dev/null 2>&1")
    
    # Ensure directories exist
    for d in ["logs", "config", "backups/backup1", "backups/backup2", "ransomware_test"]:
        os.makedirs(os.path.join(BASE_DIR, d), exist_ok=True)

    # Re-seed sandbox if empty
    if not os.listdir(SANDBOX_DIR):
        print("[*] Seeding sandbox with test files...")
        for i in range(1, 16):
            with open(os.path.join(SANDBOX_DIR, f"doc_{i}.txt"), "w") as f:
                f.write(f"This is a legitimate enterprise document number {i}. Sensitive data included.")

def launch():
    sanitize()
    print("""
    🛡️  Starting AEGIS ENTERPRISE SUITE v2.5
    -------------------------------------------
    """)

    # 1. Start Engine
    print("[*] Launching Behavioral Detection Engine...")
    monitor_proc = subprocess.Popen([sys.executable, "monitor/file_monitor.py"])

    # 2. Start Dashboard
    print("[*] Launching Executive Command Center...")
    streamlit_path = os.path.join(BASE_DIR, ".venv/bin/streamlit")
    dashboard_proc = subprocess.Popen(
        [streamlit_path, "run", "dashboard/app.py", "--server.port", "5001", "--server.headless", "true"]
    )

    time.sleep(5)

    print(f"""
    ✅ AEGIS SYSTEM FULLY OPERATIONAL
    -------------------------------------------
    📊 Dashboard: http://localhost:5001
    🛡️  Shield PID: {monitor_proc.pid}
    📁 Protection Mode: ACTIVE-KILL (Sub-Second)
    -------------------------------------------
    KEEP THIS TERMINAL OPEN DURING DEMO.
    Press Ctrl+C to terminate the environment.
    """)

    try:
        while True:
            time.sleep(2)
            if monitor_proc.poll() is not None:
                print("🚨 SHIELD FAILURE: Restarting monitor...")
                monitor_proc = subprocess.Popen([sys.executable, "monitor/file_monitor.py"])
            if dashboard_proc.poll() is not None:
                print("🚨 DASHBOARD FAILURE: Restarting dashboard...")
                dashboard_proc = subprocess.Popen([streamlit_path, "run", "dashboard/app.py", "--server.port", "5001", "--server.headless", "true"])
    except KeyboardInterrupt:
        print("\n\n[!] Shutdown initiated...")
        monitor_proc.terminate()
        dashboard_proc.terminate()
        print("[✓] AEGIS System offline. Environment preserved.")

if __name__ == "__main__":
    launch()
