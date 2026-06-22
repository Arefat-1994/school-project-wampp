from utils import execute_query

tables = ['applications', 'teachers', 'families', 'student_registrations', 'users', 'announcements']
for table in tables:
    print(f"\n--- Schema for {table} ---")
    try:
        cols = execute_query(f"DESCRIBE {table}", fetch=True)
        if cols:
            for col in cols:
                print(f"  {col[0]} ({col[1]})")
        else:
            print("  [Table not found or empty]")
    except Exception as e:
        print(f"  [Error: {e}]")
