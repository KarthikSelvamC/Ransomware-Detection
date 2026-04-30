import os
import time
import random
import string

# CONFIG
TARGET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ransomware_test")

def simulate_ransomware():
    print("🔥 [ATTACKER] Starting malicious encryption process...")
    files = [f for f in os.listdir(TARGET_DIR) if os.path.isfile(os.path.join(TARGET_DIR, f)) and not f.endswith(".py")]
    
    if not files:
        print("❌ [ATTACKER] No files found to encrypt. Mission failed.")
        return

    print(f"🔥 [ATTACKER] Target identified: {len(files)} files found.")
    print("🔥 [ATTACKER] Encryption will take ~10 seconds. Observe the dashboard.")
    
    for filename in files:
        file_path = os.path.join(TARGET_DIR, filename)
        
        # Simulate 'ENCRYPTION' by overwriting with raw random data (High Entropy)
        try:
            print(f"🔥 [ATTACKER] Encrypting: {filename}...")
            # We create a new 'encrypted' version and delete the old one
            with open(file_path, "wb") as f:
                f.write(os.urandom(2048)) # High entropy random data
                f.flush()
                # Hold open for a moment so lsof can catch the PID
                time.sleep(1)
            
            # Rename to add .locked extension (Triggering 'RENAMED' event)
            new_path = file_path + ".locked"
            os.rename(file_path, new_path)
            
            # Delay to allow the EDR to catch us in the act
            time.sleep(0.1) 
            
        except Exception as e:
            print(f"❌ [ATTACKER] Error attacking {filename}: {e}")
            
    print("✅ [ATTACKER] All files encrypted. System compromised.")

if __name__ == "__main__":
    simulate_ransomware()
