import sqlite3
import os

db_path = 'dist_final/turnero.db'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    # Check if priority table has records
    cur.execute("SELECT COUNT(*) FROM priority WHERE name='Normal'")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO priority (name, weight, color) VALUES ('Normal', 1, '#64748b')")
        print("✓ Inserted Normal priority")
    
    # Get the ID of Normal priority
    cur.execute("SELECT id FROM priority WHERE name='Normal'")
    normal_id = cur.fetchone()[0]
    
    # Update tickets
    cur.execute(f"UPDATE ticket SET priority_id = {normal_id} WHERE priority_id IS NULL")
    print(f"✓ Updated tickets with priority_id={normal_id}")
    
    conn.commit()
    conn.close()
    print("✓ DB Patch complete")
else:
    print("DB not found")
