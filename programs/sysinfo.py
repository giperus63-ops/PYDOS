import os
import platform

def run(sh, arg):
    k = sh.kernel
    files, dirs, size = sh.vfs.stats()
    rows = [
        ("OS", f"{k.NAME} {k.VERSION}"),
        ("Kernel", f"Python {platform.python_version()} "
                   f"({platform.system()} {platform.release()})"),
        ("Machine", platform.machine() or "PC"),
        ("CPU cores", str(os.cpu_count() or 1)),
        ("Uptime", k.uptime()),
        ("Disk C:", f"{files} files, {dirs} dirs, {size:,} bytes"),
        ("Conventional RAM", "640K (ought to be enough for anybody)"),
    ]
    title = "PY-DOS SYSTEM INFO"
    sh.print("╔" + "═" * 50 + "╗")
    sh.print("║" + title.center(50) + "║")
    sh.print("╚" + "═" * 50 + "╝")
    for name, val in rows:
        sh.print(f"  {name:<18} {val}")