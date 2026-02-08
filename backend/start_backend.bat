@echo off
cd /d C:\Users\Dell\Desktop\hackathon02\phase03\backend
echo Starting Backend Server...
uv run python -m uvicorn main:app --host 0.0.0.0 --port 8000
pause
