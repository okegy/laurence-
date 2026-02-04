@echo off
cls
echo.
echo =====================================================
echo     OMNIFAIR AI - LOCAL SETUP (FINAL STEP)
echo =====================================================
echo.
echo STATUS:
echo   [OK] Redis is running (port 6379)
echo   [OK] PostgreSQL is running (port 5432)
echo   [PENDING] Database 'omnifair' needs to be created
echo.
echo -----------------------------------------------------
echo.
echo You will be prompted for your PostgreSQL password.
echo This is the password you set when you installed PostgreSQL.
echo.
echo The default username is: postgres
echo.
echo After entering the password ONCE, the rest is automatic:
echo   - Create omnifair user and database
echo   - Install all dependencies
echo   - Run migrations and seed data
echo   - Create startup scripts
echo.
echo -----------------------------------------------------
echo.
pause
echo.

.\setup_postgres_auto.bat
