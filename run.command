#!/bin/bash
# Double-click to install the library (first time) and start the game.
cd "$(dirname "$0")"
pip3 install -r requirements.txt
python3 main.py
