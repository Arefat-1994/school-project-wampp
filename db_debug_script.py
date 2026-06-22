from utils import execute_query
import os

def debug():
    with open("db_debug.txt", "w") as f:
        try:
            f.write("--- result_grade_1 columns ---\n")
            cols = execute_query("SHOW COLUMNS FROM result_grade_1", fetch=True)
            for c in cols:
                f.write(str(c) + "\n")
                
            f.write("\n--- student_registrations columns ---\n")
            cols = execute_query("SHOW COLUMNS FROM student_registrations", fetch=True)
            for c in cols:
                f.write(str(c) + "\n")
                
            f.write("\n--- Sample result_grade_1 ---\n")
            data = execute_query("SELECT student_id, semester, academic_year FROM result_grade_1 LIMIT 5", fetch=True)
            for r in data:
                f.write(str(r) + "\n")
        except Exception as e:
            f.write(f"Error: {e}\n")

if __name__ == "__main__":
    debug()
