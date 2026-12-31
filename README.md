<div align="center">

# ManimGL Standalone

**在 Windows 上用单个 EXE 制作数学动画，也可以在 Linux x86_64 上无窗口渲染。**

ManimGL for Windows x64 and experimental headless Linux x86_64.

![Windows x64](https://img.shields.io/badge/Windows-x64-2563eb) ![ManimGL](https://img.shields.io/badge/ManimGL-1.7.2-116d60) ![Status](https://img.shields.io/badge/status-experimental-d97706)

![欧拉公式演示。圆上动点的纵坐标绘出一条正弦曲线。](assets/orbit.gif)

[Linux 使用说明](linux/README.md) · [更新记录](CHANGELOG.md) · [看动画源码](examples/orbit.py) · [构建 EXE](#构建一次) · [实现细节](docs/architecture.md) · [实测与限制](docs/results.md) · [English](docs/english.md)

</div>

## Linux x86_64 无窗口版（实验性）

适用于没有桌面环境的渲染机。单个 ELF 文件内含 CPython 3.12 和 ManimGL 1.7.2。启动时按需从内存加载原生扩展，无需 FUSE 或整包解压。目标机仍需 EGL、Pango、FFmpeg 和公式工具链。

按照 [Linux 构建说明](linux/README.md) 准备依赖并构建后，在仓库根目录运行以下命令。

```sh
./out/manimgl-x86_64 examples/orbit.py Orbit -w -l
```

## Windows x64

在自己的电脑上写完动画，换到教室或同事的电脑上，还得重新配置 Python、FFmpeg 和公式环境。这个项目把常用运行依赖装进 `manimgl.exe`。目标电脑上仍用熟悉的 `from manimlib import *` 和 `Scene`，录制视频用原有的 `-w` 参数。

**[下载 Windows x64 测试版](https://github.com/lightinmirror/manimgl-standalone/releases/tag/v0.1.0-alpha.2)** · [manimgl.exe](https://github.com/lightinmirror/manimgl-standalone/releases/download/v0.1.0-alpha.2/manimgl.exe) · [examples.zip](https://github.com/lightinmirror/manimgl-standalone/releases/download/v0.1.0-alpha.2/examples.zip)

将示例解压到 EXE 旁边，直接跳到[渲染步骤](#在另一台电脑上渲染)。无需自行编译。运行机不需要另装 Python、ManimGL、FFmpeg 或完整 TeX 发行版。首次使用会在本机缓存依赖，单文件指分发形式。项目独立于 [3Blue1Brown 的 ManimGL](https://github.com/3b1b/manim)，不适用于 Manim Community 的 `from manim import *` 脚本。

## 构建一次

仅限希望从源码构建的开发者。在 Windows x64 上准备 Python 3.11+、Visual Studio 2022 Build Tools 的 C++ 桌面开发工具和 Windows SDK。建议用 x64 Native Tools 命令行，预留至少 3 GiB 空间。从干净目录开始。

```powershell
git clone https://github.com/lightinmirror/manimgl-standalone.git
cd manimgl-standalone
python -B bootstrap.py
```

构建脚本会下载并核验 [ManimGL Portable v1.0.0](https://github.com/lightinmirror/manimgl-portable/releases/tag/v1.0.0) 的 `manimgl-selfcontained-win64.zip`。也可以提前把该文件放在仓库根目录。构建产物为 `out\manimgl.exe`。

## 在另一台电脑上渲染

把 `out\manimgl.exe` 和 [orbit.py](examples/orbit.py) 放进同一个可写文件夹，在该目录打开 PowerShell。

```powershell
.\manimgl.exe orbit.py Orbit -w -l
```

`Orbit` 是场景类名，`-w` 写出视频，`-l` 选择低分辨率。查看终端末尾的输出路径。首页 GIF 来自这个场景。想试中文与分式，可以再复制 [demo.py](examples/demo.py)，运行 `.\manimgl.exe demo.py Demo -w -l`。

alpha.2 修复了部分缩放字形误报缺失及退出时清理 TeX 硬链接的问题。可在解压示例后运行 `.\manimgl.exe tex_regression.py GlyphRegression -w -l` 验证。

想改成自己的动画？把下面的代码保存为 `hello.py`，再运行 `.\manimgl.exe hello.py Hello -w -l`。

```python
from manimlib import *

class Hello(Scene):
    def construct(self):
        ring = Circle().set_color(TEAL)
        self.play(ShowCreation(ring))
        self.play(Transform(ring, Tex(r"e^{i\pi}+1=0")))
        self.wait()
```

## 把运行时缓存放到其他盘（可选）

如果 C 盘空间有限，在 `manimgl.exe` 和 `orbit.py` 所在目录打开 PowerShell。把第一行改成你有写权限的绝对路径，最后的渲染命令可换成自己的场景。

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

程序会在 `D:\ManimGL-Cache\ManimGL-<构建标识>\` 下按需释放依赖。首次使用新目录会重新生成缓存，原目录里的文件仍会保留。以后想复用新目录，每次都用这段命令，或把它保存为 `.ps1` 脚本。

`LOCALAPPDATA` 会影响这段命令执行期间从当前 PowerShell 启动的程序及其子进程。`finally` 会在命令结束或报错后恢复原值，无需更改系统设置。

**视频输出和场景缓存单独管理。** 视频默认仍写入当前目录的 `videos`。如需指定文字和公式的计算缓存，在运行目录的 `custom_config.yml` 中添加以下配置。如果已有 `directories`，只在其下添加或修改 `cache`。

```yaml
directories:
  cache: 'D:\ManimGL-Cache\scene-cache'
```

## 带走之前

- 目标机需要 Windows x64、兼容的 OpenGL 驱动、可写的用户缓存和输出目录。脚本会执行 Python 代码，请只运行可信场景。
- 用户提供的图片、字体、数据、额外 Python 包和未收录的 TeX 宏包不会自动打包。先在目标机试渲染。
- 首次渲染按需释放组件到 `%LOCALAPPDATA%\ManimGL-<构建标识>`。alpha.1 本机默认测试累计约 312–369 MiB，alpha.2 首次使用完整 TeX 会额外缓存约 36.5 MiB 的资源包，另计视频和场景缓存。退出所有相关进程后可删除对应版本的目录，下次会重建。
- 已验证常用无声视频导出。交互预览、音轨、跨机器及完全断网使用仍需更多测试。[了解测试范围](docs/results.md)

## 从 Portable 到 Standalone

[Portable](https://github.com/lightinmirror/manimgl-portable) 提供可检查的完整环境。Standalone 把其中的解释器、Python 模块、原生扩展和渲染工具按用途重组。想知道一次 `Tex` 调用会读取哪些文件，请看[从命令行到第一帧](docs/architecture.md)。

欢迎在 [Issues](https://github.com/lightinmirror/manimgl-standalone/issues) 提交最小复现脚本、命令、Windows 版本、显卡型号和错误文本。请先去掉个人路径与敏感信息。

## 许可与致谢

沿用 [ManimGL Portable 的 MIT 许可](LICENSE) 发布本仓库自有代码。感谢 3Blue1Brown、ManimGL 和各上游项目。运行时组件分别适用其自身许可，详见[依赖与再分发说明](docs/third-party.md)。
