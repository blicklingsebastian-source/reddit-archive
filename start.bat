@echo off
cd /d "%~dp0"
if not exist .venv (
  py -3 -m venv .venv
)
call .venv\Scripts\activate
python -m pip install -r requirements.txt
if not exist .env copy .env.example .env
echo.
echo Bitte .env mit deinen Reddit-API-Daten ausfuellen.
echo Danach startet der Server unter http://127.0.0.1:8000
pause
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
