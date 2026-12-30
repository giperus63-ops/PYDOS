import sys
try:
    import readline 
except ImportError:
    pass
from kernel.vfs import VFSError
from system import ansi
from programs import PROGRAMS
from .commands import COMMANDS


class Shell:
    def __init__(self, kernel):
        self.kernel = kernel
        self.vfs = kernel.vfs
        self.cwd = "C:\\"
        self.running = True
        self.reboot = False
        self.echo_on = True
        color = kernel.config.get("COLOR", "07")
        self.bg, self.fg = color[0], color[1]
        ansi.set_color(self.fg, self.bg)

    def print(self, text=""):
        sys.stdout.write(str(text) + "\n")

    def execute(self, line, batch_depth=0):
        line = line.strip()
        if not line:
            return
        if line.upper().startswith("CD") and len(line) > 2 and line[2] in ".\\/":
            line = "CD " + line[2:]
        tokens = line.split(None, 1)
        cmd = tokens[0].upper()
        arg = tokens[1] if len(tokens) > 1 else ""
        try:
            if cmd in COMMANDS:
                COMMANDS[cmd][0](self, arg)
            elif cmd in PROGRAMS:
                pid = self.kernel.spawn(cmd)
                try:
                    PROGRAMS[cmd][0](self, arg)
                finally:
                    self.kernel.kill(pid)
            elif len(cmd) == 2 and cmd[1] == ":":
                if cmd != "C:":
                    self.print("Invalid drive specification")
            elif cmd.endswith(".BAT") or self.vfs.exists(
                    self.vfs.normalize(cmd + ".BAT", self.cwd)):
                name = cmd if cmd.endswith(".BAT") else cmd + ".BAT"
                self.run_batch(name, batch_depth)
            else:
                self.print("Bad command or file name")
        except VFSError as e:
            self.print(str(e))
        except KeyboardInterrupt:
            self.print("^C")

    def run_batch(self, name, depth=0):
        if depth >= 8:
            self.print("Batch recursion too deep")
            return
        try:
            content = self.vfs.read(self.vfs.normalize(name, self.cwd))
        except VFSError as e:
            self.print(str(e))
            return
        for raw in content.splitlines():
            line = raw.strip()
            if not line:
                continue
            silent = line.startswith("@")
            if silent:
                line = line[1:].strip()
            if line.upper().startswith("REM"):
                continue
            if self.echo_on and not silent:
                self.print(f"{self.cwd}>{line}")
            self.execute(line, depth + 1)
            if not self.running:
                break

    def run_autoexec(self):
        if self.vfs.exists(self.vfs.normalize("C:\\SYSTEM\\AUTOEXEC.BAT", "C:\\")):
            self.run_batch("C:\\SYSTEM\\AUTOEXEC.BAT")

    def run(self):
        while self.running:
            try:
                line = input(f"{self.cwd}>")
            except KeyboardInterrupt:
                self.print("^C")
                continue
            except EOFError:
                self.running = False
                break
            self.execute(line)
            ansi.set_color(self.fg, self.bg)