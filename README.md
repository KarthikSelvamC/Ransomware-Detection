# 🛡️ REWS — Ransomware Early Warning System

> **Enterprise-grade behavioral ransomware detection, response, and monitoring — running entirely on your local machine.**

---

## Overview

REWS (Ransomware Early Warning System) is a real-time threat detection platform that monitors a sandboxed directory for ransomware behavioral patterns — file entropy spikes, burst modifications, and mass renames — and neutralizes threats in sub-second time.

It consists of two independently running subsystems orchestrated by a single launcher:

| Component | File | Role |
|---|---|---|
| **Behavioral Engine** | `monitor/file_monitor.py` | Watches sandbox, calculates entropy, triggers auto-kill |
| **Executive Dashboard** | `dashboard/app.py` | Streamlit UI for live telemetry, risk inspection, and config control |
| **Launcher** | `main.py` | Bootstraps both subsystems, keeps them alive with auto-restart |
| **Simulator** | `simulator.py` | Simulates a ransomware attack (for demo/testing) |
| **Recovery Engine** | `recovery_engine.py` | Restores files from the latest automatic backup snapshot |
| **Environment Reset** | `reset_test_env.py` | Wipes the sandbox and reseeds it with clean test documents |

---

## Architecture

```
REWS/
├── main.py                  # Master launcher
├── requirements.txt         # Python dependencies
├── simulator.py             # Ransomware attack simulator
├── recovery_engine.py       # File recovery from snapshots
├── reset_test_env.py        # Reset sandbox to clean state
│
├── monitor/
│   └── file_monitor.py      # Core detection + response engine
│
├── dashboard/
│   └── app.py               # Streamlit real-time dashboard
│
├── config/
│   └── system_config.json   # Live-editable detection parameters
│
├── logs/                    # Auto-generated telemetry (gitignored)
│   ├── file_activity_log.csv
│   ├── entropy_alerts.csv
│   ├── risk_events.csv
│   └── response_metrics.csv
│
├── backups/                 # Auto-generated snapshots (gitignored)
│   ├── backup1/
│   └── backup2/
│
└── ransomware_test/         # Monitored sandbox (gitignored)
    └── doc_*.txt
```

---

## Getting Started

### Prerequisites

- **Python 3.9+**
- macOS / Linux (uses `lsof` and `psutil` for process management)

### 1. Clone & Enter the Project

```bash
git clone <your-repo-url>
cd rews
```

### 2. Create & Activate a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the System

```bash
python main.py
```

The terminal will confirm both subsystems are online:

```
✅ AEGIS SYSTEM FULLY OPERATIONAL
-------------------------------------------
📊 Dashboard: http://localhost:5001
```

Open **http://localhost:5001** in your browser.

---

## Configuration

All detection parameters are stored in `config/system_config.json` and can be changed **live** from the dashboard sidebar without restarting.

| Parameter | Default | Description |
|---|---|---|
| `entropy_threshold` | `7.0` | Shannon entropy level that triggers an alert (0–8) |
| `burst_threshold` | `3` | Number of file events in the burst window to trigger a response |
| `scan_interval_ms` | `1000` | Polling interval for the watchdog observer |
| `backup_interval_minutes` | `4` | How often automatic snapshots are written to `backups/` |
| `auto_response` | `true` | If enabled, REWS kills the offending process automatically |
| `protection_mode` | `ACTIVE-KILL` | Informational label shown on the dashboard |

---

## Demo Workflow

### Simulate an Attack

In a **separate terminal** with the venv active:

```bash
source .venv/bin/activate
python simulator.py
```

This will encrypt files in `ransomware_test/` — the engine will detect, alert, and kill the process within milliseconds. Watch the dashboard update in real-time.

### Recover Files

After an attack simulation, restore from the latest backup snapshot:

```bash
python recovery_engine.py
```

### Reset the Sandbox

Wipe `ransomware_test/` and reseed with fresh documents:

```bash
python reset_test_env.py
```

---

## Stopping the System

Press `Ctrl+C` in the terminal running `main.py`. Both the engine and dashboard will be gracefully terminated.

---

## Notes

- **`.venv/`, `backups/`, `logs/`, and `ransomware_test/`** are gitignored — they are runtime artifacts, not source code.
- The `Venv/` folder (if present from a previous machine) is also gitignored as it contains absolute paths baked in from a different environment.
- If you see a `urllib3` SSL warning on Python 3.9 + macOS, it is harmless — it's a system LibreSSL version mismatch unrelated to REWS functionality.

---

## License

MIT
