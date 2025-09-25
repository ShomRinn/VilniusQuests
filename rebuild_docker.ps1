Write-Host "Building Docker image with hardcoded admin..." -ForegroundColor Green
docker build -t vilniusquests-bot .

Write-Host "Stopping existing container..." -ForegroundColor Yellow
docker stop vilniusquests-bot

Write-Host "Starting updated container..." -ForegroundColor Green
docker run -d --name vilniusquests-bot --env-file env.docker vilniusquests-bot

Write-Host "Docker container updated with hardcoded admin access!" -ForegroundColor Green
Write-Host "User 696161067 (@demidgrish) is now hardcoded as admin." -ForegroundColor Cyan
