#!/bin/sh
cd "$(dirname "$0")"
python3 -m pip install --index-url https://pypi.org/simple -r requirements.txt
( sleep 2; python3 -m webbrowser http://127.0.0.1:8765 ) &
python3 server.py
