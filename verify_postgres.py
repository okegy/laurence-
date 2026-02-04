"""Verify PostgreSQL connection and create database if needed"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def verify_and_create_db():
    try:
        # Connect to default postgres database
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="omnifair",
            password="omnifair_password",
            database="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if omnifair database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'omnifair'")
        exists = cursor.fetchone()
        
        if not exists:
            print("Creating 'omnifair' database...")
            cursor.execute("CREATE DATABASE omnifair")
            print("✓ Database 'omnifair' created successfully")
        else:
            print("✓ Database 'omnifair' already exists")
        
        cursor.close()
        conn.close()
        
        # Test connection to omnifair database
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="omnifair",
            password="omnifair_password",
            database="omnifair"
        )
        print("✓ Successfully connected to 'omnifair' database")
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"✗ PostgreSQL error: {e}")
        return False

if __name__ == "__main__":
    success = verify_and_create_db()
    exit(0 if success else 1)
