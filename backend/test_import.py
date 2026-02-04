"""Test if app can be imported"""
import sys
print(f"Python: {sys.executable}")
print(f"Version: {sys.version}")

try:
    print("\n1. Testing email_validator...")
    import email_validator
    print(f"[OK] email_validator version: {email_validator.__version__}")
except Exception as e:
    print(f"[FAIL] email_validator error: {e}")

try:
    print("\n2. Testing pydantic...")
    import pydantic
    print(f"[OK] pydantic version: {pydantic.__version__}")
except Exception as e:
    print(f"[FAIL] pydantic error: {e}")

try:
    print("\n3. Testing app.main...")
    from app.main import app
    print(f"[OK] app imported successfully")
    print(f"[OK] App title: {app.title}")
except Exception as e:
    print(f"[FAIL] app import error: {e}")
    import traceback
    traceback.print_exc()
