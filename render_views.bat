@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto no_env
set "PYTHONPATH=%~dp0src"
echo Writing the RUP-layout document and the status sheet into every finished run folder.
".venv\Scripts\python.exe" experiments\render_views.py %*
set "RC=%ERRORLEVEL%"
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b %RC%

:no_env
echo ERROR: the environment was not found. Run setup.bat first.
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b 1
