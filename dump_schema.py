from utils import execute_query
import json

def get_schema():
    with open("schema_dump.json", "w") as f:
        data = {
            "applications": execute_query("SHOW COLUMNS FROM applications", fetch=True),
            "student_registrations": execute_query("SHOW COLUMNS FROM student_registrations", fetch=True),
            "result_grade_1": execute_query("SHOW COLUMNS FROM result_grade_1", fetch=True)
        }
        json.dump(data, f, indent=4)

if __name__ == "__main__":
    get_schema()
