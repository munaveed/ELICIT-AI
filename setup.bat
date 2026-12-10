@echo off
setlocal
cd /d "%~dp0"
echo ==== ElicitAI setup ====

set "PY="
where py >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if not defined PY (
    where python >nul 2>nul
    if not errorlevel 1 set "PY=python"
)
if not defined PY goto no_python

%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 goto old_python

if exist ".venv\Scripts\python.exe" goto have_venv
echo Creating the virtual environment .venv ...
%PY% -m venv .venv
if errorlevel 1 goto venv_failed
:have_venv

echo Installing dependencies - this can take a minute ...
".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto pip_failed

for %%D in (runs results results\raw results\processed examples\logs examples\output examples\intermediate examples\llm_responses examples\prompts) do if not exist "%%D" mkdir "%%D"

if exist ".env" goto have_env
copy ".env.example" ".env" >nul
echo Created the file .env - open it and paste your API key after LLM_API_KEY=
goto env_done
:have_env
echo The file .env already exists and was left unchanged.
:env_done

echo.
echo Setup finished. Next: put your API key in .env, then run run_all.bat
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b 0

:no_python
echo ERROR: Python 3 was not found. Install Python 3.10 or newer from https://www.python.org/downloads/
echo        and tick the box "Add python.exe to PATH" during installation, then run setup.bat again.
goto fail
:old_python
echo ERROR: Python 3.10 or newer is required. Please install a newer Python and run setup.bat again.
goto fail
:venv_failed
echo ERROR: could not create the virtual environment.
goto fail
:pip_failed
echo ERROR: installing the dependencies failed. Check your internet connection and run setup.bat again.
goto fail
:fail
if /i not "%NONINTERACTIVE%"=="1" pause
exit /b 1
