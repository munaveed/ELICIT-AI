@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto no_env
set "PYTHONPATH=%~dp0src"
echo Building the blind hand-check sheets in results\handcheck. Read HANDCHECK_INSTRUCTIONS.txt there first.
".venv\Scripts\python.exe" experiments\make_handcheck_sheets.py %*
set "RC=%ERRORLEVEL%"
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b %RC%

:no_env
echo ERROR: the environment was not found. Run setup.bat first.
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b 1
