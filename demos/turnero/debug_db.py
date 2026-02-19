import sqlite3
import os

db_path = 'dist_final/turnero.db'
if not os.path.exists(db_path):
    print(f"Error: {db_path} not found")
    exit(1)

conn = sqlite3.connect(db_path)
cur = conn.cursor()

def dump_table(table_name):
    try:
        cur.execute(f"SELECT * FROM {table_name}")
        rows = cur.fetchall()
        print(f"\n--- {table_name} ---")
        for row in rows:
            print(row)
    except Exception as e:
        print(f"\n--- {table_name} (Error: {e}) ---")

cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [t[0] for t in cur.fetchall()]
print(f"Tables: {tables}")

for table in tables:
    dump_table(table)

conn.close()
