
Hwblackhole install · SH
#!/usr/bin/env bash
# HWBlackHole - self-healing installer (Kali / Debian / Ubuntu)
# Usage:  chmod +x hwblackhole_install.sh && ./hwblackhole_install.sh
# After this, just run:  HWBlackHole
#
# The tool is installed in ~/.local/share/HWBlackHole (separate from any folder you
# cloned). If that folder, the .venv or the packages are ever deleted, the launcher
# re-downloads and rebuilds everything automatically on the next run.
 
BIN_DIR="$HOME/.local/bin"
LAUNCHER="$BIN_DIR/HWBlackHole"
 
mkdir -p "$BIN_DIR"
 
cat > "$LAUNCHER" <<'LAUNCHER_EOF'
#!/usr/bin/env bash
REPO="https://github.com/GDTHEHACKER/HWBlackHole.git"
APP_DIR="${HWBH_DIR:-$HOME/.local/share/HWBlackHole}"
MAIN="HWBlackHole.py"
PY="$APP_DIR/.venv/bin/python"
 
setup() {
    echo "[*] Setting up HW BlackHole (needs internet)..."
    if command -v apt-get >/dev/null 2>&1; then
        SUDO=""
        [ "$(id -u)" -ne 0 ] && SUDO="sudo"
        $SUDO apt-get install -y git tor python3 python3-venv python3-pip \
            || echo "[!] apt install had problems, continuing..."
    fi
    if [ -d "$APP_DIR/.git" ]; then
        git -C "$APP_DIR" pull --ff-only || echo "[!] git pull failed, using existing files"
    else
        rm -rf "$APP_DIR"
        git clone "$REPO" "$APP_DIR" || { echo "[-] git clone failed. Check internet."; exit 1; }
    fi
    rm -rf "$APP_DIR/.venv"
    python3 -m venv --system-site-packages "$APP_DIR/.venv" || { echo "[-] venv creation failed."; exit 1; }
    "$APP_DIR/.venv/bin/pip" install --upgrade pysocks stem || { echo "[-] pip install failed."; exit 1; }
    echo "[+] Setup complete."
}
 
case "${1:-}" in
    --setup|--update) setup; exit 0 ;;
esac
 
# Self-heal: rebuild if folder, main file, venv or packages are missing
if [ ! -f "$APP_DIR/$MAIN" ] || [ ! -x "$PY" ] || ! "$PY" -c "import socks, stem" >/dev/null 2>&1; then
    setup
fi
 
cd "$APP_DIR" && exec "$PY" "$MAIN" "$@"
LAUNCHER_EOF
 
chmod +x "$LAUNCHER"
 
echo "[*] Launcher created: $LAUNCHER"
"$LAUNCHER" --setup || exit 1
 
case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *) echo "[!] Add this to your shell config:  export PATH=\"\$PATH:$BIN_DIR\"" ;;
esac
 
echo
echo "[+] Done! Run the tool with:  HWBlackHole      (do not use sudo if you are a normal user)"
echo "    Update later with:        HWBlackHole --update"
 
Claude finished the response
