# ManimGL Standalone

[中文](../README.md) · [Orbit source](../examples/orbit.py)

**Experimental Linux x86_64** · [Build instructions](../linux/README.md) · [Changes](../CHANGELOG.md)

For headless rendering, use a shared CPython 3.12 build with headers, GCC, binutils and the Pango/Cairo development packages. Install dependencies in a clean virtual environment and run from the repository root.

```sh
python -m pip install -r linux/requirements.txt
python linux/build.py
./out/manimgl-x86_64 examples/orbit.py Orbit -w -l
sh linux/test.sh
```

The ELF bundles Python and loads native extensions on demand through Linux memory files. It needs /proc, executable memfd support, compatible system libraries, Pango, EGL and FFmpeg. Formula rendering uses system XeLaTeX, dvisvgm, Noto Serif CJK SC and DejaVu Sans. No FUSE mount or runtime extraction directory is required. Scene output, temporary files and normal caches still use disk.

## Windows x64

Render ManimGL 1.7.2 scenes on Windows x64 without installing Python, FFmpeg or a TeX distribution on the render machine. This independent project targets `manimlib` scripts.

**[Download the Windows x64 preview](https://github.com/lightinmirror/manimgl-standalone/releases/tag/v0.1.0-alpha.2)**. Download manimgl.exe and extract examples.zip beside it. Skip the build step to run the demo.

**Optional developer build.** Build once in a clean checkout using Python 3.11+, Visual Studio 2022 C++ Build Tools and the Windows SDK. Run `python -B bootstrap.py` from an x64 developer shell. The builder downloads and verifies the Portable v1.0.0 archive unless already present.

Copy `out\manimgl.exe` and `examples\orbit.py` into the same writable directory, then run:

```powershell
.\manimgl.exe orbit.py Orbit -w -l
```

Use a compatible OpenGL driver. The executable unpacks native dependencies on demand into `%LOCALAPPDATA%\ManimGL-<build-id>`. Bring any external scene assets. Only run trusted scripts. Silent video export has been tested locally. Interactive mode, audio, arbitrary Python packages and fully offline operation on a clean machine remain unverified.

## Move the runtime cache to another drive (optional)

Open PowerShell in the folder containing `manimgl.exe` and `orbit.py`. Set a writable absolute path on the first line and substitute your scene command as needed.

```powershell
$cacheRoot = 'D:\ManimGL-Cache'
New-Item -ItemType Directory -Path $cacheRoot -Force -ErrorAction Stop | Out-Null
$previous = $env:LOCALAPPDATA
try {
    $env:LOCALAPPDATA = $cacheRoot
    .\manimgl.exe orbit.py Orbit -w -l
} finally {
    $env:LOCALAPPDATA = $previous
}
```

Dependencies are unpacked into `D:\ManimGL-Cache\ManimGL-<build-id>\`. A new location starts with a fresh cache. Existing files stay in the old location. Run this block each time or save it as a `.ps1` script to reuse the new location.

The temporary `LOCALAPPDATA` value applies to programs started from this shell during the block and their children. The `finally` block restores the original value even on error.

Videos still default to `videos` in the working directory. To set the text and formula cache separately, add the following to `custom_config.yml` in the working directory. If `directories` already exists, update only its `cache` entry.

```yaml
directories:
  cache: 'D:\ManimGL-Cache\scene-cache'
```

The experimental static math host is separate from this renderer. [Dependency notes](third-party.md) · [MIT license for project code](../LICENSE)
