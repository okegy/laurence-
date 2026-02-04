from app.core.config import settings
from app.services.auth_service import auth_service
from app.db.supabase_client import SupabaseClient

def init_db() -> None:
    """
    Initialize database with default superuser.
    Database schema should be created in Supabase beforehand.
    """
    try:
        # Check if Supabase is configured
        try:
            supabase = SupabaseClient()
        except ValueError as e:
            print(f"Supabase not configured: {e}")
            print("Skipping database initialization")
            return
        
        # Create first superuser if it doesn't exist
        existing_user = auth_service.get_user_by_email(settings.FIRST_SUPERUSER)
        if not existing_user:
            print(f"Creating superuser: {settings.FIRST_SUPERUSER}")
            # Use a truncated password (bcrypt has 72-byte limit)
            password = settings.FIRST_SUPERUSER_PASSWORD[:72] if len(settings.FIRST_SUPERUSER_PASSWORD) > 72 else settings.FIRST_SUPERUSER_PASSWORD
            user = auth_service.create_user(
                email=settings.FIRST_SUPERUSER,
                password=password,
                role="admin",
                is_superuser=True
            )
            if user:
                print(f"Superuser created successfully: {user.get('email')}")
            else:
                print("Failed to create superuser")
        else:
            print(f"Superuser already exists: {settings.FIRST_SUPERUSER}")
    
    except Exception as e:
        print(f"Database initialization error: {e}")
        print("Continuing without database initialization...")