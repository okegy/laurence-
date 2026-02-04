@echo off
REM Automated PostgreSQL setup using psql

echo ===================================================
echo OmniFair AI - Automated PostgreSQL Setup
echo ===================================================
echo.

REM Set PostgreSQL bin path
set PGBIN=C:\Program Files\PostgreSQL\18\bin

echo Attempting to create 'omnifair' user and database...
echo.
echo NOTE: You will be prompted for the PostgreSQL 'postgres' user password.
echo       This is the password you set when installing PostgreSQL.
echo.

REM Create user
"%PGBIN%\psql.exe" -U postgres -c "DO $$ BEGIN IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'omnifair') THEN CREATE ROLE omnifair WITH LOGIN PASSWORD 'omnifair_password'; RAISE NOTICE 'User created'; ELSE ALTER ROLE omnifair WITH PASSWORD 'omnifair_password'; RAISE NOTICE 'Password updated'; END IF; END $$;"

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to create user. Please check your password.
    pause
    exit /b 1
)

REM Create database
"%PGBIN%\psql.exe" -U postgres -c "SELECT 'CREATE DATABASE omnifair OWNER omnifair' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'omnifair')\gexec"

if %errorlevel% neq 0 (
    echo.
    echo [WARNING] Database creation may have failed or already exists.
)

REM Grant privileges
"%PGBIN%\psql.exe" -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE omnifair TO omnifair;"

echo.
echo [SUCCESS] PostgreSQL setup complete!
echo.
echo Testing connection...

REM Test connection with omnifair user
set PGPASSWORD=omnifair_password
"%PGBIN%\psql.exe" -U omnifair -d omnifair -c "SELECT 'Connection successful!' as status;"

if %errorlevel% equ 0 (
    echo.
    echo [SUCCESS] Database 'omnifair' is ready to use!
    echo.
    echo Now running main setup...
    echo.
    python setup_local.py
) else (
    echo.
    echo [ERROR] Could not connect to omnifair database.
    pause
    exit /b 1
)

pause
