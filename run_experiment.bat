@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto no_env
if not exist ".env" goto no_env_file
set "PYTHONPATH=%~dp0src"
echo Running the FULL experiment: 10 apps, 4 conditions, 3 trials = 120 runs. Roughly 1 to 2 hours and a few dollars. You can stop it with Ctrl+C and run it again to resume.
".venv\Scripts\python.exe" experiments\run_experiment.py %*
set "RC=%ERRORLEVEL%"
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b %RC%

:no_env
echo ERROR: the environment was not found. Run setup.bat first.
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b 1

:no_env_file
echo ERROR: the file .env was not found. Run setup.bat first.
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b 1
