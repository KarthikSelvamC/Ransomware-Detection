import os
import shutil

TARGET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ransomware_test")

def reset_files():
    print(f"🔄 Resetting ransomware test environment in {TARGET_DIR}...")
    
    # 1. Clear the directory
    if os.path.exists(TARGET_DIR):
        for filename in os.listdir(TARGET_DIR):
            file_path = os.path.join(TARGET_DIR, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f"Failed to delete {file_path}. Reason: {e}")
    else:
        os.makedirs(TARGET_DIR)

    # 2. Create fresh test files
    sample_content = [
        "Project Alpha financial report for Q1 2024. Confidential.",
        "Employee list and payroll details. Restricted access.",
        "Main server architecture and network topology diagrams.",
        "Strategic planning for upcoming product launch in June.",
        "Client database backup metadata and sync logs.",
        "Legal contracts with vendor partners - Signed 2023.",
        "Marketing assets and social media content calendar.",
        "Research and development notes on the new AI prototype.",
        "Internal security audit results and vulnerability report.",
        "User feedback summaries from the beta testing group."
    ]

    for i in range(1, 16):
        filename = f"document_{i}.txt"
        content = random_choice = sample_content[(i-1) % len(sample_content)]
        with open(os.path.join(TARGET_DIR, filename), "w") as f:
            f.write(content + f"\nThis is document version {i}.0.0\nCreated at: {os.path.getmtime(TARGET_DIR)}")
    
    print(f"✅ Successfully created 15 fresh test files in {TARGET_DIR}.")

if __name__ == "__main__":
    reset_files()
