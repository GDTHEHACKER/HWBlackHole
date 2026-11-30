#!/usr/bin/env python3
"""
HW BlackHole - Anonymous Tor Chat (terminal version, no GUI)
Works on Linux / Kali Linux.

  * Login (username HW, password stored only as an MD5 hash)
  * Host a room as a Tor Onion Service (.onion address)
  * Join a room through a Tor SOCKS5 proxy (built-in Tor or your own proxy)
  * Neon green logo with red shadow, centered professional terminal UI

Run:  python3 HWBlackHole.py      (install first with ./install.sh)
"""
import getpass
import hashlib
import hmac
import os
import random
import shutil
import socket
import socketserver
import sys
import tempfile
import threading
import time

import socks                                   # PySocks
from stem.control import Controller
from stem.process import launch_tor_with_config

APP_NAME = "HW BlackHole"
USERNAME = "HW"
# md5("Community") - only the hash is stored in the code, not the password
PASSWORD_MD5 = "7d61983c34edc2a8cabbea71c4732f62"
MAX_ATTEMPTS = 3
MAX_MSG = 500

GREEN, SHADOW, DIM, WHITE = 46, 196, 244, 255      # ANSI 256 colours
BOX_W = 46

# Block font: "█" = letter body (neon green), box-drawing chars = shadow (red)
FONT = {
    "H": ["██╗  ██╗", "██║  ██║", "███████║", "██╔══██║", "██║  ██║", "╚═╝  ╚═╝"],
    "W": ["██╗    ██╗", "██║    ██║", "██║ █╗ ██║", "██║███╗██║", "╚███╔███╔╝", " ╚══╝╚══╝ "],
    "B": ["██████╗ ", "██╔══██╗", "██████╔╝", "██╔══██╗", "██████╔╝", "╚═════╝ "],
    "L": ["██╗     ", "██║     ", "██║     ", "██║     ", "███████╗", "╚══════╝"],
    "A": [" █████╗ ", "██╔══██╗", "███████║", "██╔══██║", "██║  ██║", "╚═╝  ╚═╝"],
    "C": [" ██████╗", "██╔════╝", "██║     ", "██║     ", "╚██████╗", " ╚═════╝"],
    "K": ["██╗  ██╗", "██║ ██╔╝", "█████╔╝ ", "██╔═██╗ ", "██║  ██╗", "╚═╝  ╚═╝"],
    "O": [" ██████╗ ", "██╔═══██╗", "██║   ██║", "██║   ██║", "╚██████╔╝", " ╚═════╝ "],
    "E": ["███████╗", "██╔════╝", "█████╗  ", "██╔══╝  ", "███████╗", "╚══════╝"],
}
LOGO_WORDS = ["HW", "BLACKHOLE"]

print_lock = threading.Lock()


# ------------------------------------------------------------------- helpers
def c(text, n):
    return f"\033[38;5;{n}m{text}\033[0m"


def bold(text, n):
    return f"\033[1;38;5;{n}m{text}\033[0m"


def cols():
    return shutil.get_terminal_size((80, 24)).columns


