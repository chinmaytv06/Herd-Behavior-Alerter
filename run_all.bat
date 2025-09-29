@echo off
setlocal ENABLEDELAYEDEXPANSION

REM Ensure we run from the project root
pushd %~dp0

echo Starting Docker services (Kafka, Zookeeper)...
docker-compose up -d
IF %ERRORLEVEL% NEQ 0 (
  echo Failed to start Docker services. Is Docker Desktop running?
  popd
  exit /b 1
)

echo Starting FastAPI backend...
start "backend" powershell -NoExit -Command "cd '%CD%'; python -m uvicorn backend.tracker_server:app --host 0.0.0.0 --port 8000 --reload"

echo Starting Faust stream processor...
start "stream_processor" powershell -NoExit -Command "cd '%CD%'; python backend/stream_processor.py"

echo Starting React frontend...
start "frontend" powershell -NoExit -Command "cd '%CD%/frontend'; if (!(Test-Path node_modules)) { npm install }; npm start"

echo All services started. Backend: http://localhost:8000  Frontend: http://localhost:3000
popd
endlocal 