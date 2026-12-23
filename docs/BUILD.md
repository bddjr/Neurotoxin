# 原始工作区与脚本说明

[返回制作笔记](../README.md) · [阅读完整对话](CHAT.md) · [观看 Scratch 定稿](https://scratch.mit.edu/projects/1453232589/)

这里保留制作时的目录结构。想了解 AI 是怎么生成 SB3 的，可以直接读下面的文件，不用配置开发环境。

## 从一句歌词到 Scratch 积木

以开头的 `Captivated` 为例：

1. **确定时间。** [英文歌词](../lyric.txt)和[中文译词](../tlyric.txt)提供整句时间；[vocals.json](../.work/build/vocals.json) 里每个数组是「英文单词、起音毫秒、收音毫秒」。[这轮对话](CHAT.md#session-3)解释了为什么需要另做一张逐词时间表。
2. **安排镜头。** [make.py](../.work/build/make.py) 按顺序调用各段动画。[direction.py](../.work/build/direction.py) 的 `sing` 和 `lyric` 决定文字怎么入场、停留和淡出；[reprise.py](../.work/build/reprise.py) 负责部分重复段落的变化。
3. **生成造型。** [score.py](../.work/build/score.py) 读取歌词、提取字体轮廓并计算动画轨道。[art.py](../.work/build/art.py) 和 [etchings.py](../.work/build/etchings.py) 用 SVG 路径画图。文字已经转成轮廓，所以观看者无需安装制作时的字体。
4. **打包。** [project.py](../.work/build/project.py) 生成舞台、角色和积木，把动画数据放进 Scratch 列表，再把 `project.json`、SVG 和原始 MP3 写入同一个 ZIP 格式的 SB3。播放时 Scratch 按计时器读取轨道。
5. **检查效果。** [verify.py](../.work/build/verify.py) 检查工程文件和单词时间点。[test.mjs](../.work/player/test.mjs) 用 Scratch VM 实际运行积木、记录舞台状态并截图。[compare-frames.ps1](../.work/review/compare-frames.ps1) 把两版同一时刻的缩略图拼成[对照图](../.work/review/reference-vs-current.png)。

## 可选：在独立副本里运行

**SB3 已定稿，不必重新生成。** 仓库不含 MP3、MP4 和 SB3。下面的命令只供研究，均在仓库副本的根目录执行。原脚本使用固定文件名，运行会覆盖副本里已有的同名输出。

### 生成和校验

制作环境为 Windows、Python 3.15.1 和 FFmpeg。请自备有权使用的原曲，放在根目录并命名为 `neurotoxin_audio.mp3`。不同版本的开头静音长度会影响同步。

确保命令行可以运行 `ffmpeg`，并核对 [score.py 中的 faces 字典](../.work/build/score.py)：脚本按文件名从 `C:/Windows/Fonts/` 加载字体，仓库不提供字体文件。下列依赖版本为本次核对时所用，建议在虚拟环境中安装。

```sh
python -m pip install fonttools==4.68.0 numpy==2.5.5
python .work/build/make.py
python .work/build/verify.py
```

生成和校验的文件名均为根目录下的 `Neurotoxin.sb3`。原版 MV 和识别模型不参与这一步。

### 抽帧和录制

原脚本使用本机 Chrome、Node.js 和 npm。安装依赖后可以抽取几个时间点，对照[第 49 条反馈](CHAT.md#prompt-49)检查眼睛上方的遮罩和左上角的计时器。

```sh
npm ci --prefix .work/player
node .work/player/test.mjs --clock --size 0.5 --times 42.49,42.8,43.11,43.42 --out example
node .work/player/movie.mjs --height 1080 --start 8 --end 9 --out .work/review/sample.mp4
```

第一条 Node 命令把截图和报告放在 `.work/player/example/`。原始测试脚本的可选参数 `--vocals` 按文字匹配，可能把还未消失的第一个 `I` 当成第二个，导致约 20 秒处误报。核对单词入场时间可结合 `verify.py` 的轨道检查。

第二条 Node 命令让 [movie.mjs](../.work/player/movie.mjs) 以 1440 × 1080、30 fps 试录一秒。去掉 `--start 8 --end 9` 可以录全曲。[最后一段会话](CHAT.md#session-6)记录了录制时遇到的内存占用和细字模糊问题。

## 音频分析实验

构建直接读取校对过的 [vocals.json](../.work/build/vocals.json)，不需要下载模型。下列脚本保留了当时尝试过的几条路线，输出不能直接替代这份时间表。

- [analyze.py](../.work/music/analyze.py)：对比原曲与参考视频音轨，分析重音和节拍。
- [align_whisper.py](../.work/music/align_whisper.py)：从 `.work/music/word-align.json` 读取逐行 JSON 转写结果，尝试将识别出的词匹配到歌词。
- [vocals.py](../.work/music/vocals.py)：分离人声并提取识别模型的输出。需要额外安装 `onnxruntime` 并在 `.work/music/` 提供 `inst3.onnx`、`lv60.onnx`、`en960.onnx`。

模型、依赖目录、虚拟环境、试验数据、自动抽帧和中间工程留在本地。公开文件的筛选规则见 [.gitignore](../.gitignore)。
