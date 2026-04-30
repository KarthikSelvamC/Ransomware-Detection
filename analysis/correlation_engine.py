import csv
from datetime import datetime, timedelta
import os

BURST_THRESHOLD = 10
TIME_WINDOW_SECONDS = 5
ENTROPY_THRESHOLD = 7.5

LOG_FILE = "logs/file_activity_log.csv"
ENTROPY_FILE = "logs/entropy_alerts.csv"


def load_entropy_alerts():
    alerts = []
    if not os.path.exists(ENTROPY_FILE):
        return alerts
        
    try:
        with open(ENTROPY_FILE, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    alerts.append({
                        "file": row["file_path"],
                        "entropy": float(row["entropy"]),
                        "time": datetime.strptime(row["timestamp"], "%Y-%m-%d %H:%M:%S")
                    })
                except (ValueError, KeyError):
                    continue
    except Exception as e:
        print(f"[!] Error loading entropy alerts: {e}")
        
    return alerts


def correlate():
    print("\n[*] Correlating behavior + entropy signals...\n")

    entropy_alerts = load_entropy_alerts()

    if not os.path.exists(LOG_FILE):
        print(f"[!] Log file not found at {LOG_FILE}")
        return

    try:
        with open(LOG_FILE, newline="") as f:
            reader = csv.DictReader(f)
            events = list(reader)
    except Exception as e:
        print(f"[!] Error reading logs: {e}")
        return

    found_critical = False
    
    # Analyze windows
    for i in range(len(events)):
        try:
            t_start = datetime.strptime(events[i]["timestamp"], "%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
            
        t_end = t_start + timedelta(seconds=TIME_WINDOW_SECONDS)

        window = []
        for e in events:
            try:
                et = datetime.strptime(e["timestamp"], "%Y-%m-%d %H:%M:%S")
                if t_start <= et <= t_end:
                    window.append(e)
            except ValueError:
                continue

        if len(window) >= BURST_THRESHOLD:
            # Check if any entropy alert happened in this window
            for ea in entropy_alerts:
                if t_start <= ea["time"] <= t_end:
                    print("🚨🚨 RANSOMWARE EARLY WARNING 🚨🚨")
                    print(f" Time Window : {t_start} → {t_end}")
                    print(f" Burst Events: {len(window)}")
                    print(f" High Entropy: {ea['entropy']:.2f} (File: {os.path.basename(ea['file'])})")
                    print(" Risk Level  : CRITICAL")
                    print(" Action Recommended: ISOLATE ENDPOINT IMMEDIATELY\n")
                    found_critical = True
                    # To avoid spamming, we could return here or keep track of alerted windows
                    return 

    if not found_critical:
        print("[✓] No correlated ransomware behavior detected.")


if __name__ == "__main__":
    correlate()
