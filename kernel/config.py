from .vfs import VFSError

DEFAULTS = {"BOOT_SPEED": "0.02", "COLOR": "07", "FILES": "30", "BUFFERS": "20"}


class Config:
    def __init__(self, vfs):
        self.values = dict(DEFAULTS)
        try:
            content = vfs.read(vfs.normalize("C:\\SYSTEM\\CONFIG.SYS", "C:\\"))
        except VFSError:
            return
        for raw in content.splitlines():
            line = raw.strip()
            if not line or line.upper().startswith("REM") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            self.values[key.strip().upper()] = val.strip()

    def get(self, key, default=None):
        return self.values.get(key.upper(), default)

    def getfloat(self, key, default=0.0):
        try:
            return float(self.get(key, default))
        except (TypeError, ValueError):
            return default