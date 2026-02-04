#!/usr/bin/env python3
"""
OmniFair AI - Supabase Setup and Integration Script
This script automates the complete setup of Supabase for the OmniFair AI system
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def print_step(step_num, description):
    """Print formatted step"""
    print(f"\n📝 Step {step_num}: {description}")

def print_success(message):
    """Print success message"""
    print(f"✅ {message}")

def print_warning(message):
    """Print warning message"""
    print(f"⚠️  {message}")

def print_error(message):
    """Print error message"""
    print(f"❌ {message}")

def run_command(command, cwd=None, capture_output=False):
    """Run shell command"""
    try:
        if capture_output:
            result = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True)
            return result.returncode == 0, result.stdout, result.stderr
        else:
            result = subprocess.run(command, shell=True, cwd=cwd)
            return result.returncode == 0, "", ""
    except Exception as e:
        return False, "", str(e)

def check_python_version():
    """Check if Python version is compatible"""
    print_step(1, "Checking Python version")
    
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print_success(f"Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print_error(f"Python 3.8+ required, found {version.major}.{version.minor}")
        return False

def install_dependencies():
    """Install required dependencies"""
    print_step(2, "Installing dependencies")
    
    # Install Supabase and ML dependencies
    success, stdout, stderr = run_command("pip install -r requirements-supabase.txt", capture_output=True)
    
    if success:
        print_success("Dependencies installed successfully")
        return True
    else:
        print_error(f"Failed to install dependencies: {stderr}")
        return False

def setup_environment():
    """Setup environment variables"""
    print_step(3, "Setting up environment variables")
    
    env_file = ".env"
    
    # Check if .env exists
    if os.path.exists(env_file):
        print_warning(".env file already exists, backing up...")
        backup_name = f".env.backup.{int(time.time())}"
        os.rename(env_file, backup_name)
        print_success(f"Backed up to {backup_name}")
    
    # Create new .env file with Supabase template
    env_content = """# Supabase Configuration
SUPABASE_URL=your_supabase_project_url_here
SUPABASE_KEY=your_supabase_anon_key_here
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key_here

# For local Supabase development (uncomment when ready):
# SUPABASE_URL=http://localhost:54321
# SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0

# JWT Configuration
SECRET_KEY=your_jwt_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API Keys (optional integrations)
HERE_API_KEY=your_here_api_key_here
OPENWEATHER_API_KEY=your_openweather_api_key_here

# Application Settings
DEBUG=True
LOG_LEVEL=INFO
"""
    
    try:
        with open(env_file, 'w') as f:
            f.write(env_content)
        print_success(f"Environment file created: {env_file}")
        print_warning("Remember to update the Supabase credentials in .env file!")
        return True
    except Exception as e:
        print_error(f"Failed to create .env file: {e}")
        return False

def test_supabase_connection():
    """Test Supabase connection"""
    print_step(4, "Testing Supabase connection")
    
    # Add current directory to Python path
    sys.path.insert(0, str(Path(__file__).parent))
    
    try:
        from app.db.supabase_client import init_supabase
        success = init_supabase()
        if success:
            print_success("Supabase connection test passed!")
            return True
        else:
            print_warning("Supabase connection test failed - this is expected if credentials aren't configured yet")
            return True  # Continue with setup
    except ImportError as e:
        print_warning(f"Could not import Supabase client: {e}")
        print_warning("This is normal if dependencies aren't installed yet")
        return True
    except Exception as e:
        print_error(f"Unexpected error testing Supabase: {e}")
        return False

def create_ml_directories():
    """Create ML model directories"""
    print_step(5, "Creating ML directories")
    
    directories = [
        "ml_models",
        "ml_data",
        "ml_logs",
        "supabase/migrations"
    ]
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print_success(f"Created directory: {directory}")
        except Exception as e:
            print_error(f"Failed to create directory {directory}: {e}")
            return False
    
    return True

def run_database_migration():
    """Guide user through database migration"""
    print_step(6, "Database Migration Setup")
    
    print("\n📋 To complete the Supabase setup:")
    print("1. Go to https://supabase.com and create a new project")
    print("2. Once your project is ready, go to the SQL Editor")
    print("3. Copy the contents of 'supabase/migrations/001_initial_schema.sql'")
    print("4. Paste and run it in the Supabase SQL Editor")
    print("5. Update your .env file with the Supabase credentials")
    
    print("\n🔐 Default demo accounts after migration:")
    print("   Admin: admin@omnifair.ai / admin123")
    print("   Dispatcher: dispatcher@omnifair.ai / dispatch123") 
    print("   Driver: driver@omnifair.ai / driver123")
    
    input("\nPress Enter when you've completed these steps...")
    
    return True

def run_ml_training():
    """Run initial ML model training"""
    print_step(7, "Running initial ML training")
    
    try:
        # Add current directory to Python path
        sys.path.insert(0, str(Path(__file__).parent))
        
        from app.db.supabase_client import get_db_client
        from app.ml.training_pipeline import run_full_training_cycle
        
        print("🚀 Starting ML training cycle...")
        db_client = get_db_client()
        results = run_full_training_cycle(db_client, days_back=30)
        
        if results:
            print_success("ML training completed successfully!")
            print(f"   Training samples: {results.get('training_samples', 0)}")
            print(f"   Difficulty model R²: {results.get('difficulty_model_metrics', {}).get('r2_score', 0):.4f}")
            print(f"   Fairness model R²: {results.get('fairness_model_metrics', {}).get('r2_score', 0):.4f}")
            return True
        else:
            print_warning("ML training completed with warnings or no data available")
            return True
            
    except ImportError as e:
        print_warning(f"ML modules not available yet: {e}")
        print("Install dependencies first with 'pip install -r requirements-supabase.txt'")
        return True
    except Exception as e:
        print_error(f"Error during ML training: {e}")
        return False

def create_startup_script():
    """Create convenient startup scripts"""
    print_step(8, "Creating startup scripts")
    
    # Windows batch file
    bat_content = """@echo off
