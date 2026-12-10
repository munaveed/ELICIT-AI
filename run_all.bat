@echo off
setlocal
cd /d "%~dp0"
echo ==== ElicitAI run_all: check, sample run, demo experiment, analysis ====
if not exist ".venv\Scripts\python.exe" goto no_env
if not exist ".env" goto no_env_file
set "PYTHONPATH=%~dp0src"
set "NONINTERACTIVE=1"

echo.
echo [1/5] Checking the setup and the LLM connection ...
".venv\Scripts\python.exe" -m elicitai.cli --check
if errorlevel 1 goto fail

echo.
echo [2/5] Sample run: examples\input\sample_idea.txt answered from examples\input\sample_fact_sheet.txt ...
call run.bat
if errorlevel 1 goto fail

echo.
echo [3/5] Copying that run into the examples folders (prompts, llm_responses, intermediate, logs, output) ...
".venv\Scripts\python.exe" experiments\collect_example.py
if errorlevel 1 goto fail

echo.
echo [4/5] Demo experiment: 2 apps, 4 conditions, 1 trial = 8 runs, then judged and summarised (a few minutes, a few cents) ...
call run_experiment_demo.bat
if errorlevel 1 goto fail
".venv\Scripts\python.exe" experiments\judge.py --runs results\demo
if errorlevel 1 goto fail
".venv\Scripts\python.exe" experiments\summarize.py --runs results\demo
if errorlevel 1 goto fail

echo.
echo [5/5] Statistics, tables and figures from the stored experiment results ...
call run_analysis.bat
if errorlevel 1 goto fail

echo.
echo ALL STEPS FINISHED. Sample output: examples\output   Demo results: results\demo   Analysis: results\processed\analysis
if /i not "%~1"=="nopause" pause
exit /b 0

:no_env
echo ERROR: the environment was not found. Run setup.bat first.
if /i not "%~1"=="nopause" pause
exit /b 1
:no_env_file
echo ERROR: the file .env was not found. Run setup.bat first, then put your API key in .env
if /i not "%~1"=="nopause" pause
exit /b 1
:fail
echo.
echo run_all.bat STOPPED because the step above failed. Fix it and run run_all.bat again.
if /i not "%~1"=="nopause" pause
exit /b 1
