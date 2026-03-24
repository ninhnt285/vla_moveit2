#!/usr/bin/env bash
set -e

export DISPLAY=:20

rm -f /tmp/.X20-lock
rm -rf /tmp/.X11-unix/X20
mkdir -p /tmp/.X11-unix
chmod 1777 /tmp/.X11-unix

# Start virtual X server
Xvfb :20 -screen 0 1920x1080x24 -ac +extension GLX +render -noreset &

sleep 2

# Start XFCE
DISPLAY=:20 xfwm4 --replace >/tmp/xfwm4.log 2>&1 &
DISPLAY=:20 xfce4-panel >/tmp/xfce4-panel.log 2>&1 &

sleep 1

# Start VNC
exec x11vnc \
  -display :20 \
  -noxrecord \
  -noxfixes \
  -noxdamage \
  -forever \
  -shared \
  -usepw \
  -no6 \
  -rfbport 5900