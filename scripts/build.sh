#!/bin/bash
set -e

apt update
apt install -y python3 python3-venv python3-pip python3-gpiozero python3-lgpio gpiod
python3 --version

groupadd -f gpio
usermod -aG gpio,dialout "$USER"

echo 'KERNEL=="gpiochip*", GROUP="gpio", MODE="0660"' | tee /etc/udev/rules.d/99-gpio.rules > /dev/null
udevadm control --reload-rules && sudo udevadm trigger

python3 -m venv --system-site-packages ~/venv
~/venv/bin/pip install --upgrade pip

if [ -s ~/requirements.txt ]; then
    ~/venv/bin/pip install -r ~/requirements.txt
fi
