#!/usr/bin/env bash
# Virtual XFCE desktop on display :1 (no physical screen in the cloud container).
#   tools/desktop.sh start   -> Xvfb + XFCE (+ VNC on 5901, noVNC on 6080)
#   tools/desktop.sh shot F  -> screenshot of the whole desktop into F.png
#   tools/desktop.sh stop
set -euo pipefail
export DISPLAY=:1
case "${1:-start}" in
  start)
    pgrep -f "Xvfb :1" >/dev/null || { Xvfb :1 -screen 0 1600x900x24 -nolisten tcp & sleep 2; }
    pgrep -x xfce4-session >/dev/null || { dbus-launch --exit-with-session startxfce4 >/tmp/xfce.log 2>&1 & sleep 4; }
    pgrep -x x11vnc >/dev/null || x11vnc -display :1 -forever -nopw -shared -rfbport 5901 -bg -quiet -o /tmp/x11vnc.log
    pgrep -f websockify >/dev/null || websockify --web /usr/share/novnc 6080 localhost:5901 >/tmp/novnc.log 2>&1 &
    echo "desktop up on DISPLAY=:1 (VNC :5901, noVNC http://localhost:6080/vnc.html)";;
  shot) import -window root "${2:-desktop}.png" && echo "${2:-desktop}.png";;
  stop) pkill -f websockify || true; pkill x11vnc || true; pkill xfce4-session || true; pkill -f "Xvfb :1" || true;;
esac
