
from utils import execute_query, get_cumulative_performance, normalize_grade_to_table
from config import ACADEMIC_YEAR
import sys

def debug_performance():
    with open("perf_debug_log.txt", "w") as f:
        # Get a few students to check
        students = execute_query("SELECT student_id, first_name, last_name FROM applications WHERE student_id IS NOT NULL LIMIT 10", fetch=True)
        if not students:
            f.write("No students found in applications.\n")
            return

        for sid, fname, lname in students:
            f.write(f"\n--- Checking Student: {fname} {lname} ({sid}) ---\n")
            
            # Check registration
            reg = execute_query("SELECT grade_level, academic_year, semester FROM student_registrations WHERE student_id = %s", (sid,), fetch=True)
            f.write(f"Registrations: {reg}\n")
            
            # Check Grade level from app
            app = execute_query("SELECT selected_grade FROM applications WHERE student_id = %s", (sid,), fetch=True, fetch_one=True)
            f.write(f"Grade from App: {app}\n")
            
            if app:
                table = normalize_grade_to_table(app[0])
                f.write(f"Target table: {table}\n")
                if table:
                    # Check results in table
                    try:
                        res = execute_query(f"SELECT subject_name, semester, academic_year, total FROM `{table}` WHERE student_id = %s", (sid,), fetch=True)
                        f.write(f"Results in {table}: {res}\n")
                    except Exception as e:
                        f.write(f"Error reading {table}: {e}\n")
            
            # Call the performance function
            try:
                perf = get_cumulative_performance(sid, ACADEMIC_YEAR)
                f.write(f"Performance Result: {perf}\n")
            except Exception as e:
                f.write(f"Performance Function CRASHED: {e}\n")

if __name__ == "__main__":
    debug_performance()
