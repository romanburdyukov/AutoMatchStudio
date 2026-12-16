@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
if not exist .venv\Scripts\python.exe goto error
.venv\Scripts\python.exe -c "import flask" 2>nul && goto run
.venv\Scripts\python.exe -m pip install --no-index --find-links wheels -r requirements.txt
if errorlevel 1 .venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
:run
.venv\Scripts\python.exe app.py --browser
if not errorlevel 1 exit /b
:error
echo Check Python and Flask installation.
pause
