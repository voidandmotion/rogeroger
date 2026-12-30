#!/bin/bash

t="$1"

if [ "$t" = "s" ]; then
    python3 ./build/main.py
else
    source "$HOME/venv/bin/activate"
    sudo usermod -aG gpio,dialout raspberrypi
    sg gpio -c "/home/raspberrypi/venv/bin/python /home/raspberrypi/main.py"
fi
