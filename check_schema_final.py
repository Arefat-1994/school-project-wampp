from utils import execute_query
import sys

def check():
    tables = ['applications', 'teachers', 'families', 'student_registrations', 'users', 'announcements']
    with open('schema_log.txt', 'w') as f:
        for table in tables:
            f.write(f"\n--- {table} ---\n")
            try:
                res = execute_query(f"DESCRIBE {table}", fetch=True)
                if res:
                    for r in res:
                        f.write(f"{r[0]} | {r[1]}\n")
                else:
                    f.write("Empty or not found\n")
            except Exception as e:
                f.write(f"Error: {e}\n")

if __name__ == "__main__":
    check()
