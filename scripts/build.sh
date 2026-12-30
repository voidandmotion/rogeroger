#!/bin/bash
set -e
shopt -s extglob

t="$1"

if [ "$t" = "s" ]; then
    mkdir -p build
    cp -r src/shared/!(__init__.py) src/rov_srv/!(__init__.py) build/
else
    USER_NAME="raspberrypi"
    USER_HOME="/home/$USER_NAME"
    VENV="$USER_HOME/venv"

    apt update
    apt install -y python3 python3-venv python3-pip \
        python3-gpiozero python3-lgpio gpiod

    python3 --version
    groupadd -f gpio
    usermod -aG gpio,dialout "$USER_NAME"

    echo 'KERNEL=="gpiochip*", GROUP="gpio", MODE="0660"' \
        > /etc/udev/rules.d/99-gpio.rules

    udevadm control --reload-rules
    udevadm trigger

    if [ ! -f "$VENV/bin/activate" ]; then
        python3 -m venv --system-site-packages "$VENV"
    fi

    chown -R "$USER_NAME:$USER_NAME" "$VENV"
    sudo -u "$USER_NAME" "$VENV/bin/python" -m pip install --upgrade pip

    if [ -s "$USER_HOME/requirements.txt" ]; then
        sudo -u "$USER_NAME" "$VENV/bin/python" -m pip install \
            -r "$USER_HOME/requirements.txt"
    fi

    echo "Python environment setup complete."
fi
