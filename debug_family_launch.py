
import tkinter as tk
from tkinter import messagebox
import sys
import traceback

# Add current directory to path
sys.path.append('.')

def log(msg):
    with open("debug_crash.txt", "a") as f:
        f.write(msg + "\n")

log("Starting debug launch...")

try:
    from family_dashboard import FamilyDashboard
    from config import COLORS, FONTS
    from utils import execute_query
    log("Imports successful.")
except Exception as e:
    log(f"Import Error: {e}")
    traceback.print_exc()
    sys.exit(1)

def test_launch():
    log("Attempting to launch FamilyDashboard...")
    root = tk.Tk()
    root.withdraw() # Hide root
    
    try:
        # Mock a user_id. We might need a real one if the queries fail hard.
        # But let's try with a dummy ID 1 first.
        # Ensuring we pass user_id as int
        log("Initializing Dashboard with user_id=1...")
        app = FamilyDashboard(user_id=1, username="DebugUser")
        log("FamilyDashboard launched successfully!")
    except Exception as e:
        err = traceback.format_exc()
        log("CRASH DETECTED!")
        log(err)
        print("-" * 30)
        print(err)
        print("-" * 30)
        messagebox.showerror("Crash Report", f"Error: {e}\n\nSee debug_crash.txt for details.")

if __name__ == "__main__":
    try:
        test_launch()
    except Exception as e:
        err = traceback.format_exc()
        log(f"Top level error: {err}")
        print(f"Top level error: {e}")
