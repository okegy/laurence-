"""Setup PostgreSQL for OmniFair - create user and database"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import getpass

def setup_postgres():
    print("=== PostgreSQL Setup for OmniFair ===")
    print()
    print("Enter your PostgreSQL superuser credentials:")
    pg_user = input("Username (default: postgres): ").strip() or "postgres"
    pg_pass = getpass.getpass("Password: ")
    
    try:
        # Connect as superuser
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user=pg_user,
            password=pg_pass,
            database="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if omnifair user exists
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = 'omnifair'")
        user_exists = cursor.fetchone()
        
        if not user_exists:
            print("\nCreating user 'omnifair'...")
            cursor.execute("CREATE USER omnifair WITH PASSWORD 'omnifair_password'")
            print("✓ User 'omnifair' created")
        else:
            print("\n✓ User 'omnifair' already exists")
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
        print(f"\n✗ Error: {e}")
        return False

if __name__ == "__main__":
    success = setup_postgres()
    exit(0 if success else 1)
