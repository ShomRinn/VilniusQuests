#!/bin/bash

# Docker build script with authentication handling

echo "🔧 Building Docker image for VilniusQuests bot..."

# Try to login to Docker registry first
echo "🔐 Attempting Docker registry login..."
docker login

# Try building with the main Dockerfile first
echo "📦 Building with main Dockerfile..."
if docker build -t vilniusquests-bot .; then
    echo "✅ Docker build successful!"
    exit 0
fi

echo "❌ Main Dockerfile failed, trying alternative..."

# If main Dockerfile fails, try the alternative
echo "📦 Building with alternative Dockerfile..."
if docker build -f Dockerfile.alternative -t vilniusquests-bot .; then
    echo "✅ Alternative Docker build successful!"
    exit 0
fi

echo "❌ Both Docker builds failed!"
echo "💡 Try these solutions:"
echo "1. Run 'docker login' and authenticate"
echo "2. Check your internet connection"
echo "3. Try 'docker pull python:3.11-slim' manually"
echo "4. Use the alternative Dockerfile: docker build -f Dockerfile.alternative -t vilniusquests-bot ."
exit 1
