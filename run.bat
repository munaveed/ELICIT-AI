@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto no_env
if not exist ".env" goto no_env_file
set "PYTHONPATH=%~dp0src"

if "%~1"=="" goto default_run
".venv\Scripts\python.exe" -m elicitai.cli %*
goto after_run

:default_run
echo Running the sample: examples\input\sample_idea.txt, answered by the simulated client in examples\input\sample_fact_sheet.txt
".venv\Scripts\python.exe" -m elicitai.cli --idea-file examples\input\sample_idea.txt --sim examples\input\sample_fact_sheet.txt --out runs

:after_run
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo run.bat FAILED with error code %RC%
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
