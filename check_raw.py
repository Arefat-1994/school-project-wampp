
from utils import execute_query
import json

def check_raw_results():
    with open("raw_perf_check.txt", "w") as f:
        # Check a specific student - let's find one with the prefix
        student = execute_query("SELECT student_id, selected_grade FROM applications WHERE student_id LIKE 'STU%' LIMIT 1", fetch=True, fetch_one=True)
        if not student:
            f.write("No STU prefixed students found in applications.\n")
            # Try without prefix
            student = execute_query("SELECT student_id, selected_grade FROM applications WHERE student_id IS NOT NULL LIMIT 1", fetch=True, fetch_one=True)
            if not student:
                f.write("No students found at all.\n")
                return
        
        sid = student[0]
        grade = student[1]
        f.write(f"Testing for Student: {sid}, Grade: {grade}\n")
        
        # Check registration
        reg = execute_query("SELECT grade_level, academic_year FROM student_registrations WHERE student_id = %s", (sid,), fetch=True)
        f.write(f"Registry says: {reg}\n")
        
        from utils import normalize_grade_to_table
        table = normalize_grade_to_table(grade)
        f.write(f"Resolved table: {table}\n")
        
        if table:
            # Query the table directly
            res = execute_query(f"SELECT * FROM `{table}` WHERE student_id = %s", (sid,), fetch=True)
            f.write(f"Raw results in {table}: {res}\n")
            
            # Query without ID filter but for this student's ID (to check for invisible chars)
            all_res = execute_query(f"SELECT student_id FROM `{table}` LIMIT 10", fetch=True)
            f.write(f"First 10 IDs in {table}: {all_res}\n")

if __name__ == "__main__":
    check_raw_results()
 Maryland
