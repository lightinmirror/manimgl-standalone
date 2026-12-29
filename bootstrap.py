"""Build from a pinned public Portable archive. Run with Python 3.11+."""
import hashlib
import os
from pathlib import Path
import sys
import urllib.request

from build import ARCHIVE, DIGEST, ROOT
from quiet import run

URL = "https://github.com/lightinmirror/manimgl-portable/releases/download/v1.0.0/" + ARCHIVE.name

def check(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise SystemExit(f"Unexpected SHA-256 for {path}. Check the v1.0.0 asset.")

def main():
    os.chdir(ROOT)
    if (ROOT / "runtime").exists():
        raise SystemExit("Use a fresh checkout, or run python quiet.py python pack.py to repack an existing runtime.")
    if not ARCHIVE.exists():
        print("Downloading", URL, flush=True)
        tmp = ARCHIVE.with_suffix(".zip.part")
        urllib.request.urlretrieve(URL, tmp)
        check(tmp)
        tmp.replace(ARCHIVE)
    check(ARCHIVE)
    for script in ("build.py", "pack.py"):
        if run([sys.executable, "-E", "-s", "-B", script]):
            raise SystemExit(f"{script} failed")
    sys.exit(run([str(ROOT / "out/manimgl.exe"), "--version"]))

if __name__ == "__main__":
    main()
