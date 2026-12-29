# 来源与再分发

本仓库提供构建脚本、启动器、演示和技术资料。示例 demo.py 来自同作者的 [ManimGL Portable](https://github.com/lightinmirror/manimgl-portable)，沿用其 MIT 声明。Orbit 是为此项目制作的场景，首页 GIF 由它渲染。

构建输入为 [Portable v1.0.0](https://github.com/lightinmirror/manimgl-portable/releases/tag/v1.0.0) 的 `manimgl-selfcontained-win64.zip`。

SHA-256 为 `7a684cdcbe906c4fc55a1f4b0611f4cbf3d18c2a414bede5736d70ced11dffbe`。

第三方组件包括 [ManimGL](https://github.com/3b1b/manim)、[CPython](https://github.com/python/cpython)、[Tectonic](https://github.com/tectonic-typesetting/tectonic)、[dvisvgm](https://github.com/mgieseki/dvisvgm)、[FFmpeg](https://ffmpeg.org/)、Python 包与字体。完整组件说明见[输入项目清单](https://github.com/lightinmirror/manimgl-portable/blob/v1.0.0/THIRD-PARTY.md)。

本仓库的 MIT 许可仅适用于自有代码。构建后请查阅 runtime/THIRD-PARTY.md、runtime/LICENSES 和各包的 dist-info 许可文件。公开分发生成的二进制之前，需逐项核对第三方条款，尤其是 FFmpeg 和 dvisvgm 对应版本的源代码、构建信息和许可材料。
