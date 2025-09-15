@echo off
REM VilniusQuests Docker Management Commands

echo ========================================
echo VilniusQuests Docker Management
echo ========================================

:menu
echo.
echo Choose an option:
echo 1. Build and start services
echo 2. Start services (existing)
echo 3. Stop services
echo 4. View logs
echo 5. Reset database
echo 6. Shell into bot container
echo 7. Shell into postgres container
echo 8. Exit
echo.

set /p choice=Enter your choice (1-8): 

if "%choice%"=="1" goto build_start
if "%choice%"=="2" goto start
if "%choice%"=="3" goto stop
if "%choice%"=="4" goto logs
if "%choice%"=="5" goto reset_db
if "%choice%"=="6" goto shell_bot
if "%choice%"=="7" goto shell_postgres
if "%choice%"=="8" goto exit

echo Invalid choice, please try again.
goto menu

:build_start
echo Building and starting VilniusQuests services...
docker-compose up --build -d
echo Services started! Check status with: docker-compose ps
goto menu

:start
echo Starting VilniusQuests services...
docker-compose up -d
echo Services started!
goto menu

:stop
echo Stopping VilniusQuests services...
docker-compose down
echo Services stopped!
goto menu

:logs
echo Showing logs (Ctrl+C to exit)...
docker-compose logs -f
goto menu

:reset_db
echo WARNING: This will delete all data!
set /p confirm=Are you sure? (y/N): 
if /i "%confirm%"=="y" (
    docker-compose down -v
    docker volume rm vilniusquests_postgres_data 2>nul
    echo Database reset complete!
) else (
    echo Reset cancelled.
)
goto menu

:shell_bot
echo Opening shell in bot container...
docker-compose exec bot /bin/bash
goto menu

:shell_postgres
echo Opening PostgreSQL shell...
docker-compose exec postgres psql -U vilniusquests_user -d vilniusquests
goto menu

:exit
echo Goodbye!
exit
