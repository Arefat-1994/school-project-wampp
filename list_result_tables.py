
from utils import execute_query
res = execute_query("SHOW TABLES LIKE 'result_%'", fetch=True)
with open("tables_found.txt", "w") as f:
    for r in res:
        f.write(r[0] + "\n")
