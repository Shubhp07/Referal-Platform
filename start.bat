@echo off
echo 🚀 Starting Referral Platform...

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker and try again.
    pause
    exit /b 1
)

REM Build and start services
echo 📦 Building and starting services...
docker-compose up --build -d

REM Wait for services to be ready
echo ⏳ Waiting for services to start...
timeout /t 10 /nobreak >nul

REM Seed demo user
echo 👤 Seeding demo user...
docker-compose exec -T backend python seed_demo.py

echo ✅ Referral Platform is ready!
echo.
echo 🌐 Access the application:
echo    Frontend: http://localhost:3000
echo    Backend API: http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo.
echo 🔐 Demo Account:
echo    Email: hire-me@anshumat.org
echo    Password: HireMe@2025!
echo.
echo 🛑 To stop the platform: docker-compose down
pause