echo Starting OmniFair AI with Supabase...
call .venv\\Scripts\\activate.bat
set SUPABASE_URL=your_supabase_url_here
set SUPABASE_KEY=your_supabase_key_here
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
pause
"""
    
    # Linux/Mac shell script
    sh_content = """#!/bin/bash
echo "Starting OmniFair AI with Supabase..."
source .venv/bin/activate
export SUPABASE_URL=your_supabase_url_here
export SUPABASE_KEY=your_supabase_key_here
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"""
    
    try:
        with open("start-supabase.bat", "w") as f:
            f.write(bat_content)
        
        with open("start-supabase.sh", "w") as f:
            f.write(sh_content)
        
        # Make shell script executable
        os.chmod("start-supabase.sh", 0o755)
        
        print_success("Startup scripts created:")
        print("   - start-supabase.bat (Windows)")
        print("   - start-supabase.sh (Linux/Mac)")
        print("Remember to update the Supabase credentials in these scripts!")
        
        return True
        
    except Exception as e:
        print_error(f"Failed to create startup scripts: {e}")
        return False

def main():
    """Main setup function"""
    print_header("OmniFair AI - Supabase Integration Setup")
    
    steps = [
        check_python_version,
        install_dependencies,
        setup_environment,
        test_supabase_connection,
        create_ml_directories,
        run_database_migration,
        run_ml_training,
        create_startup_script
    ]
    
    success_count = 0
    
    for i, step_func in enumerate(steps, 1):
        try:
            if step_func():
                success_count += 1
            else:
                print_error(f"Step {i} failed, continuing with remaining steps...")
        except KeyboardInterrupt:
            print("\n\n🛑 Setup interrupted by user")
            break
        except Exception as e:
            print_error(f"Unexpected error in step {i}: {e}")
    
    print_header("Setup Complete")
    print(f"Successfully completed {success_count}/{len(steps)} setup steps")
    
    if success_count == len(steps):
        print_success("🎉 All setup steps completed successfully!")
        print("\n🚀 Next steps:")
        print("1. Update your .env file with actual Supabase credentials")
        print("2. Run the database migration in Supabase")
        print("3. Start the application using the startup script")
        print("4. Test the login with demo credentials")
        print("5. Begin adding real delivery data for ML training")
    else:
        print_warning("Some steps completed with issues")
        print("Check the error messages above and address any problems")
    
    print("\n📚 Documentation:")
    print("- SUPABASE_SETUP.md - Detailed Supabase configuration guide")
    print("- requirements-supabase.txt - Required dependencies")
    print("- supabase/migrations/001_initial_schema.sql - Database schema")

if __name__ == "__main__":
    main()