# 从命令行到第一帧

[首页](../README.md) · [实测](results.md) · [构建入口](../bootstrap.py)

运行 `manimgl.exe orbit.py Orbit -w -l` 时，Windows 先执行一个 C 入口。直到用户请求渲染，程序才启动随附的解释器。以下是当前分发版的实际路径。

```mermaid
flowchart TD
    A[manimgl.exe] --> B[原生入口 onefile.c]
    B -->|--version| C[打印版本后退出]
    B --> D[校验并缓存解释器 DLL]
    D --> E[CPython 3.12.10]
    E --> F[读取 EXE 尾部 ZIP]
    F --> G[加载 manimlib 和场景脚本]
    G --> H[ModernGL 与显卡驱动]
    G -->|公式| I[Tectonic 和 dvisvgm]
    I --> H
    H --> J[FFmpeg 或 Media Foundation]
    J --> K[视频]
```

## 构建机做了什么

1. [bootstrap.py](../bootstrap.py) 取得固定版本 ZIP。[build.py](../build.py) 在解包前检查 SHA-256，组装运行目录，并让 Tectonic 只使用已有缓存。输入是构建依赖，不要向 runtime 目录放入私人文件。
2. [pack.py](../pack.py) 把标准库、第三方源码、原生文件、TeX 和视频工具分类。CPython 版本影响字节码格式，所以使用发布包里的 3.12.10 执行 [optimize.py](../optimize.py)。它为 [高频模块](../hot-modules.txt) 生成字节码，保留源码，并将 909 个 TeX 资源条目整理到 ZIP 中。
3. [lean.py](../lean.py) 在打包副本上改写部分导入和相机旋转分支。补丁要求目标文本只匹配一次。更新上游版本后应重新审查这些改动，尤其是自定义相机。
4. [onefile.cmd](../onefile.cmd) 编译启动器和可选编码器，将四个核心 DLL 编入 Windows 资源。pack.py 将 ZIP 附加到启动器末尾，输出一个 EXE。

## 文件在哪里

| 内容 | 读取方式 |
|---|---|
| CPython 与运行库 | [onefile.c](../onefile.c) 使用构建标识隔离缓存，启动锁保护初始化。核心 DLL 与内嵌副本比对后复用。 |
| Python 模块 | [mgl_boot.py](../mgl_boot.py) 从 EXE 读取字节码或源码，以虚拟路径配合导入系统。直接遍历源码目录的第三方库仍可能失败。 |
| 原生扩展与资源 | 通用文件成组释放，部分扩展等到首次导入时才写出。已有组没有逐文件完整性复核。 |
| 数学公式 | 默认启动 Tectonic 和 dvisvgm。首次使用时生成独立的 resources.zip（本次构建约 36.5 MiB），同一构建复用它。避免退出时删除运行中 EXE 的硬链接。校验 SVG 时只承认能追溯到真实路径的字形别名。 |
| 视频 | 默认按需释放 FFmpeg。可选的 [mf.cpp](../mf.cpp) 通过 Windows Media Foundation 编码。 |

## 排查问题

- 启动失败时先检查用户缓存和输出目录的写权限。缓存疑似损坏时退出所有相关进程，只清理本构建对应目录。
- 设置 `MGL_SOURCE=1` 可跳过高频模块字节码。运行 `out\manimgl.exe tests\tex_regression.py GlyphRegression -w -l` 可验证缩放字形、断链和循环引用。
- [quiet.py](../quiet.py) 用于构建和测试，把子进程输出收集到终端。构建时可能长时间不打印进度。若构建中断，请保留日志，在干净目录重新构建。
- 只有打包阶段需要重跑时，可在已有完整 runtime 的仓库根目录执行 `python quiet.py python pack.py`。改变输入包后请从头构建。
