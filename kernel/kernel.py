import time
from pathlib import Path
from .vfs import VFS
from .config import Config


class Kernel:
    NAME = "PY-DOS"
    VERSION = "1.0.2026"

    def __init__(self, base_dir):
        self.base_dir = Path(base_dir)
        self.vfs = VFS(self.base_dir / "disk" / "c_drive.json")
        self.config = Config(self.vfs)
        self.boot_time = time.time()
        self._next_pid = 2
        self.processes = {0: {"name": "SYSTEM"}, 1: {"name": "SHELL.EXE"}}

    def spawn(self, name):
        pid = self._next_pid
        self._next_pid += 1
        self.processes[pid] = {"name": name + ".EXE"}
        return pid

    def kill(self, pid):
        self.processes.pop(pid, None)

    def uptime(self):
        s = int(time.time() - self.boot_time)
        return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"