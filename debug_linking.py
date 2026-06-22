
from utils import execute_query

def diagnose_linking(user_id):
    print(f"--- Diagnosing linking for user_id: {user_id} ---")
    
    # 1. Get Family Info
    fam = execute_query("SELECT guardian_name, guardian_phone FROM families WHERE user_id = %s", (user_id,), fetch=True, fetch_one=True)
    if not fam:
        print("Error: No family found for this user_id.")
        return
    
    g_name, g_phone = fam
    print(f"Family Data: Guardian Name='{g_name}', Phone='{g_phone}'")
    
    # 2. Check Applications Table Structure
    cols = execute_query("SHOW COLUMNS FROM applications", fetch=True)
    col_names = [c[0] for c in cols]
    print(f"Applications table columns: {col_names}")
    
    if 'guardian_phone' not in col_names:
        print("CRITICAL: 'guardian_phone' column is MISSING from applications table!")
        return

    # 3. Look for potential matches in applications
    # Try case-insensitive name match first to see what's there
    print("\n--- Potential Name Matches (Case-Insensitive) ---")
    matches = execute_query("SELECT id, guardian_name, guardian_phone FROM applications WHERE LOWER(TRIM(guardian_name)) = LOWER(TRIM(%s))", (g_name,), fetch=True)
    
    if not matches:
        print("No student applications found with this guardian name.")
        # Try broader search
        print("\n--- Search by Partial Name ---")
        partial = execute_query("SELECT id, guardian_name, guardian_phone FROM applications WHERE guardian_name LIKE %s", (f"%{g_name}%",), fetch=True)
        for p in partial:
            print(f"Found: ID={p[0]}, Name='{p[1]}', Phone='{p[2]}'")
    else:
        for m in matches:
            app_id, app_name, app_phone = m
            phone_match = (str(app_phone).strip() == str(g_phone).strip())
            print(f"Found Match: ID={app_id}, Name='{app_name}', Phone='{app_phone}' | Phone Match: {phone_match}")

if __name__ == "__main__":
    # Test with a common user_id or ask user? I'll try to find the last family user_id
    res = execute_query("SELECT user_id FROM families ORDER BY id DESC LIMIT 1", fetch=True, fetch_one=True)
    if res:
        diagnose_linking(res[0])
    else:
        print("No families found in database.")
