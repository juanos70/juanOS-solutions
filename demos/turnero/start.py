import os
import sys

# Force delete database
db_path = 'turnero.db'
if os.path.exists(db_path):
    try:
        os.remove(db_path)
        print(f"✓ Removed old database")
    except PermissionError:
        print(f"✗ Database is locked. Please close all browser tabs and try again.")
        sys.exit(1)

# Now start the server
print("✓ Starting server with fresh database...")
os.system('python server.py')
