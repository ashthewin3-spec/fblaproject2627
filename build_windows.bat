@echo off
rem Builds a one-file Windows game: dist\CricketAcademy.exe
rem Run this on Windows. Needs Python installed.
cd /d "%~dp0"
pip install -r requirements.txt pyinstaller
pyinstaller --onefile --windowed --name CricketAcademy --add-data "assets;assets" main.py
echo.
echo Done! Your game is in the dist folder: CricketAcademy.exe
pause
