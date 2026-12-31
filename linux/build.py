"""Build the Linux ELF from the running CPython and its installed wheels."""

import ast
import importlib.metadata as md
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import zipfile

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "out" / "manimgl-x86_64"


def collect():
    std = Path(sysconfig.get_path("stdlib"))
    files = {}
    for p in sorted(std.rglob("*")):
        rel = p.relative_to(std)
        if set(rel.parts).intersection(
            {
                "site-packages",
                "dist-packages",
                "__pycache__",
                "test",
                "idlelib",
                "ensurepip",
            }
        ) or rel.parts[0].startswith("config-"):
            continue
        if p.is_file() and p.suffix != ".pyc":
            files[rel.as_posix().removeprefix("lib-dynload/")] = p
    versions = {}

    def add(name):
        name = canonicalize_name(name)
        if name in versions:
            return
        d = md.distribution(name)
        versions[name] = d.version
        for f in d.files or []:
            if (
                f.is_absolute()
                or ".." in f.parts
                or "__pycache__" in f.parts
                or f.suffix == ".pyc"
                or f.name == "direct_url.json"
            ):
                continue
            src = Path(d.locate_file(f))
            if src.is_file():
                files[str(f)] = src
        for spec in d.requires or []:
            req = Requirement(spec)
            if not req.marker or req.marker.evaluate({"extra": ""}):
                add(req.name)

    for package in ("manimgl", "setuptools", "typing_extensions", "packaging"):
        add(package)
    if versions["manimgl"] != "1.7.2":
        raise RuntimeError("Install linux/requirements.txt")
    return files, versions


def dependency_index(files):
    """Resolve private wheel libraries before loading their extension modules."""
    libs = {p.name: n for n, p in files.items() if ".libs/" in n}
    deps = {}
    for n, p in files.items():
        if not re.search(r"\.so($|\.)", n):
            continue
        data = subprocess.check_output(
            ["readelf", "-d", p], text=True, env=dict(os.environ, LC_ALL="C")
        )
        deps[n] = [
            libs[x] for x in re.findall(r"NEEDED.*?\[(.*?)\]", data) if x in libs
        ]
    return deps


def payload(path):
    files, versions = collect()
    # Reuse the Windows glyph resolver without running the Windows bootstrap.
    source = (ROOT / "mgl_boot.py").read_text(encoding="utf8")
    func = next(
        node
        for node in ast.parse(source).body
        if isinstance(node, ast.FunctionDef) and node.name == "defined_glyphs"
    )
    with zipfile.ZipFile(
        path, "a", compression=zipfile.ZIP_DEFLATED, compresslevel=1
    ) as z:
        z.writestr(
            "native_index.py",
            "deps=" + repr(dependency_index(files)),
            compress_type=zipfile.ZIP_STORED,
        )
        z.writestr("glyphs.py", ast.get_source_segment(source, func) + "\n")
        for n, p in files.items():
            if n == "manimlib/__init__.py":
                # Avoid pkg_resources probing the host for the bundled distribution.
                code = (
                    p.read_text(encoding="utf8")
                    .replace("import pkg_resources\n", "")
                    .replace(
                        'pkg_resources.get_distribution("manimgl").version',
                        repr(versions["manimgl"]),
                    )
                )
                z.writestr(n, code)
            else:
                # The bootstrap needs these before zlib can load.
                stored = n.startswith(("encodings/", "zlib."))
                z.write(
                    p,
                    n,
                    compress_type=zipfile.ZIP_STORED
                    if stored
                    else zipfile.ZIP_DEFLATED,
                )
        z.write(HERE / "headless.py", "headless.py")
        z.writestr("project/versions.json", json.dumps(versions, indent=2))
        for n in [
            "LICENSE",
            "examples/orbit.py",
            "tests/tex_regression.py",
            "linux/build.py",
            "linux/boot.py",
            "linux/main.c",
            "linux/requirements.txt",
            "linux/README.md",
        ]:
            z.write(ROOT / n, "project/" + n)


def main():
    if (
        sys.platform != "linux"
        or platform.machine() != "x86_64"
        or sys.version_info[:2] != (3, 12)
        or sys.implementation.name != "cpython"
    ):
        sys.exit("Use Linux x86_64 and CPython 3.12")
    lib = Path(sys.base_prefix) / "lib/libpython3.12.so.1.0"
    if not lib.is_file():
        lib = Path(sysconfig.get_config_var("LIBDIR")) / "libpython3.12.so.1.0"
    if not lib.is_file():
        sys.exit(f"Missing {lib}. Use a shared CPython build.")
    OUT.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT.parent) as tmp:
        stage = Path(tmp)
        shutil.copyfile(lib, stage / "libpython.so")
        (stage / "boot.inc").write_text(
            json.dumps((HERE / "boot.py").read_text(encoding="utf8"))
        )
        exe = stage / OUT.name
        subprocess.run(
            ["gcc", "-O2", "-I.", str(HERE / "main.c"), "-o", str(exe), "-ldl"],
            cwd=stage,
            check=True,
        )
        payload(exe)
        subprocess.run([exe, "--version"], cwd=stage, check=True)
        exe.replace(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
