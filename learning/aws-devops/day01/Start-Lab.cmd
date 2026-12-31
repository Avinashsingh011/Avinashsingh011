@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 goto python
py -3 -m unittest discover -s tests -v
if errorlevel 1 exit /b 1
py -3 run_lab.py
exit /b %errorlevel%
:python
python -m unittest discover -s tests -v
if errorlevel 1 exit /b 1
python run_lab.py
exit /b %errorlevel%
