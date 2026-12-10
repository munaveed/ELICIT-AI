@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto no_env
if not exist ".env" goto no_env_file
set "PYTHONPATH=%~dp0src"
echo Running the DEMO experiment: 2 apps, 4 conditions, 1 trial = 8 runs. Roughly 5 minutes and a few cents. Results go to results\demo.
".venv\Scripts\python.exe" experiments\run_experiment.py --demo %*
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
