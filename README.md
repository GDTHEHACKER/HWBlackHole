
# 🕳️ HW BlackHole

<p align="center">
  <img src="screen2_menu.png" width="480" alt="HW BlackHole Logo">
</p>

<h3 align="center">Anonymous Terminal Chat Over Tor</h3>

<p align="center">
  <b>Made by @gdthehacker</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-green">
  <img src="https://img.shields.io/badge/Python-3.x-blue">
  <img src="https://img.shields.io/badge/Network-Tor-purple">
  <img src="https://img.shields.io/badge/Interface-Terminal-black">
  <img src="https://img.shields.io/badge/License-MIT-yellow">
</p>

---

## About

**HW BlackHole** is a terminal-based chat application designed to host and join chat rooms through the Tor network.

It allows users to create temporary Tor Onion Services and connect to existing `.onion` chat rooms using a Tor SOCKS5 proxy.

The project provides a simple command-line interface with a neon-green and red visual theme.

## Features

- Host temporary Tor Onion Service rooms.
- Join existing `.onion` chat rooms.
- Automatic Tor process management.
- SOCKS5 proxy support.
- Terminal authentication.
- Custom nickname support.
- Neon-green and red terminal interface.
- Automatic dependency installation.
- Global terminal launcher.

## Requirements

- Kali Linux, Debian or Ubuntu
- Python 3
- Git
- Internet connection
- sudo privileges for installation

---

# Installation

### Step 1 — Update your system

```bash
sudo apt update
```

### Step 2 — Install Git

```bash
sudo apt install git -y
```

### Step 3 — Clone the repository

```bash
git clone https://github.com/GDTHEHACKER/HWBlackHole.git
```

### Step 4 — Open the project directory

```bash
cd HWBlackHole
```

### Step 5 — Give execution permission

```bash
chmod +x install.sh
```

### Step 6 — Start automatic installation

```bash
./install.sh
```

### Step 7 — Start HWBlackHole Tool

Run:

```bash
python3 HWBlackHole.py
```


The installer automatically:

1. Detects the Linux environment.
2. Installs required system packages.
3. Installs Tor.
4. Creates a Python virtual environment.
5. Installs Python dependencies.
6. Creates the local launcher.
7. Configures the global launcher.
8. Starts HW BlackHole.

---

# Run HW BlackHole

### Method 1 — Project directory

```bash
./HWBlackHole
```

### Method 2 — From anywhere

```bash
HWBlackHole
```

No need to navigate to the project directory after installation.

If the command is not recognized, open a new terminal.

For the current Bash session:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

---

## Default Login

| Field | Value |
|---|---|
| Username | HW |
| Password | Community |

These are the default credentials in the supplied application source.

## Main Menu

| Option | Function |
|---|---|
| 1 | Host a Room |
| 2 | Join a Room |
| 3 | Exit |

## Chat Commands

| Command | Function |
|---|---|
| `/help` | Show chat help |
| `/quit` | Leave the room |

---

## Project Structure

```text
HWBlackHole/
├── HWBlackHole.py
├── install.sh
├── requirements.txt
├── README.md
├── logo.svg
├── LICENSE
├── .gitignore
└── HWBlackHole
```

## Security & Privacy

- Tor does not guarantee complete anonymity.
- Do not share sensitive personal information.
- The current chat protocol does not provide end-to-end encryption.
- The supplied MD5-based login is not production-grade authentication.
- Onion addresses should be shared only with intended participants.
- Use this software only for lawful and ethical communication.

## Troubleshooting

**Command not found**

Open a new terminal and check:

```bash
echo "$PATH"
```

**Python dependency error**

Run:

```bash
./install.sh
```

**Tor connection problem**

Check your internet connection and Tor installation.

---

## Credits

**HW COMMUNITY**

Created by: **@gdthehacker**

Stay Anonymous. Stay Secure. Stay with HW Community.

