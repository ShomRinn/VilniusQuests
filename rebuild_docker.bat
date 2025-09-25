@echo off
echo Building Docker image with hardcoded admin...
docker build -t vilniusquests-bot .
echo.
echo Stopping existing container...
docker stop vilniusquests-bot
echo.
echo Starting updated container...
docker run -d --name vilniusquests-bot --env-file env.docker vilniusquests-bot
echo.
echo Docker container updated with hardcoded admin access!
echo User 696161067 (@demidgrish) is now hardcoded as admin.
echo.
pause
