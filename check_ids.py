
from utils import execute_query
import json

def check_ids():
    with open("id_check_log.txt", "w") as f:
        f.write("--- Applications ---\n")
        apps = execute_query("SELECT id, student_id, first_name, last_name FROM applications WHERE student_id IS NOT NULL LIMIT 10", fetch=True)
        f.write(json.dumps(apps, indent=2) + "\n\n")
        
        f.write("--- Student Registrations ---\n")
        regs = execute_query("SELECT registration_id, application_id, student_id, first_name FROM student_registrations LIMIT 10", fetch=True)
        f.write(json.dumps(regs, indent=2) + "\n\n")
        
        f.write("--- Result Tables (Sample) ---\n")
        # Find a result table that has data
        tables = execute_query("SHOW TABLES LIKE 'result_%'", fetch=True)
        for t in tables:
            tname = t[0]
            count = execute_query(f"SELECT COUNT(*) FROM `{tname}`", fetch=True, fetch_one=True)[0]
            if count > 0:
                f.write(f"Table {tname} has {count} rows. Samples:\n")
                samples = execute_query(f"SELECT student_id, subject_name, total FROM `{tname}` LIMIT 5", fetch=True)
                f.write(json.dumps(samples, indent=2) + "\n")
                break

if __name__ == "__main__":
    check_ids()
 Maryland
