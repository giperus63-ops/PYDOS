import time
from tqdm import tqdm
from kernel.vfs import VFSError
from system import ansi, keyboard
from programs import PROGRAMS

COMMANDS = {}

def command(name, desc, usage=""):
    def deco(fn):
        COMMANDS[name] = (fn, desc, usage)
        return fn
    return deco

@command("HELP", "Список команд", "HELP [команда]")
def cmd_help(sh, arg):
    if arg.strip():
        name = arg.strip().upper()
        if name in COMMANDS:
            _, desc, usage = COMMANDS[name]
            sh.print(usage or name)
            sh.print("  " + desc)
        elif name in PROGRAMS:
            sh.print(PROGRAMS[name][1])
        else:
            sh.print("Command not found: " + name)
        return
    sh.print("Команды PY-DOS:")
    seen = set()
    for name in sorted(COMMANDS):
        fn, desc, _ = COMMANDS[name]
        if fn in seen:
            continue
        seen.add(fn)
        sh.print(f"  {name:<9} {desc}")
    sh.print("\nПрограммы:")
    for name in sorted(PROGRAMS):
        sh.print(f"  {name:<9} {PROGRAMS[name][1]}")

@command("DIR", "Содержимое каталога", "DIR [путь]")
def cmd_dir(sh, arg):
    parts = sh.vfs.normalize(arg, sh.cwd)
    sh.print(" Volume in drive C is PYDOS")
    sh.print(" Directory of " + sh.vfs.path_string(parts))
    sh.print("")
    files = dirs = total = 0
    for name, child in sh.vfs.items(parts):
        stamp = child["created"]
        if child["type"] == "dir":
            dirs += 1
            sh.print(f"{stamp}    <DIR>          {name}")
        else:
            files += 1
            size = len(child["content"].encode("utf-8"))
            total += size
            sh.print(f"{stamp}    {size:>10,}     {name}")
    _, _, disk_used = sh.vfs.stats()
    free = 33_554_432 - disk_used
    sh.print(f"{files:>9} file(s) {total:>12,} bytes")
    sh.print(f"{dirs:>9} dir(s)  {free:>12,} bytes free")

@command("CD", "Смена каталога", "CD [путь]")
def cmd_cd(sh, arg):
    if not arg.strip():
        sh.print(sh.cwd)
        return
    parts = sh.vfs.normalize(arg, sh.cwd)
    if sh.vfs.get(parts)["type"] != "dir":
        raise VFSError("Invalid directory")
    sh.cwd = sh.vfs.path_string(parts)

@command("MD", "Создать каталог", "MD имя")
def cmd_md(sh, arg):
    if not arg.strip():
        raise VFSError("Required parameter missing")
    sh.vfs.mkdir(sh.vfs.normalize(arg, sh.cwd))
    sh.vfs.save()

@command("RD", "Удалить каталог", "RD [/S] имя")
def cmd_rd(sh, arg):
    toks = arg.split()
    recursive = any(t.upper() == "/S" for t in toks)
    path = " ".join(t for t in toks if t.upper() != "/S")
    parts = sh.vfs.normalize(path, sh.cwd)
    if not parts:
        raise VFSError("Cannot remove root directory")
    cur = sh.vfs.parts(sh.cwd)
    if cur[:len(parts)] == parts:
        raise VFSError("Cannot remove current directory")
    node = sh.vfs.get(parts)
    if node["type"] != "dir":
        raise VFSError("Invalid directory")
    if node["children"]:
        if not recursive:
            raise VFSError("The directory is not empty")
        if input("Delete entire tree (Y/N)? ").strip().upper() != "Y":
            return
    sh.vfs.remove(parts)
    sh.vfs.save()

@command("TYPE", "Показать содержимое файла", "TYPE файл")
def cmd_type(sh, arg):
    if not arg.strip():
        raise VFSError("Required parameter missing")
    sh.print(sh.vfs.read(sh.vfs.normalize(arg, sh.cwd)).rstrip("\n"))

@command("DEL", "Удалить файл", "DEL файл")
def cmd_del(sh, arg):
    if not arg.strip():
        raise VFSError("Required parameter missing")
    parts = sh.vfs.normalize(arg, sh.cwd)
    if sh.vfs.get(parts)["type"] != "file":
        raise VFSError("Access denied")
    sh.vfs.remove(parts)
    sh.vfs.save()

@command("COPY", "Копировать файл", "COPY откуда куда")
def cmd_copy(sh, arg):
    toks = arg.split()
    if len(toks) < 2:
        raise VFSError("Required parameter missing")
    sh.vfs.copy(sh.vfs.normalize(toks[0], sh.cwd),
                sh.vfs.normalize(toks[1], sh.cwd))
    sh.vfs.save()
    sh.print("        1 file(s) copied")

@command("MOVE", "Переместить файл", "MOVE откуда куда")
def cmd_move(sh, arg):
    toks = arg.split()
    if len(toks) < 2:
        raise VFSError("Required parameter missing")
    sh.vfs.move(sh.vfs.normalize(toks[0], sh.cwd),
                sh.vfs.normalize(toks[1], sh.cwd))
    sh.vfs.save()

