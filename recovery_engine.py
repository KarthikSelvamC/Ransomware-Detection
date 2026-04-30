import os
import hashlib
import shutil
from datetime import datetime

# ==============================
# AEGIS RECOVERY ENGINE
# ==============================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SANDBOX_DIR = os.path.join(BASE_DIR, "ransomware_test")
BACKUP_1 = os.path.join(BASE_DIR, "backups/backup1")
BACKUP_2 = os.path.join(BASE_DIR, "backups/backup2")

def get_hash(file_path):
    hasher = hashlib.md5()
    try:
        with open(file_path, 'rb') as f:
            buf = f.read(65536)
            while len(buf) > 0:
                hasher.update(buf)
                buf = f.read(65536)
        return hasher.hexdigest()
    except:
        return None

def find_latest_backup(root_dir):
    backups = [os.path.join(root_dir, d) for d in os.listdir(root_dir) if os.path.isdir(os.path.join(root_dir, d))]
    if not backups: return None
    return max(backups, key=os.path.getmtime)

def run_integrity_recovery():
    print("🛡️ [AEGIS RECOVERY] Initializing Smart Integrity Check...")
    
    b1_latest = find_latest_backup(BACKUP_1)
    b2_latest = find_latest_backup(BACKUP_2)
    
    if not b1_latest or not b2_latest:
        print("❌ Error: No valid backups found in both repositories.")
        return

    print(f"[*] Analyzing Backup A: {os.path.basename(b1_latest)}")
    print(f"[*] Analyzing Backup B: {os.path.basename(b2_latest)}")
    
    restored_count = 0
    corrupted_count = 0
    
    # Target files in Backup 1
    files_to_check = os.listdir(b1_latest)
    
    for filename in files_to_check:
        path1 = os.path.join(b1_latest, filename)
        path2 = os.path.join(b2_latest, filename)
        
        if os.path.isfile(path1) and os.path.exists(path2):
            h1 = get_hash(path1)
            h2 = get_hash(path2)
            
            # Logic: If hashes match, the file is clean (unmutated across backups)
            if h1 == h2 and h1 is not None:
                shutil.copy2(path1, os.path.join(SANDBOX_DIR, filename))
                print(f"✅ Verified & Restored: {filename}")
                restored_count += 1
            else:
                print(f"⚠️ Integrity Failure: {filename} (Possible corruption or mutation)")
                corrupted_count += 1
    
    print(f"\n--- Recovery Finished ---")
    print(f"Successfully Restored: {restored_count}")
    print(f"Integrity Failures: {corrupted_count}")
    if corrupted_count == 0:
        print("🚀 System state fully recovered to last known clean baseline.")

if __name__ == "__main__":
    run_integrity_recovery()
