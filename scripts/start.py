#!/usr/bin/env python3
"""
Startup script for OmniFair AI backend
"""
import sys
from pathlib import Path
import subprocess
import os

# Add the project root to the Python path
sys.path.append(str(Path(__file__).resolve().parents[1]))

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(e.stderr)
        return False

def main():
    """Main startup function"""
    print("🚀 Starting OmniFair AI Backend Setup")
    
    # Check if we're in Docker or local environment
    if os.getenv('POSTGRES_SERVER') == 'db':
        print("📦 Running in Docker environment")
        db_ready = True
    else:
        print("💻 Running in local environment")
        print("⚠️  Make sure PostgreSQL and Redis are running locally")
        db_ready = True
    
    if db_ready:
        # Run database migrations
        if run_command("alembic upgrade head", "Running database migrations"):
            # Seed the database
            if run_command("python scripts/seed_data.py", "Seeding database with test data"):
                print("\n🎉 Backend setup completed successfully!")
                print("\n📋 Next steps:")
                print("1. The API server should be running on http://localhost:8000")
                print("2. Visit http://localhost:8000/docs for API documentation")
                print("3. Use these test credentials:")
                print("   - Admin: admin@omnifair.com / admin123")
                print("   - Dispatcher: dispatcher@omnifair.com / dispatcher123")
                print("   - Driver: driver1@omnifair.com / driver123")
            else:
                print("❌ Database seeding failed")
        else:
            print("❌ Database migration failed")
    else:
        print("❌ Database not ready")

if __name__ == "__main__":
    main()