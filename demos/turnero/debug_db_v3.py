import sqlite3
import os

db_path = 'dist_final/turnero.db'
conn = sqlite3.connect(db_path)
cur = conn.cursor()

def print_result(title, query):
    print(f"\n=== {title} ===")
    try:
        cur.execute(query)
        cols = [description[0] for description in cur.description]
        print(cols)
        rows = cur.fetchall()
        for row in rows:
            print(row)
    except Exception as e:
        print(f"Error: {e}")

print_result("FULL TICKETS", "SELECT * FROM ticket")
print_result("PRIORITIES", "SELECT * FROM priority")

conn.close()
