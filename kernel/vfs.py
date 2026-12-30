import json
import time
from pathlib import Path

class VFSError(Exception):
    time.sleep(1)
    
def _now():
    return time.strftime("%m/%d/%Y %H:%M")

class VFS:
    def __init__(self, image_path: Path):
        self.image_path = Path(image_path)
        if self.image_path.exists():
            with open(self.image_path, "r", encoding="utf-8") as f:
                self.root = json.load(f)
        else:
            self.root = self._default_tree()
            self.save()

    @staticmethod
    def _dir():
        return {"type": "dir", "children": {}, "created": _now()}

    @staticmethod
    def _file(content=""):
        return {"type": "file", "content": content,
                "created": _now(), "modified": _now()}

    def _default_tree(self):
        root = self._dir()

        system = self._dir()
        system["children"]["CONFIG.SYS"] = self._file(
            "REM PY-DOS system configuration\n"
            "BOOT_SPEED=0.02\n"
            "COLOR=07\n"
            "FILES=30\n"
            "BUFFERS=20\n")
        system["children"]["AUTOEXEC.BAT"] = self._file(
            "@ECHO OFF\n"
            "CLS\n"
            "ECHO.\n"
            "ECHO   ==============================================\n"
            "ECHO    PY-DOS 1.1.2026 - Python Disk Operating System\n"
            "ECHO   ==============================================\n"
            "ECHO.\n"
            "ECHO   Type HELP to see the list of commands.\n"
            "ECHO.\n"
            "VER\n")
        root["children"]["SYSTEM"] = system
        docs = self._dir()
        docs["children"]["README.TXT"] = self._file(
            "Добро пожаловать в PY-DOS!\n\n"
            "Это псевдографическая ОС в стиле MS-DOS на Python.\n"
            "Файлы хранятся на виртуальном диске C: (disk/c_drive.json).\n\n"
            "Команды: HELP, DIR, TREE /F, CD, MD, RD, TYPE, COPY,\n"
            "MOVE, REN, DEL, COLOR, MEM, TASKLIST, FORMAT C:.\n"
            "Программы: CALC, EDLIN, SNAKE, GUESS, SYSINFO.\n"
            "Выключение: EXIT. Перезагрузка: REBOOT.\n")
        root["children"]["DOCUMENTS"] = docs
        games = self._dir()
        games["children"]["SNAKE.BAT"] = self._file("@ECHO OFF\nSNAKE\n")
        games["children"]["GUESS.BAT"] = self._file("@ECHO OFF\nGUESS\n")
        root["children"]["GAMES"] = games
        root["children"]["PROGRAMS"] = self._dir()
        return root

    @staticmethod
    def parts(path):
        p = path[2:] if path.upper().startswith("C:") else path
        return [x.upper() for x in p.replace("/", "\\").split("\\") if x]

    @staticmethod
    def path_string(parts):
        return "C:\\" + "\\".join(parts)

    def normalize(self, path, cwd):
        p = (path or "").strip().strip('"').replace("/", "\\")
        if p.upper().startswith("C:"):
            rest = p[2:]
            parts = [] if rest.startswith("\\") else self.parts(cwd)
            p = rest
        elif p.startswith("\\"):
            parts = []
            p = p[1:]
        else:
            parts = self.parts(cwd)
        for chunk in p.split("\\"):
            c = chunk.strip()
            if not c or c == ".":
                continue
            if c == "..":
                if parts:
                    parts.pop()
                continue
            parts.append(c.upper())
        return parts

    def get(self, parts):
        node = self.root
        for name in parts:
            if node["type"] != "dir" or name not in node["children"]:
                raise VFSError("Path not found")
            node = node["children"][name]
        return node

    def exists(self, parts):
        try:
            self.get(parts)
            return True
        except VFSError:
            return False

    def items(self, parts):
        node = self.get(parts)
        if node["type"] != "dir":
            raise VFSError("Invalid directory")
        return sorted(node["children"].items(),
                      key=lambda kv: (kv[1]["type"] != "dir", kv[0]))

    def read(self, parts):
        node = self.get(parts)
        if node["type"] != "file":
            raise VFSError("Access denied")
        return node["content"]

    def write(self, parts, content):
        if not parts:
            raise VFSError("Invalid path")
        parent = self.get(parts[:-1])
        if parent["type"] != "dir":
            raise VFSError("Path not found")
        name = parts[-1]
        old = parent["children"].get(name)
        if old and old["type"] == "dir":
            raise VFSError("Access denied")
        node = old if old else self._file()
        node["content"] = content
        node["modified"] = _now()
        parent["children"][name] = node

    def mkdir(self, parts):
        if not parts:
            raise VFSError("Unable to create directory")
        parent = self.get(parts[:-1])
        if parent["type"] != "dir" or parts[-1] in parent["children"]:
            raise VFSError("Unable to create directory")
        parent["children"][parts[-1]] = self._dir()

    def remove(self, parts):
        if not parts:
            raise VFSError("Access denied")
        self.get(parts)
        parent = self.get(parts[:-1])
        del parent["children"][parts[-1]]

    def copy(self, src, dst):
        node = self.get(src)
        if node["type"] != "file":
            raise VFSError("Access denied")
        if not src:
            raise VFSError("Invalid path")
        target = list(dst)
        if self.exists(dst) and self.get(dst)["type"] == "dir":
            target = dst + [src[-1]]
        if target == src:
            raise VFSError("File cannot be copied onto itself")
        self.write(target, node["content"])

    def move(self, src, dst):
        self.copy(src, dst)
        self.remove(src)

    def rename(self, parts, newname):
        if not parts:
            raise VFSError("Invalid parameter")
        self.get(parts)
        new = newname.upper()
        if any(c in new for c in "\\/:"):
            raise VFSError("Invalid parameter")
        parent = self.get(parts[:-1])
        if new in parent["children"]:
            raise VFSError("Duplicate file name")
        parent["children"][new] = parent["children"].pop(parts[-1])

    def format(self):
        self.root = self._dir()

    def stats(self):
        files = dirs = size = 0

        def walk(node):
            nonlocal files, dirs, size
            for child in node["children"].values():
                if child["type"] == "dir":
                    dirs += 1
                    walk(child)
                else:
                    files += 1
                    size += len(child["content"].encode("utf-8"))

        walk(self.root)
        return files, dirs, size

    def save(self):
        self.image_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.image_path, "w", encoding="utf-8") as f:
            json.dump(self.root, f, ensure_ascii=False, indent=1)