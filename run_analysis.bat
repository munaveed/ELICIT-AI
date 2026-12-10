@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto no_env
set "PYTHONPATH=%~dp0src"
echo Analysing the results: statistics, tables and figures. They are written to results\processed\analysis.
".venv\Scripts\python.exe" experiments\analyze.py %*
set "RC=%ERRORLEVEL%"
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b %RC%

:no_env
echo ERROR: the environment was not found. Run setup.bat first.
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b 1
