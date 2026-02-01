@echo off
echo Starting Blockchain Voting Backend on http://127.0.0.1:8000
echo API docs: http://127.0.0.1:8000/docs
echo.
cd /d "%~dp0"
if not exist venv (
  echo Creating venv...
  python -m venv venv
)
call venv\Scripts\activate.bat
pip install -r requirements.txt -q
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
