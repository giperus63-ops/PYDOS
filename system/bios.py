import platform
import sys
import time
from tqdm import tqdm
from system import ansi

LOGO = [
    "██████╗ ██╗   ██╗       ██████╗  ██████╗ ███████╗",
    "██╔══██╗╚██╗ ██╔╝       ██╔══██╗██╔═══██╗██╔════╝",
    "██████╔╝ ╚████╔╝  █████╗██║  ██║██║   ██║███████╗",
    "██╔═══╝   ╚██╔╝   ╚════╝██║  ██║██║   ██║╚════██║",
    "██║        ██║         ██████╔╝╚██████╔╝███████║",
    "╚═╝        ╚═╝         ╚═════╝  ╚═════╝ ╚══════╝",
]

def _line(text, delay=0.08):
    print(text)
    time.sleep(delay)

def boot_sequence(kernel):
    speed = kernel.config.getfloat("BOOT_SPEED", 0.02)
    ansi.cls()
    ansi.set_color("7", "0")
    _line("PYBIOS (C) 2026 PyDOS Software Corp.")
    _line("BIOS v1.0 — Python Inside(TM)")
    print()
    _line(f"CPU : Python {platform.python_version()} Interpreter")
    for k in range(0, 65537, 4096):
        sys.stdout.write(f"\rRAM : {k:>6}K")
        sys.stdout.flush()
        time.sleep(0.012)
    print(" OK")
    _line("DRV : C: [VFS image] ............ OK")
    _line("KBD : VT100 keyboard ............ OK")
    print()
    stages = [
        ("Loading PYDOS.SYS", 36),
        ("Mounting drive C:", 28),
        ("Loading drivers", 44),
        ("Starting command shell", 22),
    ]
    for desc, total in stages:
        for _ in tqdm(range(total), desc=desc, ascii=True, ncols=72,
                      bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt}"):
            time.sleep(speed)
    print()
    for row in LOGO:
        print(ansi.paint(row, "B"))
    print(ansi.paint("       Python Disk Operating System  v" + kernel.VERSION, "7"))
    print()
    time.sleep(0.5)

def shutdown_sequence(kernel):
    ansi.set_color("7", "0")
    print()
    for desc, total in [("Saving file system", 20), ("Stopping processes", 15)]:
        for _ in tqdm(range(total), desc=desc, ascii=True, ncols=72,
                      bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt}"):
            time.sleep(0.02)
    kernel.vfs.save()
    ansi.set_color("E", "0")
    print("\n  It is now safe to turn off your computer.\n")
    ansi.reset()