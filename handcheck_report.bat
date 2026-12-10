@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto no_env
set "PYTHONPATH=%~dp0src"
echo Hand-check report. With no argument it runs judge-report and label-report only.
echo To rebuild the merged sheets (this ERASES your final columns) run: handcheck_report.bat judge-merge  or  label-merge
if not "%~1"=="" goto one
for %%C in (judge-report label-report) do (
  echo.
  echo ===== %%C =====
  ".venv\Scripts\python.exe" experiments\handcheck_report.py %%C
)
set "RC=%ERRORLEVEL%"
goto done
:one
".venv\Scripts\python.exe" experiments\handcheck_report.py %*
set "RC=%ERRORLEVEL%"
:done
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b %RC%

:no_env
echo ERROR: the environment was not found. Run setup.bat first.
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b 1
