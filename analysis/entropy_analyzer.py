import math
import os
import csv

LOG_FILE = "logs/file_activity_log.csv"
ENTROPY_THRESHOLD = 7.5  # Encryption indicator


def calculate_entropy(file_path):
    try:
        if not os.path.isfile(file_path):
            return None
            
        with open(file_path, "rb") as f:
            data = f.read()

        if not data:
            return 0.0

        frequency = {}
        for byte in data:
            frequency[byte] = frequency.get(byte, 0) + 1

        entropy = 0
        data_len = len(data)

        for count in frequency.values():
            p = count / data_len
            entropy -= p * math.log2(p)

        return entropy

    except Exception:
        return None


ENTROPY_LOG = "logs/entropy_alerts.csv"

def analyze_files():
    print("\n[*] Running entropy analysis...\n")

    if not os.path.exists(LOG_FILE):
        print(f"[!] Log file not found at {LOG_FILE}")
        return

    # Initialize entropy alerts file with headers
    if not os.path.exists(ENTROPY_LOG):
        with open(ENTROPY_LOG, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "file_path", "entropy"])

    # Using a set to avoid analyzing the same file multiple times
    analyzed_files = set()

    with open(LOG_FILE, newline="") as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:
            # We use 'src_path' as defined in our file_monitor.py
            file_path = row.get("src_path") or row.get("file_path")
            timestamp = row.get("timestamp")

            if not file_path or not os.path.exists(file_path) or file_path in analyzed_files:
                continue

            entropy = calculate_entropy(file_path)
            analyzed_files.add(file_path)

            if entropy is not None:
                if entropy >= ENTROPY_THRESHOLD:
                    print(
                        f"[🚨] High entropy (Encryption Risk)! | "
                        f"File: {os.path.basename(file_path)} | Entropy: {entropy:.2f}"
                    )
                    # Log alert for correlation engine
                    with open(ENTROPY_LOG, "a", newline="") as f:
                        writer = csv.writer(f)
                        writer.writerow([timestamp, file_path, entropy])
                else:
                    print(f"[✓] Normal entropy | File: {os.path.basename(file_path)} | Entropy: {entropy:.2f}")


if __name__ == "__main__":
    analyze_files()
