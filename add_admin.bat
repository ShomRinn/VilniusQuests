@echo off
echo Adding user 1956170809 as admin...
py scripts/toggle_admin.py 1956170809 --on
if %errorlevel% equ 0 (
    echo ✅ Admin added successfully!
) else (
    echo ❌ Failed to add admin. Trying direct database access...
    echo Please run the database commands manually.
)
pause
