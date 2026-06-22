
from utils import execute_query
import re

def debug():
    with open("final_debug.txt", "w", encoding='utf-8') as f:
        f.write("--- CHECKING FAMILIES TABLE ---\n")
        # Get the very last entry to see what was just saved
        last_fam = execute_query("SELECT id, user_id, guardian_name, guardian_phone FROM families ORDER BY id DESC LIMIT 1", fetch=True, fetch_one=True)
        if last_fam:
            f.write(f"Last Family Entry: ID={last_fam[0]}, UID={last_fam[1]}, Name='{last_fam[2]}', Phone='{last_fam[3]}'\n")
            
            g_name = last_fam[2]
            g_phone = last_fam[3]
            
            if g_name and g_phone:
                clean_phone = re.sub(r'[\s\-\.\(\)\+]', '', str(g_phone))
                f.write(f"Cleaned Phone for search: '{clean_phone}'\n")
                
                # Try simple name match first
                name_match = execute_query("SELECT id, first_name, last_name, guardian_name, guardian_phone FROM applications WHERE LOWER(TRIM(guardian_name)) = LOWER(TRIM(%s))", (g_name,), fetch=True)
                f.write(f"Applications matching Name '{g_name}': {len(name_match) if name_match else 0}\n")
                if name_match:
                    for app in name_match:
                        f.write(f"  App ID {app[0]}: Name='{app[1]} {app[2]}', Guardian='{app[3]}', Phone='{app[4]}'\n")
                        # Check phone match manually logic
                        app_phone = app[4]
                        clean_app_phone = re.sub(r'[\s\-\.\(\)\+]', '', str(app_phone))
                        f.write(f"    Cleaned App Phone: '{clean_app_phone}', Match: {clean_app_phone == clean_phone}\n")

                # Try the full query used in dashboard
                full_query = """
                    SELECT id FROM applications
                    WHERE (
                        LOWER(TRIM(guardian_name)) = LOWER(TRIM(%s))
                        OR LOWER(TRIM(father_name)) = LOWER(TRIM(%s))
                        OR LOWER(TRIM(mother_name)) = LOWER(TRIM(%s))
                    )
                    AND REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(guardian_phone, ' ', ''), '-', ''), '(', ''), ')', ''), '.', ''), '+', '') = %s
                """
                full_match = execute_query(full_query, (g_name, g_name, g_name, clean_phone), fetch=True)
                f.write(f"Full Dashboard Query Matches: {len(full_match) if full_match else 0}\n")
        else:
            f.write("No family records found.\n")

if __name__ == "__main__":
    debug()
