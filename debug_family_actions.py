
import sys
import traceback
import os

def log(msg):
    with open("progress.log", "a", encoding='utf-8') as f:
        f.write(msg + "\n")

sys.path.append('.')
log("Script started.")

try:
    import tkinter as tk
    log("Tkinter imported.")
    
    from family_dashboard import FamilyDashboard
    log("FamilyDashboard imported.")
    
    from family_submission import FamilySubmission
    log("FamilySubmission imported.")
    
    from family_profile import FamilyProfile
    log("FamilyProfile imported.")
    
    from family_progress import FamilyProgress, FamilyResults
    log("FamilyProgress imported.")
    
except Exception as e:
    log(f"Import Error: {traceback.format_exc()}")
    sys.exit(1)

def test_actions():
    log("Starting test_actions...")
    try:
        root = tk.Tk()
        root.withdraw()
        log("Tk root created.")
        
        user_id = 1
        log(f"Initializing FamilyDashboard with user_id={user_id}...")
        
        # We need to simulate the DB environment or at least not crash if DB is empty
        # FamilyDashboard calls load_family_info -> execute_query
        
        try:
            app = FamilyDashboard(user_id=user_id, username="DebugUser")
            log("FamilyDashboard initialized.")
        except Exception as e:
            log(f"FamilyDashboard Init Fail: {traceback.format_exc()}")
            return

        # Test Profile
        log("\n--- Testing Open Profile ---")
        try:
            log("Init FamilyProfile...")
            fp = FamilyProfile(user_id, app.family_id)
            log("FamilyProfile OK.")
            fp.window.destroy()
        except Exception as e:
            log(f"FAIL: Profile Crash: {traceback.format_exc()}")

        # Test Submission
        log("\n--- Testing Open Submission ---")
        try:
            log("Init FamilySubmission...")
            fs = FamilySubmission(user_id, app.family_id)
            log("FamilySubmission OK.")
            fs.window.destroy()
        except Exception as e:
            log(f"FAIL: Submission Crash: {traceback.format_exc()}")

        # Test Results
        log("\n--- Testing Open Results ---")
        try:
            log("Init FamilyResults...")
            students = app.linked_students
            if not students:
                log("No students, using mock.")
                # structure: (id, student_id, first, last, grade)
                students = [(1, "ST001", "Test", "Student", "Grade 1")]
            
            fr = FamilyResults(user_id, app.family_id, students)
            log("FamilyResults OK.")
            fr.window.destroy()
        except Exception as e:
            log(f"FAIL: Results Crash: {traceback.format_exc()}")

    except Exception as e:
        log(f"CRASH: {traceback.format_exc()}")

if __name__ == "__main__":
    test_actions()
