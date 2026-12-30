import sys
from pathlib import Path
try:
    import tqdm  
except ImportError:
    print("Требуется tqdm:  pip install tqdm")
    sys.exit(1)
from kernel.kernel import Kernel
from system import bios, ansi
from shell.shell import Shell

def main():
    kernel = Kernel(Path(__file__).resolve().parent)
    try:
        while True:
            bios.boot_sequence(kernel)    
            sh = Shell(kernel)
            sh.run_autoexec()               
            sh.run()                       
            if sh.reboot:                  
                continue
            break                           
    except KeyboardInterrupt:
        pass
    finally:
        bios.shutdown_sequence(kernel)
        ansi.reset()

if __name__ == "__main__":
    main()