# Code Examples: Database & Login Fix Implementation

## 1. AuthService - Core Authentication Logic

### File: `app/services/auth_service.py`

```python
from app.services.auth_service import auth_service

# Example 1: Authenticate a user
user = auth_service.authenticate_user("admin@omnifair.com", "admin123")
if user:
    print(f"User {user['email']} authenticated successfully")
    print(f"Is admin: {auth_service.is_superuser(user)}")
    print(f"Is active: {auth_service.is_active(user)}")

# Example 2: Create a new user
new_user = auth_service.create_user(
    email="newdriver@omnifair.ai",
    password="securepass123",
    role="driver",
    is_superuser=False
)
if new_user:
    print(f"User created with ID: {new_user['id']}")

# Example 3: Get user by ID
user = auth_service.get_user_by_id(1)
if user:
    print(f"User: {user['email']}, Role: {user['role']}")

# Example 4: Update user
success = auth_service.update_user(1, password="newpassword123", is_active=True)
print(f"User updated: {success}")
```

---

## 2. Login Endpoint - Usage Flow

### File: `app/api/v1/endpoints/auth.py`

```python
from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.core.security import create_access_token

# Example: Login endpoint implementation
@router.post("/login", response_model=schemas.Token)
def login_access_token(
    form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """
    OAuth2 compatible token login
    """
    # 1. Authenticate user with AuthService
    user = auth_service.authenticate_user(
        email=form_data.username,  # email used as username
        password=form_data.password
    )
    
    # 2. Validate user exists and is active
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect credentials")
    
    if not auth_service.is_active(user):
        raise HTTPException(status_code=400, detail="User inactive")
    
    # 3. Generate JWT token
    from datetime import timedelta
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token = security.create_access_token(
        user.get("id"),  # Supabase returns dict, not ORM object
        expires_delta=access_token_expires
    )
    
    # 4. Return token to client
    return {
        "access_token": token,
        "token_type": "bearer",
    }
```

### Frontend Usage
```typescript
// frontend/src/pages/login.tsx
const response = await authAPI.login("admin@omnifair.com", "admin123");
const token = response.data.access_token;

// Token stored automatically by auth store
localStorage.setItem("omnifair-auth", JSON.stringify({
  state: { token: token }
}));
```

---

## 3. Dependency Injection - Current User Extraction

### File: `app/api/deps.py`

```python
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.services.auth_service import auth_service

# Example: Get current user from JWT token
@app.get("/api/v1/protected-endpoint")
def protected_endpoint(
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Any:
    """
    This endpoint requires valid JWT token
    
    Usage:
    curl -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/protected-endpoint
    """
    # current_user is now a dict with: id, email, role, is_active, is_superuser
    return {
        "message": f"Hello, {current_user['email']}",
        "role": current_user['role'],
        "is_admin": current_user['is_superuser']
    }

# Example: Get current superuser
@app.delete("/api/v1/admin-endpoint")
def admin_endpoint(
    current_user: Dict[str, Any] = Depends(get_current_active_superuser)
) -> Any:
    """
    This endpoint requires admin role
    """
    return {
        "message": f"Admin {current_user['email']} accessing endpoint"
    }
```

---

## 4. Database Initialization

### File: `app/db/init_db.py`

```python
from app.db.init_db import init_db
from app.services.auth_service import auth_service

# Called automatically on app startup
def init_db() -> None:
    """
    Initialize database - called from app.main startup event
    """
    try:
        # 1. Verify Supabase is configured
        supabase = SupabaseClient()
        print("✓ Supabase client initialized")
        
        # 2. Check if admin user exists
        admin_email = settings.FIRST_SUPERUSER  # "admin@omnifair.com"
        existing_user = auth_service.get_user_by_email(admin_email)
        
        if not existing_user:
            # 3. Create admin user if it doesn't exist
            print(f"Creating superuser: {admin_email}")
            user = auth_service.create_user(
                email=admin_email,
                password=settings.FIRST_SUPERUSER_PASSWORD,  # "admin123"
                role="admin",
                is_superuser=True
            )
            
            if user:
                print(f"✓ Superuser created: ID {user.get('id')}")
            else:
                print("✗ Failed to create superuser")
        else:
            print(f"✓ Superuser already exists")
            
    except Exception as e:
        print(f"Database initialization warning: {e}")
        # App continues even if init fails
```

---

## 5. User Endpoints - From ORM to Supabase

### File: `app/api/v1/endpoints/users.py`

```python
# BEFORE: Using SQLAlchemy ORM
@router.get("/", response_model=List[schemas.User])
def read_users(
    db: Session = Depends(deps.get_db),  # ❌ This fails
    skip: int = 0,
    limit: int = 100,
    current_user: user_model.User = Depends(deps.get_current_active_superuser),
) -> Any:
    users = crud.user.get_multi(db, skip=skip, limit=limit)  # ❌ ORM query
    return users

# AFTER: Using Supabase
@router.get("/", response_model=List[schemas.User])
def read_users(
    skip: int = 0,
    limit: int = 100,
    current_user: Dict[str, Any] = Depends(deps.get_current_active_superuser),
) -> Any:
    """Retrieve users (requires superuser role)."""
    try:
        supabase = SupabaseClient()
        response = supabase.client.table("user").select("*").execute()
        
        users_data = response.data[skip:skip+limit] if response.data else []
        return [schemas.User(**user) for user in users_data]
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to retrieve users")
```

