# 实测与限制

[返回首页](../README.md) · [渲染原始数据](benchmarks.json) · [静态数学实验数据](math-experiment.json)

## 渲染版

本机 Windows x64 开发构建约 247.7 MiB。用 `-w -l` 导出 854 × 480 无声视频。按顺序共用一个新建的用户缓存目录。计时包含启动和编码；缓存数字为累计依赖文件大小，未计场景缓存、视频和临时文件。

| 场景 | 配置 | 帧数 | 总耗时 | 累计缓存 |
|---|---|---:|---:|---:|
| AnimatingMethods | MathText + MF | 570 | 13.95 s | 107.4 MiB |
| 同场景再跑一次 | MathText + MF | 570 | 8.76 s | 107.4 MiB |
| FormulaProbe | MathText + MF | 15 | 4.66 s | 107.4 MiB |
| AnimatingMethods | 默认 | 570 | 18.10 s | 312.4 MiB |
| Demo | 默认 | 108 | 14.44 s | 355.5 MiB |
| OpeningManimExample | 默认 | 660 | 21.85 s | 355.5 MiB |
| RotationProbe | 默认 | 12 | 6.03 s | 369.2 MiB |

默认路径中 AnimatingMethods、Demo 与 OpeningManimExample 共 1,338 帧。各段解码为 RGB24 后的 SHA-256 均与本项目早期基线一致。这只覆盖所测三段，不能推断所有场景都逐像素一致。OpeningManimExample 使用了适配随附 TeX 宏包的版本。测试记录来自开发工作区，未包含完整的历史基线环境。

`MGL_MATH=mathtext` 为部分简单公式提供进程内排版，可能改变字形和间距。`MGL_ENCODER=mf` 启用 Windows 原生编码，细线可能损失画质。首次与重复运行的耗时不可用于推算通用加速比。

## 独立研究原型

下面两项仍在独立实验中，当前构建入口不会生成这些原型。

- **静态数学内核**。约 21.6 MiB 的实验程序内置 CPython、13 个 NumPy 扩展和两个 SciPy 变换扩展。在 19 组数值测试中，21,217 个标量通过容差对照。启动并导入 NumPy 和 Rotation 的六轮中位数约 472 ms，对照环境约 679 ms。未接入外部 BLAS 的两项矩阵测试慢约 3–4 倍。该程序不能渲染完整场景。
- **进程内 TeX**。用 Rust 接口把 TeX 输入和 XDV 输出放在内存中，经管道调用 dvisvgm。中文 Demo 的解码结果与默认版一致。仍需外部库、字体和格式缓存。
