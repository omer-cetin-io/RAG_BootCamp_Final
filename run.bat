@echo off
REM RAG System Startup Script for Windows

echo 🚀 Starting RAG System...
echo.

REM Check if .env exists
if not exist .env (
    echo ⚠️  .env file not found. Creating from .env.example...
    copy .env.example .env
    echo ✅ Created .env file. Please edit it with your configuration.
    echo.
)

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running. Please start Docker first.
    exit /b 1
)

echo ✅ Docker is running
echo.

REM Build and start services
echo 📦 Building and starting services...
docker-compose up --build -d

echo.
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Check service health
echo.
echo 🔍 Checking service health...

docker-compose ps postgres | findstr "Up" >nul
if errorlevel 1 (
    echo ❌ PostgreSQL failed to start
) else (
    echo ✅ PostgreSQL is running
)

docker-compose ps api | findstr "Up" >nul
if errorlevel 1 (
    echo ❌ FastAPI failed to start
) else (
    echo ✅ FastAPI is running
)

docker-compose ps streamlit | findstr "Up" >nul
if errorlevel 1 (
    echo ❌ Streamlit failed to start
) else (
    echo ✅ Streamlit is running
)

echo.
echo 🎉 RAG System is ready!
echo.
echo Access the services at:
echo   📊 Streamlit UI:  http://localhost:8501
echo   🔌 FastAPI Docs:  http://localhost:8000/docs
echo   🗄️  PostgreSQL:    localhost:5432
echo.
echo To view logs:
echo   docker-compose logs -f
echo.
echo To stop the system:
echo   docker-compose down
echo.

pause