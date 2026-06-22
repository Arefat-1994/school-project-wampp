
import sys
import traceback
sys.path.append('.')
try:
    from utils import execute_query
    print("Utils imported.")
    
    tables = ['families', 'student_registrations', 'applications', 'result_kg_o'] # Check one result table too
    
    for table in tables:
        print(f"\n--- Describes {table} ---")
        try:
            res = execute_query(f"DESCRIBE `{table}`", fetch=True)
            if res:
                for row in res:
                    print(row)
            else:
                print(f"Table {table} not found or empty description.")
        except Exception as e:
            print(f"Error describing {table}: {e}")
            
except Exception as e:
    traceback.print_exc()
