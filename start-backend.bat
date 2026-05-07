@echo off
title EMMA API Backend
cd /d "%~dp0emma-api"
call venv\Scripts\activate
echo Starting EMMA API on http://localhost:8080 ...
python -m uvicorn app:app --host 0.0.0.0 --port 8080 --reload
pause
