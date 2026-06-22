from utils import execute_query

tables = ['applications', 'teachers', 'families', 'student_registrations']
for t in tables:
    try:
        res = execute_query(f"DESCRIBE {t}", fetch=True)
        cols = [r[0] for r in res]
        print(f"Table {t} has columns: {cols}")
        if 'id' in cols:
            print(f"  [OK] 'id' found in {t}")
        else:
            print(f"  [MISSING] 'id' NOT found in {t}!")
    except Exception as e:
        print(f"Error checking {t}: {e}")
