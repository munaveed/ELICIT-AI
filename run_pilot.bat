@echo off
setlocal
cd /d "%~dp0"
echo Running the PILOT app (volunteer hours), answered by the simulated client in experiments\pilot\pilot_fact_sheet.txt
call run.bat --idea-file experiments\pilot\pilot_idea.txt --sim experiments\pilot\pilot_fact_sheet.txt --out runs
exit /b %ERRORLEVEL%
