import pandas as pd
from datetime import datetime

LOG_FILE = "logs/file_activity_log.csv"

# Thresholds (tunable later)
BURST_THRESHOLD = 10       # events
TIME_WINDOW_SECONDS = 5    # seconds


def load_logs():
    return pd.read_csv(LOG_FILE, parse_dates=["timestamp"])


def analyze_activity(df):
    print("\n[*] Analyzing file activity patterns...\n")

    # Sort by time
    df = df.sort_values("timestamp")

    # Sliding window analysis
    suspicious_windows = []

    for i in range(len(df)):
        window_start = df.iloc[i]["timestamp"]
        window_end = window_start + pd.Timedelta(seconds=TIME_WINDOW_SECONDS)

        window_df = df[
            (df["timestamp"] >= window_start) &
            (df["timestamp"] <= window_end)
        ]

        event_count = len(window_df)

        if event_count >= BURST_THRESHOLD:
            suspicious_windows.append({
                "start_time": window_start,
                "end_time": window_end,
                "event_count": event_count
            })

    # Deduplicate windows that overlap significantly or are subsets
    # This keeps output clean if a burst is detected multiple times
    unique_suspicious = []
    if suspicious_windows:
        # Simple deduplication: take the first window for a burst
        last_end = None
        for w in suspicious_windows:
            if last_end is None or w["start_time"] > last_end:
                unique_suspicious.append(w)
                last_end = w["end_time"]

    return unique_suspicious


def report_results(windows):
    if not windows:
        print("[✓] No abnormal file activity detected.")
        return

    print("[⚠] Suspicious File Activity Detected!\n")
    for w in windows:
        print(
            f" Time Window: {w['start_time']} → {w['end_time']} | "
            f"Events: {w['event_count']}"
        )


if __name__ == "__main__":
    try:
        df = load_logs()
        windows = analyze_activity(df)
        report_results(windows)
    except FileNotFoundError:
        print(f"[!] Log file not found at {LOG_FILE}. Please run the monitor first.")
    except Exception as e:
        print(f"[!] Error: {e}")
