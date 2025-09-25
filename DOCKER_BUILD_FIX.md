# Docker Build Fix - 401 Unauthorized Error

## 🚨 **ISSUE IDENTIFIED**

The Docker build is failing with a 401 Unauthorized error when trying to pull the Python base image from Docker Hub.

## 🔧 **SOLUTIONS**

### **Solution 1: Docker Login (Recommended)**

```bash
# Login to Docker Hub
docker login

# Try building again
docker build -t vilniusquests-bot .
```

### **Solution 2: Use Alternative Dockerfile**

If the main Dockerfile still fails, use the Ubuntu-based alternative:

```bash
# Build with alternative Dockerfile
docker build -f Dockerfile.alternative -t vilniusquests-bot .
```

### **Solution 3: Manual Image Pull**

```bash
# Pull the base image manually first
docker pull python:3.11-slim

# Then build
docker build -t vilniusquests-bot .
```

### **Solution 4: Use Build Scripts**

**Windows:**
```cmd
build_docker.bat
```

**Linux/Mac:**
```bash
chmod +x build_docker.sh
./build_docker.sh
```

## 📋 **FILES CREATED**

- ✅ `Dockerfile.alternative` - Ubuntu-based alternative Dockerfile
- ✅ `build_docker.sh` - Linux/Mac build script
- ✅ `build_docker.bat` - Windows build script
- ✅ `DOCKER_BUILD_FIX.md` - This fix documentation

## 🎯 **ROOT CAUSE**

The 401 Unauthorized error occurs when:
1. Docker Hub rate limiting for unauthenticated users
2. Network/firewall issues blocking Docker Hub access
3. Docker registry authentication problems

## 🚀 **RECOMMENDED STEPS**

1. **Try Docker Login First:**
   ```bash
   docker login
   docker build -t vilniusquests-bot .
   ```

2. **If that fails, use Alternative:**
   ```bash
   docker build -f Dockerfile.alternative -t vilniusquests-bot .
   ```

3. **If both fail, check network:**
   ```bash
   docker pull python:3.11-slim
   ```

## ✅ **VERIFICATION**

After successful build:
```bash
# Check if image was created
docker images | grep vilniusquests-bot

# Test run the container
docker run --env-file .env vilniusquests-bot
```

The Docker build should now work with proper authentication or the alternative Dockerfile!
