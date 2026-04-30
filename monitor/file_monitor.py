import time
import csv
import os
import math
import psutil
import json
import shutil
import hashlib
import subprocess
from datetime import datetime, timedelta
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from collections import deque

# ==============================
# PATH DEFINITIONS
# ==============================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONITORED_DIR = os.path.join(BASE_DIR, "ransomware_test")
CONFIG_FILE = os.path.join(BASE_DIR, "config/system_config.json")
LOG_DIR = os.path.join(BASE_DIR, "logs")
BACKUP_DIRS = [os.path.join(BASE_DIR, "backups/backup1"), os.path.join(BASE_DIR, "backups/backup2")]

# Log Files
ACTIVITY_LOG = os.path.join(LOG_DIR, "file_activity_log.csv")
ENTROPY_LOG = os.path.join(LOG_DIR, "entropy_alerts.csv")
METRICS_LOG = os.path.join(LOG_DIR, "response_metrics.csv")
RISK_LOG = os.path.join(LOG_DIR, "risk_events.csv")

# ==============================
# GLOBAL CONSTANTS
# ==============================
BURST_WINDOW_SECONDS = 30 # Catch slow ransomware

# ==============================
# STATE & CONFIG
# ==============================
current_config = {}
last_backup_time = datetime.now()

def load_config():
    global current_config
    try:
        with open(CONFIG_FILE, 'r') as f:
            current_config = json.load(f)
    except Exception as e:
        # Default fallback
        current_config = {
            "entropy_threshold": 7.0,
            "auto_response": True,
            "scan_interval_ms": 100,
            "burst_threshold": 3,
            "backup_interval_minutes": 4,
            "protection_mode": "ACTIVE-KILL"
        }

# ==============================
# UTILS & SECURITY LOGIC
# ==============================
def calculate_entropy(file_path):
    try:
        if not os.path.isfile(file_path): return None
        with open(file_path, "rb") as f:
            data = f.read(8192) # Sample 8KB
        if not data: return 0.0
        frequency = {}
        for byte in data: frequency[byte] = frequency.get(byte, 0) + 1
        entropy = 0
        data_len = len(data)
        for count in frequency.values():
            p = count / data_len
            entropy -= p * math.log2(p)
        return entropy
    except: return None

def create_snapshot():
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    for b_dir in BACKUP_DIRS:
        snap_path = os.path.join(b_dir, f"SNAPSHOT_{ts}")
        try:
            shutil.copytree(MONITORED_DIR, snap_path, dirs_exist_ok=True)
            print(f"📸 Snapshot created: {snap_path}")
        except: pass

def run_backup():
    global last_backup_time
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M")
    for b_dir in BACKUP_DIRS:
        dest = os.path.join(b_dir, ts)
        try:
            shutil.copytree(MONITORED_DIR, dest, dirs_exist_ok=True)
        except: pass
    last_backup_time = datetime.now()

def kill_offender():
    start_time = time.perf_counter()
    killed = 0
    pids_seen = set()
    
    try:
        # psutil scan
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['pid'] == os.getpid(): continue
                cmdline = " ".join(proc.info['cmdline'] or [])
                if MONITORED_DIR in cmdline or "simulator.py" in cmdline:
                    if "app.py" in cmdline or "file_monitor.py" in cmdline: continue
                    proc.kill()
                    killed += 1
                    pids_seen.add(proc.info['pid'])
            except: continue
        
        # lsof fallback
        if killed == 0:
            try:
                out = subprocess.check_output(["lsof", "-t", "+D", MONITORED_DIR]).decode().split()
                for pid in out:
                    pid = int(pid)
                    if pid != os.getpid():
                        os.kill(pid, 9)
                        killed += 1
            except: pass
            
    except: pass

    end_time = time.perf_counter()
    response_ms = (end_time - start_time) * 1000
    
    with open(METRICS_LOG, "a", newline="") as f:
        csv.writer(f).writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), response_ms, "CRITICAL"])
        
    return killed, response_ms

# ==============================
# EVENT HANDLER
# ==============================
class AegisCoreHandler(FileSystemEventHandler):
    def __init__(self):
        self.events = deque()
        self.last_alert = 0

    def process(self, event_type, path):
        load_config()
        ts = datetime.now()
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S")
        day_str = ts.strftime("%a")

        # 1. Log Activity
        with open(ACTIVITY_LOG, "a", newline="") as f:
            csv.writer(f).writerow([ts_str, event_type, path])
        
        # 2. Track Burst
        now_ts = ts.timestamp()
        self.events.append(now_ts)
        while self.events and self.events[0] < now_ts - BURST_WINDOW_SECONDS:
            self.events.popleft()
        
        # 3. Analyze Entropy
        if os.path.isfile(path):
            entropy = calculate_entropy(path)
            if entropy and entropy >= current_config.get("entropy_threshold", 7.0):
                # Log Alert
                with open(ENTROPY_LOG, "a", newline="") as f:
                    csv.writer(f).writerow([ts_str, path, entropy])
                
                with open(RISK_LOG, "a", newline="") as f:
                    csv.writer(f).writerow([ts_str, day_str, "Entropy Spike", os.path.basename(path), "CRITICAL"])
                
                # 4. Correlation & Response
                if len(self.events) >= current_config.get("burst_threshold", 3):
                    if time.time() - self.last_alert > 5:
                        self.last_alert = time.time()
                        if current_config.get("auto_response", True):
                            create_snapshot()
                            killed, r_time = kill_offender()
                            print(f"🛡️ [AEGIS] Attack Neutralized in {r_time:.2f}msPID TERMINATED.")

    def on_modified(self, event):
        if not event.is_directory: self.process("MODIFIED", event.src_path)
    def on_created(self, event):
        if not event.is_directory: self.process("CREATED", event.src_path)
    def on_moved(self, event):
        if not event.is_directory: self.process("RENAMED", event.dest_path)

# ==============================
# MAIN ENGINE LOOP
# ==============================
def start_engine():
    load_config()
    print("🛡️ AEGIS ENTERPRISE ENGINE STARTING...")
    
    # Init Logs
    for path in [ACTIVITY_LOG, ENTROPY_LOG, METRICS_LOG, RISK_LOG]:
        if not os.path.exists(path):
            with open(path, "w", newline="") as f:
                writer = csv.writer(f)
                if path == ACTIVITY_LOG: writer.writerow(["timestamp", "event_type", "src_path"])
                elif path == ENTROPY_LOG: writer.writerow(["timestamp", "file_path", "entropy"])
                elif path == METRICS_LOG: writer.writerow(["timestamp", "response_time_ms", "risk_level"])
                elif path == RISK_LOG: writer.writerow(["Time", "Day", "Event Type", "File", "Risk"])

    handler = AegisCoreHandler()
    observer = Observer()
    observer.schedule(handler, MONITORED_DIR, recursive=True)
    observer.start()

    try:
        while True:
            load_config()
            if datetime.now() >= last_backup_time + timedelta(minutes=current_config.get("backup_interval_minutes", 4)):
                run_backup()
            time.sleep(current_config.get("scan_interval_ms", 1000) / 1000.0)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    start_engine()
