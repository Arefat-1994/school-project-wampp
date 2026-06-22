
from utils import execute_query
import re

def check_db():
    with open("db_debug_result.txt", "w", encoding='utf-8') as f:
        f.write("--- FAMILIES COLUMNS ---\n")
        cols = execute_query("SHOW COLUMNS FROM families", fetch=True)
        if cols:
            for c in cols:
                f.write(str(c) + "\n")
        
        f.write("\n--- RECENT FAMILIES DATA ---\n")
        recent = execute_query("SELECT id, user_id, guardian_name, guardian_phone, locked_at FROM families ORDER BY id DESC LIMIT 5", fetch=True)
        if recent:
            for r in recent:
                f.write(f"ID: {r[0]}, UID: {r[1]}, Name: '{r[2]}', Phone: '{r[3]}', Locked: {r[4]}\n")
        
        f.write("\n--- APPLICATIONS RELEVANT DATA ---\n")
        # Check first 5 applications to see if phone numbers are there
        apps = execute_query("SELECT id, student_id, first_name, last_name, guardian_name, guardian_phone FROM applications LIMIT 5", fetch=True)
        if apps:
            for a in apps:
                f.write(str(a) + "\n")

if __name__ == "__main__":
    check_db()
