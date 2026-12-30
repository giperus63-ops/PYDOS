import os
import sys

def _enable_vt():
    if os.name != "nt":
        return
    os.system("")  
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(mode)):
            k.SetConsoleMode(h, mode.value | 0x0004)
    except Exception:
        pass

_enable_vt()
RESET = "\x1b[0m"
DOS_FG = {
    "0": "30", "1": "34", "2": "32", "3": "36",
    "4": "31", "5": "35", "6": "33", "7": "37",
    "8": "90", "9": "94", "A": "92", "B": "96",
    "C": "91", "D": "95", "E": "93", "F": "97",
}

def set_color(fg="7", bg="0"):
    f = DOS_FG.get(str(fg).upper(), "37")
    b = str(int(f) + 10)
    sys.stdout.write(f"\x1b[{b};{f}m")
    sys.stdout.flush()

def paint(text, fg="7", bg=None):
    f = DOS_FG.get(str(fg).upper(), "37")
    code = f"{int(f) + 10};{f}" if bg is not None else f
    return f"\x1b[{code}m{text}{RESET}"

def cls():
    sys.stdout.write("\x1b[2J\x1b[H")
    sys.stdout.flush()

def move(x, y):
    return f"\x1b[{y};{x}H"

def hide_cursor():
    sys.stdout.write("\x1b[?25l")
    sys.stdout.flush()

def show_cursor():
    sys.stdout.write("\x1b[?25h")
    sys.stdout.flush()

def reset():
    sys.stdout.write(RESET)
    sys.stdout.flush()