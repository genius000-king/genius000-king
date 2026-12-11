#!/usr/bin/env bash
# Rebuilds the full game-dev toolchain in a fresh Ubuntu 24.04 container.
# Idempotent: re-running skips anything already installed.
#   Godot 4.8 (+ export templates) · Blender 5.3.1 · Android SDK (build-tools 36.1.0, API 36)
#   XFCE + Xvfb + VNC/noVNC (virtual desktop, see tools/desktop.sh) · Pillow
set -euo pipefail

GODOT_VER="4.8"
BLENDER_VER="5.3.1"
CMDTOOLS_ZIP="commandlinetools-linux-17093898_latest.zip"
ANDROID_HOME="/opt/android-sdk"
DL="/opt/dl"
mkdir -p "$DL"

log() { printf '\n==> %s\n' "$*"; }

log "apt packages (desktop, GL/Vulkan software drivers, audio libs)"
if ! dpkg -s xfce4 x11vnc novnc >/dev/null 2>&1; then
  apt-get update -q
  DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends \
    xfce4 xfce4-terminal xvfb x11vnc novnc websockify dbus-x11 xauth imagemagick \
    libgl1 libegl1 libxi6 libxrender1 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 \
    libgl1-mesa-dri mesa-utils libvulkan1 mesa-vulkan-drivers \
    unzip libfontconfig1 libasound2t64 libpulse0 openjdk-21-jdk-headless
fi

log "Godot ${GODOT_VER}"
if ! godot --version 2>/dev/null | grep -q "^${GODOT_VER}\.stable"; then
  curl -fsSL -o "$DL/godot.zip" \
    "https://github.com/godotengine/godot/releases/download/${GODOT_VER}-stable/Godot_v${GODOT_VER}-stable_linux.x86_64.zip"
  mkdir -p /opt/godot
  unzip -oq "$DL/godot.zip" -d /opt/godot
  mv -f "/opt/godot/Godot_v${GODOT_VER}-stable_linux.x86_64" /opt/godot/godot
  ln -sf /opt/godot/godot /usr/local/bin/godot
fi

log "Godot export templates"
TPL="$HOME/.local/share/godot/export_templates/${GODOT_VER}.stable"
if [ ! -f "$TPL/android_release.apk" ] || [ ! -f "$TPL/linux_release.x86_64" ]; then
  curl -fsSL -o "$DL/templates.tpz" \
    "https://github.com/godotengine/godot/releases/download/${GODOT_VER}-stable/Godot_v${GODOT_VER}-stable_export_templates.tpz"
  mkdir -p "$TPL"
  unzip -oq "$DL/templates.tpz" -d "$DL/tpl"
  cp -f "$DL"/tpl/templates/* "$TPL"/
  rm -r "$DL/tpl" "$DL/templates.tpz"
fi

log "Blender ${BLENDER_VER}"
if ! blender --version 2>/dev/null | grep -q "Blender ${BLENDER_VER}"; then
  curl -fsSL -o "$DL/blender.tar.xz" \
    "https://download.blender.org/release/Blender${BLENDER_VER%.*}/blender-${BLENDER_VER}-linux-x64.tar.xz"
  mkdir -p /opt/blender
  tar -xJf "$DL/blender.tar.xz" -C /opt/blender --strip-components=1
  ln -sf /opt/blender/blender /usr/local/bin/blender
  rm "$DL/blender.tar.xz"
fi

log "Android SDK"
SDKM="$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager"
if [ ! -x "$SDKM" ]; then
  curl -fsSL -o "$DL/cmdtools.zip" "https://dl.google.com/android/repository/${CMDTOOLS_ZIP}"
  mkdir -p "$ANDROID_HOME/cmdline-tools"
  unzip -oq "$DL/cmdtools.zip" -d "$DL/ct"
  mv "$DL/ct/cmdline-tools" "$ANDROID_HOME/cmdline-tools/latest"
  rm -r "$DL/ct" "$DL/cmdtools.zip"
fi
if [ ! -d "$ANDROID_HOME/build-tools/36.1.0" ] || [ ! -d "$ANDROID_HOME/platforms/android-36" ]; then
  yes | "$SDKM" --licenses >/dev/null 2>&1 || true
  "$SDKM" "platform-tools" "build-tools;36.1.0" "platforms;android-36" >/dev/null
fi

log "Godot editor settings (Android SDK path, debug keystore)"
ES="$HOME/.config/godot/editor_settings-${GODOT_VER}.tres"
[ -f "$ES" ] || godot --headless --editor --quit >/dev/null 2>&1 || true
if [ -f "$ES" ]; then
  if grep -q '^export/android/android_sdk_path' "$ES"; then
    sed -i "s|^export/android/android_sdk_path = .*|export/android/android_sdk_path = \"$ANDROID_HOME\"|" "$ES"
  else
    echo "export/android/android_sdk_path = \"$ANDROID_HOME\"" >> "$ES"
  fi
fi
KS="$HOME/.local/share/godot/keystores/debug.keystore"
if [ ! -f "$KS" ]; then
  mkdir -p "$(dirname "$KS")"
  keytool -genkeypair -keystore "$KS" -storepass android -alias androiddebugkey -keypass android \
    -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Android,C=US" >/dev/null 2>&1
fi

log "Python: Pillow (pixel-art-studio skill)"
python3 -c "import PIL" 2>/dev/null || pip3 install -q pillow

log "Done"
godot --version
blender --version | head -1
ls "$ANDROID_HOME/build-tools"
