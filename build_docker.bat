@echo off
echo 🔧 Building Docker image for VilniusQuests bot...

echo 🔐 Attempting Docker registry login...
docker login

echo 📦 Building with main Dockerfile...
docker build -t vilniusquests-bot .
if %errorlevel% equ 0 (
    echo ✅ Docker build successful!
    goto :end
)

echo ❌ Main Dockerfile failed, trying alternative...

echo 📦 Building with alternative Dockerfile...
docker build -f Dockerfile.alternative -t vilniusquests-bot .
if %errorlevel% equ 0 (
    echo ✅ Alternative Docker build successful!
    goto :end
)

echo ❌ Both Docker builds failed!
echo 💡 Try these solutions:
echo 1. Run 'docker login' and authenticate
echo 2. Check your internet connection
echo 3. Try 'docker pull python:3.11-slim' manually
echo 4. Use the alternative Dockerfile: docker build -f Dockerfile.alternative -t vilniusquests-bot .

:end
pause
