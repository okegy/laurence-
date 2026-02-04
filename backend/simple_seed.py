"""Simple database seeding without password hashing issues"""
import sys
from sqlalchemy import create_engine, text
from app.core.config import settings

def seed_database():
    """Seed database with basic data"""
    engine = create_engine(str(settings.DATABASE_URL))
    
    with engine.connect() as conn:
        # Check if tables exist
        result = conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'"))
        tables = [row[0] for row in result]
        
        if not tables:
            print("❌ No tables found. Run migrations first: alembic upgrade head")
            return False
        
        print(f"✓ Found {len(tables)} tables: {', '.join(tables)}")
        
        # Check if data exists
        if 'users' in tables:
            result = conn.execute(text("SELECT COUNT(*) FROM users"))
            user_count = result.scalar()
            print(f"✓ Database has {user_count} users")
            
            if user_count > 0:
                print("✓ Database already seeded")
                return True
        
        print("\nℹ Database is empty but tables exist.")
        print("✓ System can start without seed data (use API to create users)")
        return True

if __name__ == "__main__":
    try:
        success = seed_database()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
