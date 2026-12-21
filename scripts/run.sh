#!/bin/bash

sudo usermod -aG gpio,dialout raspberrypi && sg gpio -c "python3 ~/src/rov/main.py"
