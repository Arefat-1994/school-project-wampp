
import sys
import traceback
sys.path.append('.')

def log_success():
    with open("success.txt", "w") as f:
        f.write("IMPORT SUCCESS")

try:
    from family_dashboard import FamilyDashboard
    print("Imported FamilyDashboard")
    
    # Also try to import family_progress to be sure
    from family_progress import FamilyProgress
    print("Imported FamilyProgress")
    
    log_success()
except Exception as e:
    with open("fail.txt", "w") as f:
        f.write(traceback.format_exc())
