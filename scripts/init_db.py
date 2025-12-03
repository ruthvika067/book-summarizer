# scripts/init_sqlite.py
import sys
import os
# Add parent folder to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.database import init_db



if __name__ == "__main__":
    print("Initializing SQLite database and creating tables/indexes...")
    init_db()
    print("Initialization complete.")
