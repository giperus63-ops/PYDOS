import os
import sys
import time

if os.name == "nt":
    import msvcrt
    _ARROWS = {"H": "UP", "P": "DOWN", "K": "LEFT", "M": "RIGHT"}

    def read_key(timeout=0.0):
        deadline = None if timeout is None else time.time() + timeout
        while True:
            if msvcrt.kbhit():
                ch = msvcrt.getwch()
                if ch in ("\x00", "\xe0"):
                    return _ARROWS.get(msvcrt.getwch(), "")
                if ch == "\x1b":
                    return "ESC"
                if ch == "\x03":
                    return "CTRL_C"
                if ch == "\r":
                    return "ENTER"
                return ch
            if deadline is not None and time.time() >= deadline:
                return None
            time.sleep(0.005)

    def wait_key():
        return read_key(None)
else:
    import termios
    import tty
    import select
    _ARROWS = {"A": "UP", "B": "DOWN", "C": "RIGHT", "D": "LEFT"}

    def read_key(timeout=0.0):
        if not sys.stdin.isatty():
            return None
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            r, _, _ = select.select([fd], [], [], timeout)
            if not r:
                return None
            ch = sys.stdin.read(1)
            if ch == "\x1b":
                r2, _, _ = select.select([fd], [], [], 0.02)
                if not r2:
                    return "ESC"
                if sys.stdin.read(1) == "[":
                    return _ARROWS.get(sys.stdin.read(1), "")
                return "ESC"
            if ch == "\x03":
                return "CTRL_C"
            if ch in ("\r", "\n"):
                return "ENTER"
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)

    def wait_key():
        return read_key(None)