#!/bin/bash
# Builds a Mac game app: dist/CricketAcademy
# Run this on a Mac. Needs Python installed.
cd "$(dirname "$0")"
pip3 install -r requirements.txt pyinstaller
pyinstaller --onefile --windowed --name CricketAcademy --add-data "assets:assets" main.py
echo "Done! Your game is in the dist folder."
