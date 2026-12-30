from kernel.vfs import VFSError

HELP = """Команды EDLIN:
  L      — показать текст
  I [n]  — вставить строки перед строкой n ('.' — конец ввода)
  D n    — удалить строку n
  n      — заменить строку n
  S      — сохранить
  Q      — выход"""

def run(sh, arg):
    name = arg.strip()
    if not name:
        sh.print("Required parameter missing")
        return
    parts = sh.vfs.normalize(name, sh.cwd)
    try:
        lines = sh.vfs.read(parts).splitlines()
        new = False
    except VFSError:
        lines, new = [], True
    sh.print(("New file: " if new else "Editing: ") + sh.vfs.path_string(parts))
    sh.print("H — справка.")
    dirty = False

    def show():
        if not lines:
            sh.print("(пусто)")
        for i, l in enumerate(lines, 1):
            sh.print(f"{i:>4}: {l}")
    while True:
        try:
            c = input("*").strip()
        except (KeyboardInterrupt, EOFError):
            sh.print("")
            c = "Q"
        if not c:
            continue
        u = c.upper()
        try:
            if u == "H":
                sh.print(HELP)
            elif u == "L":
                show()
            elif u == "S":
                sh.vfs.write(parts, "\n".join(lines) + ("\n" if lines else ""))
                sh.vfs.save()
                dirty = False
                sh.print("Saved.")
            elif u == "Q":
                if dirty and input("Unsaved changes. Quit (Y/N)? ").strip().upper() != "Y":
                    continue
                return
            elif u.startswith("I"):
                rest = c[1:].strip()
                n = int(rest) if rest else len(lines) + 1
                if not 1 <= n <= len(lines) + 1:
                    sh.print("Invalid line number")
                    continue
                sh.print("Вводите строки. Одиночная '.' — конец.")
                idx = n - 1
                while True:
                    l = input(f"{idx + 1:>4}: ")
                    if l.strip() == ".":
                        break
                    lines.insert(idx, l)
                    idx += 1
                    dirty = True
            elif u.startswith("D"):
                n = int(c[1:].strip())
                if 1 <= n <= len(lines):
                    lines.pop(n - 1)
                    dirty = True
                else:
                    sh.print("Invalid line number")
            elif u.isdigit():
                n = int(u)
                if 1 <= n <= len(lines):
                    sh.print(f"{n:>4}: {lines[n - 1]}")
                    lines[n - 1] = input(f"{n:>4}: ")
                    dirty = True
                else:
                    sh.print("Invalid line number")
            else:
                sh.print("Entry error")
        except ValueError:
            sh.print("Entry error")
        except VFSError as e:
            sh.print(str(e))