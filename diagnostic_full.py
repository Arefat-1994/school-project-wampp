from utils import execute_query
import json

def dump_all_schemas():
    tables = ['students', 'applications', 'student_registrations', 'families', 'users', 'teachers']
    schema = {}
    for table in tables:
        try:
            cols = execute_query(f"SHOW COLUMNS FROM {table}", fetch=True)
            schema[table] = [c[0] for c in cols]
        except Exception as e:
            schema[table] = f"Error: {e}"
    
    # Also sample data for IDs
    samples = {}
    for table in ['students', 'applications', 'student_registrations']:
        try:
            data = execute_query(f"SELECT student_id, first_name, last_name FROM {table} LIMIT 3", fetch=True)
            samples[table] = data
        except Exception as e:
            samples[table] = f"Error: {e}"

    # Check result table sample
    try:
        res_tables = execute_query("SHOW TABLES LIKE 'result_grade_1'", fetch=True)
        if res_tables:
            res_data = execute_query("SELECT student_id, subject_name, total FROM result_grade_1 LIMIT 3", fetch=True)
            samples['result_grade_1'] = res_data
    except Exception as e:
        samples['result_grade_1'] = f"Error: {e}"

    with open("full_diagnostic.json", "w") as f:
        json.dump({"schema": schema, "samples": samples}, f, indent=4)
    print("Diagnostic dumped to full_diagnostic.json")

if __name__ == "__main__":
    dump_all_schemas()
