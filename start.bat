@echo off
cd /d %~dp0
if not exist .venv (python -m venv .venv)
.venv\Scripts\pip install -q -r requirements.txt
if not exist node_modules (npm install)
.venv\Scripts\python app.py
pause
