"""Mount-free import adapter for the embedded CPython 3.12 ZIP."""

import sys, os, zipimport, _frozen_importlib_external as ex
from native_index import deps

root = "/proc/self/exe"
archive = zipimport.zipimporter(root)
fds = {}
handles = {}


def native(n):
    if n not in fds:
        data = archive.get_data(n)
        fd = os.memfd_create("MGL-" + n.split("/")[-1], os.MFD_CLOEXEC)
        if os.write(fd, data) != len(data):
            raise OSError(n)
        fds[n] = fd
        for dep in deps[n]:
            if dep not in handles:
                import ctypes

                handles[dep] = ctypes.CDLL(native(dep))
    return "/proc/self/fd/" + str(fds[n])


class Extensions:
    @staticmethod
    def find_spec(fullname, path=None, target=None):
        for suffix in ex.EXTENSION_SUFFIXES:
            n = fullname.replace(".", "/") + suffix
            if n in deps:
                loc = native(n)
                return ex.spec_from_file_location(
                    fullname, loc, loader=ex.ExtensionFileLoader(fullname, loc)
                )


sys.meta_path.insert(0, Extensions)
import zlib
import io, builtins, stat

files = archive._files
dirs = set()
for n in files:
    while "/" in n:
        n = n.rsplit("/", 1)[0]
        dirs.add(n)
# Supply namespace package markers and avoid compiling source twice on import.
for directory in dirs:
    files.setdefault(
        directory + "/", (root + "/" + directory + "/", 0, 0, 0, 0, 0, 0, 0)
    )
orig_filename = zipimport.zipimporter.get_filename


def filename(loader, fullname):
    if loader.archive == root:
        prefix = loader.prefix + fullname.rsplit(".", 1)[-1]
        for suffix in ("/__init__.py", ".py"):
            if prefix + suffix in files:
                return root + "/" + prefix + suffix
    return orig_filename(loader, fullname)


zipimport.zipimporter.get_filename = filename


def key(path):
    if isinstance(path, int):
        return None
    p = os.fsdecode(path)
    if p.startswith(root + "/"):
        return os.path.normpath(p)[len(root) + 1 :]


realopen = builtins.open


def fopen(
    file,
    mode="r",
    buffering=-1,
    encoding=None,
    errors=None,
    newline=None,
    closefd=True,
    opener=None,
):
    path = file
    n = key(path)
    if n is None:
        return realopen(
            path, mode, buffering, encoding, errors, newline, closefd, opener
        )
    if any(x in mode for x in "wax+"):
        raise PermissionError(path)
    if n not in files:
        raise FileNotFoundError(path)
    b = io.BytesIO(archive.get_data(n))
    b.name = os.fspath(path)
    return (
        b if "b" in mode else io.TextIOWrapper(b, encoding or "utf8", errors, newline)
    )


realstat = os.stat


def vstat(path, *a, **kw):
    n = key(path)
    if n is None:
        return realstat(path, *a, **kw)
    if n in dirs:
        m, size = stat.S_IFDIR | 0o555, 0
    elif n in files:
        m, size = stat.S_IFREG | 0o444, files[n][3]
    else:
        raise FileNotFoundError(path)
    return os.stat_result((m, hash(n), 0, 1, 0, 0, size, 1, 1, 1))


os.stat = vstat
io.open = builtins.open = fopen
sys.argv[0] = sys.executable
import warnings

with warnings.catch_warnings():
    warnings.filterwarnings("ignore", category=SyntaxWarning, module=r"pydub\.utils")
    import headless
headless.main()
