import sys
sys.path.insert(0, '.')

try:
    print("Testing imports...")
    from app.core.config import settings
    print("✅ Config import successful")
    
    from app.db.supabase_client import get_db_client
    print("✅ Supabase client import successful")
    
    from app.services.external_apis import ExternalAPIService
    print("✅ External APIs import successful")
    
    print("All imports successful!")
except Exception as e:
    print(f"❌ Import error: {e}")
    import traceback
    traceback.print_exc()