def pad_for(width):
    return " " * max(0, (cols() - width) // 2)


def center(plain, styled=None):
    print(pad_for(len(plain)) + (styled if styled is not None else plain))


def clear():
    if sys.stdout.isatty():
        sys.stdout.write("\033[H\033[2J\033[3J")
        sys.stdout.flush()


def check_login(user: str, pwd: str) -> bool:
    h = hashlib.md5(pwd.encode("utf-8")).hexdigest()
    user_ok = hmac.compare_digest(user.encode(), USERNAME.encode())
    pass_ok = hmac.compare_digest(h, PASSWORD_MD5)
    return user_ok and pass_ok


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def word_rows(word):
    rows = [""] * 6
    for ch in word:
        g = FONT[ch]
        w = max(len(x) for x in g)
        for i in range(6):
            rows[i] += g[i].ljust(w)
    return rows


def color_row(row):
    out = []
    for ch in row:
        if ch == " ":
            out.append(ch)
        elif ch == "\u2588":
            out.append(c(ch, GREEN))
        else:
            out.append(c(ch, SHADOW))
    return "".join(out)


def banner():
    clear()
    print("\n")
    for k, word in enumerate(LOGO_WORDS):
        rows = word_rows(word)
        p = pad_for(len(rows[0]))
        for row in rows:
            print(p + color_row(row))
        if k < len(LOGO_WORDS) - 1:
            print()
    print()
    center("Anonymous Chat over Tor", c("Anonymous Chat over Tor", DIM))
    center("-" * 30, c("-" * 30, DIM))
    print()
    author = "                         [ Made By : @gdthehacker ] "
    center(author, bold("          [",WHITE) + bold("  Made By ", SHADOW) + " " + bold(" :", WHITE) + "   " + bold("@gdthehacker ",GREEN) +bold(" ]", WHITE))
#    author = "  Author :  @gdthehacker "
#    center(author, bold("  Author", SHADOW) + " " + bold(":", WHITE) + "      " + bold("@gdthehacker", GREEN))
    print("\n")


def box(title, rows=()):
    """Draw a centered box. rows = list of (plain_text, styled_text)."""
    p = pad_for(BOX_W)
    inner = BOX_W - 2
    print(p + c("╔" + "═" * inner + "╗", GREEN))
    print(p + c("║", GREEN) + bold(title.center(inner), GREEN) + c("║", GREEN))
    if rows:
        print(p + c("╠" + "═" * inner + "╣", GREEN))
        for plain, styled in rows:
            fill = " " * (inner - 8 - len(plain))
            print(p + c("║", GREEN) + "        " + styled + fill + c("║", GREEN))
    print(p + c("╚" + "═" * inner + "╝", GREEN))


def ask(label, secret=False):
    """Prompt aligned with the box edge."""
    prompt = pad_for(BOX_W) + "    " + c(f"{label:<10}", DIM) + bold("› ", GREEN)
    return getpass.getpass(prompt) if secret else input(prompt)


def msg(text, color=GREEN):
    center(text, c(text, color))

def parse_proxy(text):
    """Accepts 'host:port' or just 'port' (host defaults to 127.0.0.1)."""
    text = text.strip()
    host, port = text.rsplit(":", 1) if ":" in text else ("127.0.0.1", text)
    if not port.isdigit() or not 1 <= int(port) <= 65535:
        raise ValueError("Proxy must be: auto, a port (e.g. 9050) or host:port")
    return (host or "127.0.0.1"), int(port)
 
def pause():
    print()
    try:
        input(pad_for(36) + c("Press Enter to return to the menu...", DIM))
    except (EOFError, KeyboardInterrupt):
        pass


def colorize(text):
    if text.startswith("* "):
        return c(text, DIM)
    if ": " in text:
        nick, rest = text.split(": ", 1)
        return bold(nick, GREEN) + c(": ", DIM) + rest
    return text


def prompt():
    sys.stdout.write(bold("you › ", GREEN))
    sys.stdout.flush()


def show(text):
    """Print an incoming message without breaking the input prompt."""
    with print_lock:
        sys.stdout.write("\r\033[K" + colorize(text) + "\n")
        prompt()


def info(text):
    with print_lock:
        print(pad_for(BOX_W) + c("[*] ", GREEN) + text)


def error(text):
    with print_lock:
        print(pad_for(BOX_W) + c("[x] ", SHADOW) + c(text, SHADOW))


# ---------------------------------------------------------------- networking
class ChatServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, port, on_message):
        super().__init__(("127.0.0.1", port), ChatHandler)
        self.clients = {}
        self.lock = threading.Lock()
        self.on_message = on_message

    def broadcast(self, text):
        data = (text + "\n").encode("utf-8", "replace")
        with self.lock:
            for conn in list(self.clients):
                try:
                    conn.sendall(data)
                except OSError:
                    self.clients.pop(conn, None)
        self.on_message(text)


class ChatHandler(socketserver.StreamRequestHandler):
    def handle(self):
        srv = self.server
        nick = "anon"
        try:
            first = self.rfile.readline(100).decode("utf-8", "replace").strip()
            nick = (first or "anon")[:20]
            with srv.lock:
                srv.clients[self.request] = nick
            srv.broadcast(f"* {nick} joined the BlackHole")
            for line in self.rfile:
                m = line.decode("utf-8", "replace").strip()[:MAX_MSG]
                if m:
                    srv.broadcast(f"{nick}: {m}")
        except OSError:
            pass
        finally:
            with srv.lock:
                srv.clients.pop(self.request, None)
            srv.broadcast(f"* {nick} left")


class TorBackend:
    """Starts a private Tor process (own ports, own data dir)."""

    def __init__(self):
        self.proc = None
        self.socks_port = free_port()
        self.control_port = free_port()

    def start(self):
        info("Starting Tor (this can take 30-60 seconds)...")

        def handler(line):
            if "Bootstrapped" in line:
                info(line.split("]", 1)[-1].strip()[:40])

        self.proc = launch_tor_with_config(
            config={
                "SocksPort": str(self.socks_port),
                "ControlPort": str(self.control_port),
                "DataDirectory": tempfile.mkdtemp(prefix="hwbh_"),
            },
            init_msg_handler=handler,
            take_ownership=True,
        )

    def stop(self):
        if self.proc:
            self.proc.terminate()


