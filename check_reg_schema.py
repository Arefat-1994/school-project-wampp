
from utils import execute_query
import json

def get_schema():
    try:
        cols = execute_query("SHOW COLUMNS FROM student_registrations", fetch=True)
        if cols:
            for c in cols:
                print(c)
        else:
            print("Table not found or no columns.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    get_schema()
