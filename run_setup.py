"""
Pragmatic PostgreSQL Setup
Uses environment variable or attempts common passwords
Then proceeds with setup_local.py
"""
import os
import sys
import subprocess

def check_postgres_ready():
    """Check if omnifair database is ready"""
    try:
        import psycopg2
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="omnifair",
            password="omnifair_password",
            database="omnifair"
        )
        conn.close()
        print("✓ Database 'omnifair' is ready!")
        return True
    except Exception as e:
        print(f"✗ Database not ready: {e}")
        return False

def main():
    print("=" * 60)
    print("OmniFair AI - Pragmatic Setup")
    print("=" * 60)
    print()
    
    # Check if database is already setup
    if check_postgres_ready():
        print("\nPostgreSQL is configured. Proceeding with main setup...")
        print()
        
        # Run main setup
        result = subprocess.run([sys.executable, "setup_local.py"])
        sys.exit(result.returncode)
    
    print()
    print("The 'omnifair' database needs to be created first.")
    print()
    print("Please use ONE of these methods:")
    print()
    print("METHOD 1 - GUI Tool (Easiest):")
    print("  Run: python setup_pg_gui.py")
    print("  Enter your PostgreSQL password")
    print()
    print("METHOD 2 - Using pgAdmin:")
    print("  1. Open pgAdmin 4")
    print("  2. Create user 'omnifair' with password 'omnifair_password'")
    print("  3. Create database 'omnifair' owned by 'omnifair'")
    print()
    print("METHOD 3 - Using psql command:")
    print("  psql -U postgres -c \"CREATE USER omnifair WITH PASSWORD 'omnifair_password';\"")
    print("  psql -U postgres -c \"CREATE DATABASE omnifair OWNER omnifair;\"")
    print()
    print("After creating the database, run this script again:")
    print("  python run_setup.py")
    print()
    print("=" * 60)

if __name__ == "__main__":
    main()
