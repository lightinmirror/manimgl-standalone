# Linux x86_64 无窗口版（实验性）

[项目首页](../README.md) · [更新记录](../CHANGELOG.md) · [Orbit 场景](../examples/orbit.py)

适用于没有桌面环境的 Linux 渲染机。构建产物为一个 ELF 文件 `manimgl-x86_64`，内含 CPython 3.12、ManimGL 1.7.2、Python 依赖和着色器。可以只复制这个文件、场景和素材到满足下列依赖的主机。无需安装 Python 或挂载 FUSE。

## 准备环境

验证环境为 Debian 13 x86_64、Mesa llvmpipe。目标主机需要兼容的 glibc 和系统动态库、可用的 /proc、允许可执行内存文件的 memfd 支持以及 EGL/OpenGL。FFmpeg 负责视频编码。默认公式模板使用 XeLaTeX、dvisvgm、Noto Serif CJK SC 和 DejaVu Sans。以下为 Debian 软件包参考，发行版和显卡驱动不同可能需要调整。

```sh
sudo apt-get install libegl1 libegl-mesa0 libgl1 libgl1-mesa-dri \
  libpangocairo-1.0-0 libpangoft2-1.0-0 libcairo2 libfontconfig1 \
  ffmpeg texlive-xetex texlive-latex-extra texlive-fonts-recommended \
  dvisvgm fonts-noto-cjk fonts-dejavu-core
```

构建机另需 GCC、GNU binutils、pkg-config、Pango/Cairo 开发头文件，以及含 Python.h、venv 和 libpython3.12.so.1.0 的 CPython 3.12。请提前准备好该版本的解释器，Debian 默认 Python 版本可能不同。

## 从源码构建

在仓库根目录执行。建议使用独立虚拟环境，构建脚本会收集其中的包和传递依赖。生成新版本时会替换 out 中的同名文件。

```sh
sudo apt-get install build-essential binutils pkg-config libpango1.0-dev libcairo2-dev
python3.12 -m venv .venv-linux
. .venv-linux/bin/activate
python -m pip install -r linux/requirements.txt
python linux/build.py
deactivate
```

构建脚本会运行一次 `--version`，成功后输出 `out/manimgl-x86_64`。构建不下载 Windows 运行包。发布前请复核第三方许可证和目标系统的动态库兼容性。

## 渲染与验证

```sh
chmod +x out/manimgl-x86_64
export LIBGL_ALWAYS_SOFTWARE=1
./out/manimgl-x86_64 examples/orbit.py Orbit -w -l
./out/manimgl-x86_64 tests/tex_regression.py GlyphRegression -w -l
```

默认输出到当前目录的 videos。Orbit 应显示圆周动点、正弦曲线和欧拉公式。GlyphRegression 检查多级字形引用、断链和循环引用，并显示中文和上下标。运行 `sh linux/test.sh` 可用新缓存和临时工作目录检查两个视频的尺寸与帧数。若使用 GPU，可取消 LIBGL_ALWAYS_SOFTWARE，硬件后端尚未验证。

## 加载方式与限制

- main.c 将内置解释器加载到匿名内存文件。boot.py 直接从 ELF 尾部的 ZIP 导入 Python 模块，按需打开原生扩展及随 wheel 提供的共享库。不会将整套运行时展开到磁盘。Manim、Mesa 和 TeX 仍会使用常规缓存或临时文件。
- headless.py 启用 EGL 离线渲染。支持基本 AMS 和中英文公式，默认模板与 Windows 不同。缺字时先检查字体和 XeLaTeX 安装。
- 仅验证批量录制。内置资源支持基本的 Python open 和 stat，依赖真实路径、目录枚举、额外包或多进程的场景可能需要适配。场景脚本有当前用户的执行权限，请只运行可信脚本。
- 在限制 memfd 或 /proc 的沙箱中可能无法启动。遇到 EGL 初始化错误，检查 Mesa 或 GPU 驱动。缺少共享库时请在目标系统补齐对应运行库。