@command("REN", "Переименовать файл", "REN файл новое_имя")
def cmd_ren(sh, arg):
    toks = arg.split()
    if len(toks) < 2:
        raise VFSError("Required parameter missing")
    sh.vfs.rename(sh.vfs.normalize(toks[0], sh.cwd), toks[1])
    sh.vfs.save()

@command("TREE", "Дерево каталогов", "TREE [путь] [/F]")
def cmd_tree(sh, arg):
    toks = arg.split()
    show_files = any(t.upper() == "/F" for t in toks)
    path = " ".join(t for t in toks if t.upper() != "/F")
    parts = sh.vfs.normalize(path, sh.cwd)
    node = sh.vfs.get(parts)
    sh.print(sh.vfs.path_string(parts))

    def walk(n, prefix):
        entries = [(name, c) for name, c in sorted(n["children"].items())
                   if show_files or c["type"] == "dir"]
        for i, (name, c) in enumerate(entries):
            last = i == len(entries) - 1
            sh.print(prefix + ("└── " if last else "├── ") + name)
            if c["type"] == "dir":
                walk(c, prefix + ("    " if last else "│   "))
    walk(node, "")

@command("CLS", "Очистить экран", "CLS")
def cmd_cls(sh, arg):
    ansi.cls()

@command("VER", "Версия системы", "VER")
def cmd_ver(sh, arg):
    sh.print(f"{sh.kernel.NAME} [Version {sh.kernel.VERSION}]")
    sh.print("(C) 2026 PyDOS Software Corp. Python inside.")

@command("DATE", "Текущая дата", "DATE")
def cmd_date(sh, arg):
    sh.print("Current date is " + time.strftime("%a %m/%d/%Y"))

@command("TIME", "Текущее время", "TIME")
def cmd_time(sh, arg):
    sh.print("Current time is " + time.strftime("%H:%M:%S"))

@command("ECHO", "Вывод текста / эхо команд", "ECHO [ON|OFF|.|текст]")
def cmd_echo(sh, arg):
    a = arg.strip()
    if not a:
        sh.print(f"ECHO is {'on' if sh.echo_on else 'off'}")
    elif a.upper() == "ON":
        sh.echo_on = True
    elif a.upper() == "OFF":
        sh.echo_on = False
    elif a == ".":
        sh.print("")
    else:
        sh.print(arg)

@command("PAUSE", "Пауза до нажатия клавиши", "PAUSE")
def cmd_pause(sh, arg):
    sh.print("Press any key to continue . . .")
    keyboard.wait_key()

@command("MEM", "Сведения о памяти", "MEM")
def cmd_mem(sh, arg):
    sh.print("Memory Type        Total      Used      Free")
    sh.print("---------------  --------  --------  --------")
    sh.print("Conventional         640K       96K      544K")
    sh.print("Upper                384K      128K      256K")
    sh.print("Extended (XMS)     65,536K   16,384K   49,152K")
    sh.print("")
    sh.print("PY-DOS is running in virtual 8086 mode. 640K OK.")

@command("TASKLIST", "Список процессов", "TASKLIST")
def cmd_tasklist(sh, arg):
    pid = sh.kernel.spawn("TASKLIST")
    sh.print(f"{'PID':>5}  {'NAME':<16} {'MEM':>8}")
    sh.print("-----  ---------------- --------")
    for p, info in sorted(sh.kernel.processes.items()):
        sh.print(f"{p:>5}  {info['name']:<16} {64 + p * 37:>6}K")
    sh.kernel.kill(pid)

@command("COLOR", "Цвет: фон+текст (hex)", "COLOR 0A")
def cmd_color(sh, arg):
    a = arg.strip().upper() or sh.kernel.config.get("COLOR", "07")
    if len(a) != 2 or any(c not in "0123456789ABCDEF" for c in a):
        raise VFSError("Invalid color attribute")
    sh.bg, sh.fg = a[0], a[1]
    ansi.set_color(sh.fg, sh.bg)

@command("FORMAT", "Форматировать диск C:", "FORMAT C:")
def cmd_format(sh, arg):
    if arg.strip().upper() != "C:":
        raise VFSError("Required parameter missing")
    sh.print("WARNING: ALL DATA ON DRIVE C: WILL BE LOST!")
    if input("Proceed with Format (Y/N)? ").strip().upper() != "Y":
        return
    for _ in tqdm(range(100), desc="Formatting C:", ascii=True, ncols=70):
        time.sleep(0.02)
    sh.vfs.format()
    sh.vfs.save()
    sh.cwd = "C:\\"
    sh.print("Format complete.")

@command("EXIT", "Выключить PY-DOS", "EXIT")
def cmd_exit(sh, arg):
    sh.running = False

@command("REBOOT", "Перезагрузка", "REBOOT")
def cmd_reboot(sh, arg):
    sh.running = False
    sh.reboot = True

for _alias, _target in {"CHDIR": "CD", "MKDIR": "MD", "RMDIR": "RD",
                        "ERASE": "DEL", "RENAME": "REN"}.items():
    COMMANDS[_alias] = COMMANDS[_target]