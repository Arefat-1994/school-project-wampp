
import sys
import traceback
import tkinter as tk
import os

def log(msg):
    print(msg)
    sys.stdout.flush()

try:
    from family_submission import FamilySubmission
    from family_profile import FamilyProfile
    from family_progress import FamilyResults
    from utils import execute_query
    log("Imports OK.")
except:
    log(f"Import Fail: {traceback.format_exc()}")
    sys.exit(1)

def test():
    log("Starting Full Test...")
    try:
        root = tk.Tk()
        root.withdraw()
        
        # User ID 1 is likely Admin in this system (from main.py "Default Admin..."),
        # but admin might not have a family entry.
        # Let's find ANY user with a family entry.
        try:
            res = execute_query("SELECT user_id, id FROM families LIMIT 1", fetch=True, fetch_one=True)
            if res:
                user_id = res[0]
                family_id = res[1]
                log(f"Found existing family: user_id={user_id}, family_id={family_id}")
            else:
                log("No families found. Creating a test family for user_id=1.")
                user_id = 1
                execute_query("INSERT IGNORE INTO families (user_id, guardian_name) VALUES (1, 'Debug Guardian')")
                res = execute_query("SELECT id FROM families WHERE user_id=1", fetch=True, fetch_one=True)
                family_id = res[0]
                log(f"Created/Found test family: family_id={family_id}")
        except:
            log(f"DB Setup Fail: {traceback.format_exc()}")
            return

        # Test Profile with Data
        log("Testing Profile (with data)...")
        try:
            p = FamilyProfile(user_id, family_id)
            log("Profile Init OK (data loaded).")
            # Force update/display of photo to check for image issues
            if hasattr(p, 'photo_path') and p.photo_path:
                log(f"Photo path: {p.photo_path}")
            p.window.destroy()
        except:
            log(f"Profile FAIL: {traceback.format_exc()}")
            
        # Test Submission with Data
        log("Testing Submission (with data)...")
        try:
            s = FamilySubmission(user_id, family_id)
            log("Submission Init OK.")
            s.window.destroy()
        except:
            log(f"Submission FAIL: {traceback.format_exc()}")

    except:
        log(f"Main CRASH: {traceback.format_exc()}")

if __name__ == "__main__":
    test()
