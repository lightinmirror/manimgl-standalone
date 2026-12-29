"""Run a build/test child without Windows loader and crash dialogs."""
import ctypes
import os
import subprocess
import sys

def run(args):
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    before = k.GetErrorMode()
    mask = 0x0001 | 0x0002 | 0x8000
    k.SetErrorMode(before | mask)
    try:
        if k.GetErrorMode() & mask != mask:
            raise RuntimeError("Child error mode not available")
        proc = subprocess.run(args, creationflags=subprocess.CREATE_NO_WINDOW,
                              stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        sys.stdout.buffer.write(proc.stdout)
        if proc.returncode:
            print(f"{args[0]} failed: 0x{proc.returncode & 0xffffffff:08X}",file=sys.stderr)
        return proc.returncode
    finally:
        k.SetErrorMode(before)

if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
