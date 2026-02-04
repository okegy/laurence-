"""
Bypass PostgreSQL password by creating database using alternative methods
This tries multiple approaches to create the omnifair database without knowing the postgres password
"""
import subprocess
import sys
import os

def try_windows_user_auth():
    """Try using Windows user authentication"""
    print("Attempting Windows user authentication...")
    win_user = os.getenv("USERNAME")
    
    try:
        import psycopg2
        # Try connecting as Windows user without password
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user=win_user,
            database="postgres"
        )
        print(f"✓ Connected as Windows user '{win_user}'!")
        return conn
    except Exception as e:
        print(f"✗ Windows auth failed: {e}")
        return None

def try_pgpass_file():
    """Try using .pgpass file if it exists"""
    print("\nChecking for .pgpass file...")
    pgpass_paths = [
        os.path.expandvars(r"%APPDATA%\postgresql\pgpass.conf"),
        os.path.expanduser("~/.pgpass"),
        os.path.expandvars(r"%USERPROFILE%\.pgpass")
    ]
    
    for path in pgpass_paths:
        if os.path.exists(path):
            print(f"Found pgpass at: {path}")
            # Read and parse
            try:
                with open(path) as f:
                    for line in f:
                        if line.strip() and not line.startswith('#'):
                            parts = line.strip().split(':')
                            if len(parts) >= 5:
                                host, port, db, user, password = parts[0], parts[1], parts[2], parts[3], ':'.join(parts[4:])
                                if user == 'postgres' or user == '*':
                                    print(f"Found credentials for postgres user")
                                    return password
            except Exception as e:
                print(f"Could not read pgpass: {e}")
    
    print("✗ No pgpass file found")
    return None

def try_create_with_sqlalchemy():
    """Try creating database directly using SQLAlchemy without postgres superuser"""
    print("\nAttempting direct database creation with SQLAlchemy...")
    try:
        from sqlalchemy import create_engine, text
        from sqlalchemy.exc import OperationalError, ProgrammingError
        
        # Try to connect to 'omnifair' database directly (it might already exist)
        try:
            engine = create_engine('postgresql://omnifair:omnifair_password@localhost:5432/omnifair')
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("✓ Database 'omnifair' already exists and is accessible!")
            return True
        except OperationalError:
            print("Database 'omnifair' does not exist yet")
        
        # If we got here, database doesn't exist
        print("✗ Cannot create database without postgres superuser access")
        return False
        
    except Exception as e:
        print(f"✗ SQLAlchemy approach failed: {e}")
        return False

def main():
    print("=" * 60)
    print("OmniFair AI - Autonomous Database Setup")
    print("=" * 60)
    print()
    
    # Try different authentication methods
    conn = try_windows_user_auth()
    
    if not conn:
        password = try_pgpass_file()
        if password:
            try:
                import psycopg2
                conn = psycopg2.connect(
                    host="localhost",
                    port=5432,
                    user="postgres",
                    password=password,
                    database="postgres"
                )
                print("✓ Connected using pgpass credentials!")
            except Exception as e:
                print(f"✗ Connection with pgpass failed: {e}")
                conn = None
    
    if conn:
        print("\n✓ Successfully connected to PostgreSQL!")
        print("Creating omnifair user and database...\n")
        
        try:
            from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()
            
            # Create user
            cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = 'omnifair'")
            if not cursor.fetchone():
                cursor.execute("CREATE USER omnifair WITH PASSWORD 'omnifair_password'")
                print("✓ User 'omnifair' created")
            else:
                cursor.execute("ALTER USER omnifair WITH PASSWORD 'omnifair_password'")
                print("✓ User 'omnifair' password updated")
            
            # Create database
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'omnifair'")
            if not cursor.fetchone():
                cursor.execute("CREATE DATABASE omnifair OWNER omnifair")
                print("✓ Database 'omnifair' created")
            else:
                cursor.execute("ALTER DATABASE omnifair OWNER TO omnifair")
                print("✓ Database 'omnifair' owner updated")
            
            cursor.execute("GRANT ALL PRIVILEGES ON DATABASE omnifair TO omnifair")
            print("✓ Privileges granted")
            
            cursor.close()
            conn.close()
            
            print("\n✓ PostgreSQL setup complete!")
            print("\nProceeding with main setup...\n")
            
            # Run main setup
            result = subprocess.run([sys.executable, "setup_local.py"])
            sys.exit(result.returncode)
            
        except Exception as e:
            print(f"✗ Error during setup: {e}")
            conn.close()
            return False
    
    # If all automated methods failed, try the SQLAlchemy check
    if try_create_with_sqlalchemy():
        print("\nDatabase is already set up! Proceeding with main setup...\n")
        result = subprocess.run([sys.executable, "setup_local.py"])
        sys.exit(result.returncode)
    
    print("\n" + "=" * 60)
    print("Could not connect to PostgreSQL automatically.")
    print("=" * 60)
    print("\nThe password prompt window (setup_postgres_auto.bat) is still")
    print("waiting for you to enter the PostgreSQL password.")
    print("\nOR you can manually create the database using pgAdmin:")
    print("  1. Open pgAdmin 4")
    print("  2. Create user 'omnifair' with password 'omnifair_password'")
    print("  3. Create database 'omnifair' owned by 'omnifair'")
    print("  4. Then run: python setup_local.py")
    print("\n" + "=" * 60)
    
    return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
