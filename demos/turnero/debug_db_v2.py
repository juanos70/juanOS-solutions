import sqlite3
import os

db_path = 'dist_final/turnero.db'
conn = sqlite3.connect(db_path)
cur = conn.cursor()

def print_result(title, query):
    print(f"\n=== {title} ===")
    try:
        cur.execute(query)
        # Get column names
        cols = [description[0] for description in cur.description]
        print(cols)
        rows = cur.fetchall()
        for row in rows:
            print(row)
    except Exception as e:
        print(f"Error: {e}")

print_result("UNITIES", "SELECT * FROM unit")
print_result("SERVICES", "SELECT * FROM service")
print_result("COUNTERS", "SELECT * FROM counter")
print_result("COUNTER_SERVICES", "SELECT * FROM counter_services")
print_result("TICKETS WAITING", "SELECT id, code, unit_id, service_id, counter_id, status FROM ticket WHERE status='waiting'")

conn.close()
