"""Try Windows trust authentication for PostgreSQL"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os

def try_trust_auth():
    print("=== Attempting Windows Trust Authentication ===\n")
    
    # Get Windows username
    win_user = os.getenv("USERNAME")
    print(f"Current Windows user: {win_user}")
    
    # Try connecting without password (trust/peer authentication)
    try:
        print(f"\nAttempting connection with Windows user '{win_user}'...")
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user=win_user,
            database="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        print("✓ Connected successfully with trust authentication!\n")
        
        # Check if omnifair user exists
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = 'omnifair'")
        user_exists = cursor.fetchone()
        
        if not user_exists:
            print("Creating user 'omnifair'...")
            cursor.execute("CREATE USER omnifair WITH PASSWORD 'omnifair_password'")
            print("✓ User 'omnifair' created")
        else:
            print("✓ User 'omnifair' already exists")
            print("  Updating password...")
            cursor.execute("ALTER USER omnifair WITH PASSWORD 'omnifair_password'")
            print("✓ Password updated")
        
        # Check if omnifair database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'omnifair'")
        db_exists = cursor.fetchone()
        
        if not db_exists:
            print("\nCreating database 'omnifair'...")
            cursor.execute("CREATE DATABASE omnifair OWNER omnifair")
            print("✓ Database 'omnifair' created")
        else:
            print("\n✓ Database 'omnifair' already exists")
            cursor.execute("ALTER DATABASE omnifair OWNER TO omnifair")
            print("✓ Owner set to 'omnifair'")
        
        # Grant privileges
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE omnifair TO omnifair")
        print("✓ Privileges granted")
        
        cursor.close()
        conn.close()
        
        # Test connection with omnifair user
        print("\nTesting connection with omnifair user...")
        test_conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="omnifair",
            password="omnifair_password",
            database="omnifair"
        )
        print("✓ Successfully connected as 'omnifair' user")
        test_conn.close()
        
        print("\n=== PostgreSQL setup complete! ===")
        return True
        
    except Exception as e:
        print(f"✗ Trust authentication failed: {e}\n")
        
        # Try with 'postgres' user and trust
        print("Trying default 'postgres' user with trust authentication...")
        try:
            conn = psycopg2.connect(
                host="localhost",
                port=5432,
                user="postgres",
                database="postgres"
            )
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()
            
            print("✓ Connected as 'postgres' with trust!\n")
            
            # Setup omnifair user and database
            cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = 'omnifair'")
            if not cursor.fetchone():
                cursor.execute("CREATE USER omnifair WITH PASSWORD 'omnifair_password'")
                print("✓ User 'omnifair' created")
            else:
                cursor.execute("ALTER USER omnifair WITH PASSWORD 'omnifair_password'")
                print("✓ User password updated")
            
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'omnifair'")
            if not cursor.fetchone():
                cursor.execute("CREATE DATABASE omnifair OWNER omnifair")
                print("✓ Database 'omnifair' created")
            else:
                cursor.execute("ALTER DATABASE omnifair OWNER TO omnifair")
                print("✓ Database owner updated")
            
            cursor.execute("GRANT ALL PRIVILEGES ON DATABASE omnifair TO omnifair")
            
            cursor.close()
            conn.close()
            
            # Test omnifair connection
            test_conn = psycopg2.connect(
                host="localhost",
                user="omnifair",
                password="omnifair_password",
                database="omnifair"
            )
            print("✓ Omnifair user connection successful")
            test_conn.close()
            
            print("\n=== PostgreSQL setup complete! ===")
            return True
            
        except Exception as e2:
            print(f"✗ Also failed: {e2}\n")
            print("Unable to connect to PostgreSQL automatically.")
            print("Options:")
            print("  1. Find your PostgreSQL password and run setup_postgres.py")
            print("  2. Modify pg_hba.conf to allow trust authentication")
            print("  3. Use pgAdmin to manually create user 'omnifair' and database 'omnifair'")
            return False

if __name__ == "__main__":
    success = try_trust_auth()
    exit(0 if success else 1)
