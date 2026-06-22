
from utils import execute_query
import json

def diag():
    data = {}
    try:
        # Tables
        tables = execute_query("SHOW TABLES", fetch=True)
        data['tables'] = [t[0] for t in tables] if tables else []
        
        # Registration Settings
        if 'registration_settings' in data['tables']:
            settings = execute_query("SELECT * FROM registration_settings", fetch=True)
            data['registration_settings'] = settings
        
        # Student Registrations
        if 'student_registrations' in data['tables']:
            regs = execute_query("SELECT * FROM student_registrations LIMIT 10", fetch=True)
            data['student_registrations'] = regs
            
        # Applications
        if 'applications' in data['tables']:
            apps = execute_query("SELECT id, student_id, user_id, application_status, selected_grade FROM applications LIMIT 10", fetch=True)
            data['applications'] = apps
            
        # Result tables
        res_tables = [t for t in data['tables'] if t.startswith('result_')]
        data['result_tables_info'] = {}
        for rt in res_tables:
            count = execute_query(f"SELECT COUNT(*) FROM `{rt}`", fetch=True, fetch_one=True)
            data['result_tables_info'][rt] = count[0] if count else 0
            if data['result_tables_info'][rt] > 0:
                rows = execute_query(f"SELECT * FROM `{rt}` LIMIT 3", fetch=True)
                data[f'sample_{rt}'] = rows

        with open('diag_output.json', 'w') as f:
            json.dump(data, f, indent=4, default=str)
        print("Diagnostic complete. Results in diag_output.json")
    except Exception as e:
        with open('diag_error.txt', 'w') as f:
            f.write(str(e))
        print(f"Error: {e}")

if __name__ == "__main__":
    diag()
