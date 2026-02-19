import os
import sys

# Delete old database
db_file = 'turnero.db'
if os.path.exists(db_file):
    try:
        os.remove(db_file)
        print(f"✓ Deleted old database: {db_file}")
    except Exception as e:
        print(f"✗ Error deleting database: {e}")
        print("Please close any programs using the database and try again.")
        sys.exit(1)

# Import and recreate
from server import app, db

with app.app_context():
    db.create_all()
    print("✓ Database recreated successfully with new schema")
    print("\nNew columns added:")
    print("  - service (service type)")
    print("  - counter_id (room/counter assignment)")
    print("  - completed_at (completion timestamp)")
    
print("\n✓ Migration complete! You can now run: python server.py")
