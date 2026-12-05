@echo off
rem Double-click to install the library (first time) and start the game.
cd /d "%~dp0"
pip install -r requirements.txt
python main.py
pause
