@echo off
cd /d "%~dp0"
if not exist .venv (
  python -m venv .venv
  .venv\Scripts\python -m pip install -r requirements.txt
)
.venv\Scripts\python tools\build.py
if errorlevel 1 pause & exit /b 1
start "" "site\index.html"
