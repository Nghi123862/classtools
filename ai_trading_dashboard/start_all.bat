@echo off
echo Starting AI Trading Dashboard Project...

:: Start Backend
start cmd /k "cd backend && venv\Scripts\activate && uvicorn main:app --reload --port 8000"

:: Start Frontend
start cmd /k "cd frontend && npm run dev"

echo Project is starting in separate windows. 
echo Please ensure Docker/MongoDB and Ollama are already running!
pause
