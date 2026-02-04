"""Auto-setup PostgreSQL for OmniFair - tries common configurations"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def try_setup_postgres():
    # Common PostgreSQL default configurations to try
    configs = [
        {"user": "postgres", "password": "postgres"},
        {"user": "postgres", "password": "password"},
        {"user": "postgres", "password": "admin"},
        {"user": "postgres", "password": ""},
        {"user": "postgres", "password": "root"},
    ]
    
    print("=== Auto PostgreSQL Setup for OmniFair ===\n")
    
    for i, config in enumerate(configs, 1):
        try:
            print(f"Attempt {i}/{len(configs)}: Trying user='{config['user']}' with password={'(empty)' if not config['password'] else '(hidden)'}...")
            
            # Try to connect
            conn = psycopg2.connect(
                host="localhost",
                port=5432,
                user=config["user"],
                password=config["password"],
                database="postgres"
            )
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()
            
            print(f"✓ Connected successfully!\n")
            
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
            
        except psycopg2.OperationalError as e:
            if "password authentication failed" in str(e) or "no password supplied" in str(e):
                print(f"✗ Authentication failed\n")
                continue
            else:
                print(f"✗ Connection error: {e}\n")
                continue
        except Exception as e:
            print(f"✗ Error: {e}\n")
            continue
    
    print("✗ Could not connect with any common credentials.")
    print("\nPlease manually create the PostgreSQL user and database:")
    print("  1. Connect to PostgreSQL as superuser (postgres)")
    print("  2. Run: CREATE USER omnifair WITH PASSWORD 'omnifair_password';")
    print("  3. Run: CREATE DATABASE omnifair OWNER omnifair;")
    print("  4. Run: GRANT ALL PRIVILEGES ON DATABASE omnifair TO omnifair;")
    return False

if __name__ == "__main__":
    success = try_setup_postgres()
    exit(0 if success else 1)
