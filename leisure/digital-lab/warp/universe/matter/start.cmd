@echo off
cd /d "%~dp0"
"..\..\.venv\Scripts\python.exe" show.py
if errorlevel 1 pause
