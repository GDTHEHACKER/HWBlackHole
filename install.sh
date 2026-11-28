
#!/usr/bin/env bash

# HW BlackHole Automatic Installer
# Made by @gdthehacker

set -Eeuo pipefail

GREEN='\033[1;32m'
RED='\033[1;31m'
CYAN='\033[1;36m'
YELLOW='\033[1;33m'
RESET='\033[0m'

APP_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP_FILE="$APP_DIR/HWBlackHole.py"
REQ_FILE="$APP_DIR/requirements.txt"
VENV="$APP_DIR/.venv"
LOCAL_BIN="$HOME/.local/bin"
LAUNCHER="$LOCAL_BIN/HWBlackHole"

ok() {
    echo -e "${GREEN}[✓]${RESET} $1"
}

info() {
    echo -e "${CYAN}[*]${RESET} $1"
}

fail() {
    echo -e "${RED}[✗]${RESET} $1"
    exit 1
}

warn() {
    echo -e "${YELLOW}[!]${RESET} $1"
}

trap 'echo -e "${RED}[✗] Installation failed near line $LINENO${RESET}"' ERR

clear

echo -e "${GREEN}"
echo "╔══════════════════════════════════════════╗"
echo "║                                          ║"
echo "║              HW BLACKHOLE                ║"
echo "║                                          ║"
echo "║          AUTOMATIC INSTALLER             ║"
echo "║                                          ║"
echo "║       ANONYMOUS CHAT OVER TOR            ║"
echo "║                                          ║"
echo "║          MADE BY @gdthehacker            ║"
echo "║                                          ║"
echo "╚══════════════════════════════════════════╝"
echo -e "${RESET}"

# System check

[[ "$(uname -s)" == "Linux" ]] || fail "Linux is required."

[[ -f "$APP_FILE" ]] || fail "HWBlackHole.py not found."
[[ -f "$REQ_FILE" ]] || fail "requirements.txt not found."

ok "Linux detected"
ok "Application files detected"

command -v apt-get >/dev/null 2>&1 ||
    fail "Only Debian/Kali/Ubuntu apt-based systems are supported."

# Sudo configuration

SUDO=()

if [[ "$EUID" -ne 0 ]]; then
    command -v sudo >/dev/null 2>&1 ||
        fail "Please install sudo first."
    SUDO=(sudo)
fi

# Repository update

info "Updating package repositories..."

"${SUDO[@]}" apt-get update

ok "Repositories updated"

# System packages

PACKAGES=(
    python3
    python3-pip
    python3-venv
    tor
    ca-certificates
)

for package in "${PACKAGES[@]}"; do

    if dpkg-query -W -f='${Status}' "$package" 2>/dev/null |
       grep -q "install ok installed"; then

        ok "$package already installed"

    else

        info "Installing $package..."

        "${SUDO[@]}" apt-get install -y "$package"

        ok "$package installed"

    fi

done

# Virtual environment

info "Creating Python virtual environment..."

python3 -m venv "$VENV"

ok "Virtual environment created"

# Python requirements

info "Installing Python dependencies..."

"$VENV/bin/python" -m pip install \
    --disable-pip-version-check \
    --upgrade pip

"$VENV/bin/python" -m pip install \
    --disable-pip-version-check \
    -r "$REQ_FILE"

# Verify imports

"$VENV/bin/python" -c \
    "import socks; import stem"

ok "PySocks verified"
ok "Stem verified"

# Create global launcher

mkdir -p "$LOCAL_BIN"

cat > "$LAUNCHER" <<EOF
#!/usr/bin/env bash
exec "$VENV/bin/python" "$APP_FILE" "\$@"
EOF

chmod 755 "$LAUNCHER"

ok "Global launcher created"

# Create project launcher

cat > "$APP_DIR/HWBlackHole" <<EOF
#!/usr/bin/env bash
exec "$LAUNCHER" "\$@"
EOF

chmod 755 "$APP_DIR/HWBlackHole"

ok "Project launcher created"

# Configure PATH

PATH_LINE='export PATH="$HOME/.local/bin:$PATH"'

for rc in "$HOME/.bashrc" "$HOME/.zshrc" "$HOME/.profile"; do

    if [[ -f "$rc" ]] && ! grep -Fq '.local/bin' "$rc"; then

        printf '\n# HW BlackHole PATH\n%s\n' "$PATH_LINE" >> "$rc"

        ok "PATH configured in $(basename "$rc")"

    fi

done

# Final status

echo
echo -e "${GREEN}"
echo "╔══════════════════════════════════════════╗"
echo "║                                          ║"
echo "║       INSTALLATION COMPLETED ✓           ║"
echo "║                                          ║"
echo "║        HW BLACKHOLE IS READY             ║"
echo "║                                          ║"
echo "╚══════════════════════════════════════════╝"
echo -e "${RESET}"

ok "System packages installed"
ok "Python dependencies installed"
ok "Global command configured"

echo
echo -e "${CYAN}Project directory:${RESET}"
echo "./HWBlackHole"

echo
echo -e "${CYAN}Anywhere in Linux:${RESET}"
echo "HWBlackHole"

echo
warn "Open a new terminal if the global command is not recognized."

echo
info "Launching HW BlackHole..."

exec "$VENV/bin/python" "$APP_FILE"