---

## 6. Error Handling Examples

```python
# Example 1: Authentication failure
try:
    user = auth_service.authenticate_user("wrong@email.com", "wrongpass")
    if not user:
        # Handle failed authentication
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )
except Exception as e:
    # Handle unexpected errors
    print(f"Auth error: {e}")
    raise HTTPException(
        status_code=500,
        detail="Authentication service unavailable"
    )

# Example 2: Authorization failure
current_user = get_current_user()  # Gets user from JWT
if not auth_service.is_superuser(current_user):
    # User doesn't have permission
    raise HTTPException(
        status_code=403,
        detail="Admin access required"
    )

# Example 3: User not found
user = auth_service.get_user_by_id(user_id)
if not user:
    raise HTTPException(
        status_code=404,
        detail=f"User {user_id} not found"
    )
```

---

## 7. API Testing Examples

### Test Login (cURL)
```bash
# Test successful login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@omnifair.com&password=admin123"

# Expected response:
# {
#   "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
#   "token_type": "bearer"
# }

# Test failed login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@omnifair.com&password=wrongpass"

# Expected response:
# {"detail":"Incorrect email or password"}
```

### Test Protected Endpoint
```bash
# 1. First, get a token
TOKEN=$(curl -s -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@omnifair.com&password=admin123" | jq -r '.access_token')

# 2. Use token to access protected endpoint
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer $TOKEN"

# Expected response:
# {
#   "id": 1,
#   "email": "admin@omnifair.com",
#   "is_active": true,
#   "is_superuser": true,
#   "role": "admin"
# }
```

### Test Admin Endpoint
```bash
# Only superusers can access this
curl -X POST "http://localhost:8000/api/v1/users" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@omnifair.ai",
    "password": "temppass123",
    "role": "driver"
  }'
```

---

## 8. Frontend Integration Example

```typescript
// frontend/src/pages/login.tsx
import { authAPI } from '@/lib/api'
import { useAuthStore } from '@/store/auth'

export function LoginPage() {
  const { setToken } = useAuthStore()
  
  const handleLogin = async (email: string, password: string) => {
    try {
      // 1. Call backend login endpoint
      const response = await authAPI.login(email, password)
      
      // 2. Extract token
      const { access_token } = response.data
      
      // 3. Store token in auth store (uses localStorage)
      setToken(access_token)
      
      // 4. Token is automatically included in all future requests
      // thanks to axios interceptor in api.ts
      
      // 5. Redirect to dashboard
      window.location.href = '/dashboard'
      
    } catch (error) {
      console.error('Login failed:', error.response?.data?.detail)
    }
  }
  
  return (
    <form onSubmit={(e) => {
      e.preventDefault()
      const email = e.target.email.value
      const password = e.target.password.value
      handleLogin(email, password)
    }}>
      <input type="email" name="email" placeholder="Email" required />
      <input type="password" name="password" placeholder="Password" required />
      <button type="submit">Sign In</button>
    </form>
  )
}
```

---

## 9. Debugging Checklist

```python
# Check if Supabase is configured
from app.core.config import settings
print(f"Supabase URL: {settings.SUPABASE_URL}")
print(f"Supabase Key: {settings.SUPABASE_KEY[:20]}...")

# Verify Supabase connection
from app.db.supabase_client import SupabaseClient
try:
    supabase = SupabaseClient()
    print("✓ Supabase connected")
except Exception as e:
    print(f"✗ Supabase connection failed: {e}")

# Check if admin user exists
from app.services.auth_service import auth_service
user = auth_service.get_user_by_email("admin@omnifair.com")
print(f"Admin user exists: {user is not None}")

# Test authentication
user = auth_service.authenticate_user("admin@omnifair.com", "admin123")
print(f"Authentication works: {user is not None}")

# Test token generation
from app.core.security import create_access_token
token = create_access_token(1)
print(f"Token generated: {token[:50]}...")
```

---

## 10. Migration from Old to New System

```python
# If you have users in old local database and want to migrate to Supabase:

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app import crud
from app.services.auth_service import auth_service

def migrate_users_to_supabase():
    """Migrate users from old SQLAlchemy ORM to Supabase"""
    db = SessionLocal()
    
    try:
        # 1. Get all users from old database
        old_users = crud.user.get_multi(db, skip=0, limit=1000)
        
        # 2. Recreate in Supabase
        for old_user in old_users:
            new_user = auth_service.create_user(
                email=old_user.email,
                password=old_user.hashed_password,  # Note: already hashed
                role=old_user.role,
                is_superuser=old_user.is_superuser
            )
            print(f"Migrated user: {old_user.email}")
            
    finally:
        db.close()
    
    print("✓ Migration complete")

# Run migration
migrate_users_to_supabase()
```

---

## 📚 Key Takeaways

1. **AuthService** is the new authentication layer
2. **Never use ORM directly** for auth-related code
3. **Supabase returns dictionaries**, not ORM objects
4. **JWT tokens** are generated and validated consistently
5. **Dependency injection** works with dict-based auth

---

**Last Updated:** February 4, 2026  
**Version:** OmniFair AI v1.0.0
