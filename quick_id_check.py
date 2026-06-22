from utils import execute_query
import sys

def check():
    print("Checking result_grade_1...")
    res = execute_query("SELECT student_id, semester, academic_year, subject_name FROM result_grade_1", fetch=True)
    if res:
        print(f"Found {len(res)} results in result_grade_1")
        for r in res[:5]:
            print(r)
    else:
        print("No results in result_grade_1")

    print("\nChecking registrations...")
    regs = execute_query("SELECT student_id, grade_level, semester, academic_year FROM student_registrations", fetch=True)
    if regs:
        print(f"Found {len(regs)} registrations")
        for r in regs[:5]:
            print(r)
    else:
        print("No registrations found")

if __name__ == "__main__":
    check()
