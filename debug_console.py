
import sys
import traceback
import tkinter as tk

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
    log("Starting Component Test...")
    try:
        root = tk.Tk()
        root.withdraw()
        
        user_id = 1
        
        # We need to find a valid family_id if possible, or test with None
        try:
            res = execute_query("SELECT id FROM families WHERE user_id=%s", (user_id,), fetch=True, fetch_one=True)
            family_id = res[0] if res else None
            log(f"Using family_id: {family_id}")
        except:
            family_id = None
            log("Could not fetch family_id, using None")

        # Test Profile
        log("Testing Profile...")
        try:
            p = FamilyProfile(user_id, family_id)
            log("Profile Init OK.")
            p.window.destroy()
        except:
            log(f"Profile FAIL: {traceback.format_exc()}")
            
        # Test Submission
        log("Testing Submission...")
        try:
            s = FamilySubmission(user_id, family_id)
            log("Submission Init OK.")
            s.window.destroy()
        except:
            log(f"Submission FAIL: {traceback.format_exc()}")
            
        # Test Results
        log("Testing Results...")
        try:
            # Structure: (id, student_id, first, last, grade)
            sts = [(1, 'S1', 'Joe', 'Doe', 'Grade 1')]
            
            r = FamilyResults(user_id, family_id, sts)
            log("Results Init OK.")
            r.window.destroy()
        except:
            log(f"Results FAIL: {traceback.format_exc()}")

    except:
        log(f"Main CRASH: {traceback.format_exc()}")

if __name__ == "__main__":
    test()
