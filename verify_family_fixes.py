import mysql.connector
from config import DB_CONFIG
from utils import execute_query

def verify_fixes():
    try:
        print("--- Verifying Family Dashboard Fixes ---")
        
        # 1. Check if we have any family and their phone
        family = execute_query("SELECT id, family_id, phone FROM families LIMIT 1", fetch=True, fetch_one=True)
        if not family:
            print("No family found in database to test with.")
            return
        
        family_id, family_id_code, family_phone = family
        print(f"Testing with Family: {family_id_code}, Phone: {family_phone}")
        
        # 2. Test Linking Logic
        student_query = """
            SELECT student_id, first_name, last_name, selected_grade
            FROM applications
            WHERE guardian_phone = %s OR father_phone = %s OR mother_phone = %s
        """
        students = execute_query(student_query, (family_phone, family_phone, family_phone), fetch=True)
        
        if students:
            print(f"PASS: Found {len(students)} students linked to phone {family_phone}")
            for s in students:
                print(f"  - {s[1]} {s[2]} ({s[0]}) Grade: {s[3]}")
                
                # 3. Test Dynamic Result Loading for one student
                grade = s[3]
                if grade:
                    table_suffix = grade.lower().replace(" ", "_").replace("-", "_")
                    result_table = f"result_{table_suffix}"
                    
                    try:
                        res_query = f"SELECT COUNT(*) FROM `{result_table}` WHERE student_id = %s"
                        count = execute_query(res_query, (s[0],), fetch=True, fetch_one=True)
                        print(f"  - Result Table '{result_table}' check: Found {count[0]} records")
                    except Exception as e:
                        print(f"  - Result Table '{result_table}' check: Table might not exist yet or error: {e}")
        else:
            print(f"FAIL: No students found for phone {family_phone}. Check applications table.")

        # 4. Check Announcements for Parents
        ann_query = "SELECT COUNT(*) FROM announcements WHERE target_role IN ('Parent', 'All') AND is_active = TRUE"
        ann_count = execute_query(ann_query, fetch=True, fetch_one=True)
        print(f"Announcements for Parents/All: {ann_count[0] if ann_count else 0}")
        
    except Exception as e:
        print(f"Verification script error: {e}")

if __name__ == '__main__':
    verify_fixes()