# ---------------------------------------------------------------- chat loop
def chat_loop(send):
    print()
    center("Commands: /help   /quit   |   just type to chat",
           c("Commands: /help   /quit   |   just type to chat", DIM))
    print()
    prompt()
    while True:
        try:
            line = input().strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        sys.stdout.write("\033[F\033[K")       # erase typed line (echo comes from server)
        if not line:
            prompt()
        elif line == "/quit":
            return
        elif line == "/help":
            with print_lock:
                print(c("  /help  show this help\n  /quit  leave the room", DIM))
                prompt()
        else:
            if not send(line[:MAX_MSG]):
                error("Connection lost. Type /quit to exit.")
                prompt()


# --------------------------------------------------------------------- modes
def host_room(nick):
    banner()
    box("H O S T   R O O M")
    print()
    tor = TorBackend()
    controller = None
    server = None
    try:
        tor.start()
        port = free_port()
        server = ChatServer(port, show)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        controller = Controller.from_port(port=tor.control_port)
        controller.authenticate()
        info("Creating onion service (can take up to a minute)...")
        svc = controller.create_ephemeral_hidden_service(
            {80: port}, key_type="NEW", key_content="ED25519-V3", await_publication=True)
        addr = svc.service_id + ".onion"
        print()
        msg("Room ready! Share this address:", GREEN)
        print()
        center(addr, bold(addr, WHITE))
        chat_loop(lambda m: (server.broadcast(f"{nick}: {m}"), True)[1])
    except Exception as e:
        error(f"Host failed: {e}")
    finally:
        if controller:
            controller.close()
        if server:
            server.shutdown()
        tor.stop()


def join_room(nick):
    banner()
    box("J O I N   R O O M")
    print("\n")
    addr = ask("Address").strip()
    if not addr.endswith(".onion"):
        print()
        error("Please enter a valid .onion address.")
        return
    print()
    proxy = ask("Proxy").strip() or "auto"
    print()
    center("(Proxy: press Enter for auto, or type host:port)",
           c("(Proxy: press Enter for auto, or type host:port)", DIM))
    print()
    tor = None
    sock = None
    try:
        if proxy.lower() == "auto":
            tor = TorBackend()
            tor.start()
            host, port = "127.0.0.1", tor.socks_port
        else:
            host, port = parse_proxy(proxy)
   
        info("Connecting through Tor...")
        sock = socks.socksocket()
        sock.set_proxy(socks.SOCKS5, host, port, rdns=True)
        sock.settimeout(120)
        sock.connect((addr, 80))
        sock.settimeout(None)
        sock.sendall((nick + "\n").encode())
        print()
        msg("Connected!", GREEN)

        def recv_loop():
            try:
                for line in sock.makefile("r", encoding="utf-8", errors="replace"):
                    show(line.rstrip("\n"))
            except OSError:
                pass
            show("* disconnected from room")

        threading.Thread(target=recv_loop, daemon=True).start()

        def send(m):
            try:
                sock.sendall((m + "\n").encode("utf-8"))
                return True
            except OSError:
                return False

        chat_loop(send)
    except Exception as e:
        error(f"Join failed: {e}")
    finally:
        if sock:
            try:
                sock.close()
            except OSError:
                pass
        if tor:
            tor.stop()


# ---------------------------------------------------------------------- main
def login():
    for attempt in range(1, MAX_ATTEMPTS + 1):
        banner()
        box("A U T H E N T I C A T I O N")
        print("\n")
        user = ask("Username").strip()
        print()
        pwd = ask("Password", secret=True)
        print()
        if check_login(user, pwd):
            msg("Access granted", GREEN)
            time.sleep(0.8)
            return True
        msg(f"Invalid credentials  ({attempt}/{MAX_ATTEMPTS})", SHADOW)
        time.sleep(1.2)
    return False


def main_menu(nick):
    rows = [
        ("", ""),
        ("[1]  Host a Room", bold("[1]", GREEN) + "  Host a Room"),
        ("", ""),
        ("[2]  Join a Room", bold("[2]", GREEN) + "  Join a Room"),
        ("", ""),
        ("[3]  Exit", bold("[3]", GREEN) + "  Exit"),
        ("", ""),
    ]
    while True:
        banner()
        box("M A I N   M E N U", rows)
        print()
        center(f"Logged in as {nick}", c(f"Logged in as {nick}", DIM))
        print()
        choice = ask("Select").strip()
        if choice == "1":
            host_room(nick)
            pause()
        elif choice == "2":
            join_room(nick)
            pause()
        elif choice == "3":
            clear()
            msg("Goodbye!", DIM)
            break


def main():
    if not login():
        clear()
        msg("Too many wrong attempts. Exiting.", SHADOW)
        sys.exit(1)
    banner()
    box("S E S S I O N   S E T U P")
    print("\n")
    nick = ask("Nickname").strip()[:20] or f"anon{random.randint(100, 999)}"
    main_menu(nick)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
