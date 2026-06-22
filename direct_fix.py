
from utils import execute_query
try:
    print("Fixing student_registrations...")
    execute_query("ALTER TABLE student_registrations MODIFY COLUMN student_id VARCHAR(50) NOT NULL")
    print("Fixing applications...")
    execute_query("ALTER TABLE applications MODIFY COLUMN student_id VARCHAR(50)")
    print("Fixing students...")
    execute_query("ALTER TABLE students MODIFY COLUMN student_id VARCHAR(50) NOT NULL")
    print("Done.")
except Exception as e:
    print(f"Error: {e}")
