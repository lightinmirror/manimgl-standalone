# ManimGL Standalone

[中文](../README.md) · [Orbit source](../examples/orbit.py)

Render ManimGL 1.7.2 scenes on Windows x64 without installing Python, FFmpeg or a TeX distribution on the render machine. This independent project targets `manimlib` scripts.

**[Download the Windows x64 preview](https://github.com/lightinmirror/manimgl-standalone/releases/tag/v0.1.0-alpha.1)**. Download manimgl.exe and extract examples.zip beside it. Skip the build step to run the demo.

**Optional developer build.** Build once in a clean checkout using Python 3.11+, Visual Studio 2022 C++ Build Tools and the Windows SDK. Run `python -B bootstrap.py` from an x64 developer shell. The builder downloads and verifies the Portable v1.0.0 archive unless already present.

Copy `out\manimgl.exe` and `examples\orbit.py` into the same writable directory, then run:

```powershell
.\manimgl.exe orbit.py Orbit -w -l
```

Use a compatible OpenGL driver. The executable unpacks native dependencies on demand into `%LOCALAPPDATA%\ManimGL-<build-id>`. Bring any external scene assets. Only run trusted scripts. Silent video export has been tested locally. Interactive mode, audio, arbitrary Python packages and fully offline operation on a clean machine remain unverified.

The experimental static math host is separate from this renderer. [Dependency notes](third-party.md) · [MIT license for project code](../LICENSE)
