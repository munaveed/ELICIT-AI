@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo ERROR: the environment was not found. Run setup.bat first.
    exit /b 1
)
set "PYTHONPATH=%~dp0src"
".venv\Scripts\python.exe" -m unittest discover -s tests -v
set "RC=%ERRORLEVEL%"
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b %RC%
