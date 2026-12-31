# 更新记录

## 未发布 · Linux x86_64 无窗口渲染（实验性）

- 新增 [Linux 构建与使用说明](linux/README.md)。运行 `python linux/build.py` 生成 `out/manimgl-x86_64`，支持原有的 `-w -l` 录制命令。
- 单文件 ELF 内含 CPython 3.12、ManimGL 1.7.2、Python 依赖和着色器。按需从内存加载原生扩展，无需 FUSE 和运行时解压目录。
- 通过 EGL 渲染，可使用 Mesa llvmpipe 在无显示器的 CPU 环境中运行。视频编码和公式排版使用目标机的 FFmpeg、XeLaTeX、dvisvgm 和字体。
- 新增 `sh linux/test.sh`。用独立缓存渲染 GlyphRegression 和 Orbit，检查视频尺寸和帧数。
- Windows x64 的启动器、构建命令与 [v0.1.0-alpha.2 下载](https://github.com/lightinmirror/manimgl-standalone/releases/tag/v0.1.0-alpha.2) 保持不变。
