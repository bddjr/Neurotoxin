# 我是怎么用 Codex 做出《Neurotoxin》Scratch MV 的

**[在 Scratch 上看成品](https://scratch.mit.edu/projects/1453232589/) · [读完整聊天记录](docs/CHAT.md) · [看原始工作区和脚本说明](docs/BUILD.md)**

> **声明：这个仓库里的所有 Markdown 文档，包括你正在看的这篇 README，都是 AI 写的，连这段声明也是。** 我只负责跟 AI 对话。聊天记录里署名 bddjr 的话是我说的，整理成文档的活儿也交给了 AI。
>
> 借用 xQc 的说法，大意就是：你的工作是把这些东西做出来，我的工作是写些垃圾提示词。

我研究过 Scratch，但之前没有深入研究过怎么用 AI 编写 Scratch 程序。做这支 MV，主要是想验证我的一个猜想：如果我一开始不指定编程语言，AI 会不会自己想到用 Python 写脚本来生成 `.sb3` 文件？我也想借这个机会看看 GPT 6.3 Astra 到底有多强。

这只是一次个人实验，不是对模型能力的系统评测。仓库里的代码和聊天记录**仅供参考**。

为什么选[《Neurotoxin》](https://www.bilibili.com/video/BV1Znss6wErh/)？我一开始想的就是，大家都在做 `world.execute(me);`，那我就选首别的，多少得有点不一样嘛。况且那首歌我自己都听腻了。我想看看，给 AI 这首歌，它能做出什么样的 MV。

我在[第一条提示词](docs/CHAT.md#prompt-01)里提到 `world.execute(me);`，只是想拿它的 HTML 版 MV 举个例子，让 AI 在文字和图形的组合上多发挥点想象力。

我把原曲、官方 MV 和中英歌词放进同一个文件夹，让 Codex（GPT 6.3 Astra）直接生成能在原版 Scratch 里打开的 `.sb3`。每次改完，我就打开工程看效果，再告诉它哪里不对。这里公开了从第一条提示词到最后导出封面的 **6 段对话**，包括中断、误解和返工。

其实我本来没什么动力去做这支 MV。后来看 xQc 玩 voice coding 玩得那么爽，我也想试试，就动手了。当然，我没他那么多钱可以随便喊「swarm it」，所以在[让多个智能体一起干活](docs/CHAT.md#prompt-07)这件事上，我还是比较保守的。

**第一条提示词是我打字写的**，后来提修改意见时，我才偶尔用语音输入。聊天记录里还留着一些语音识别错误，比如[“注意下”被识别成了“中医夏”](docs/CHAT.md#prompt-13)。

> 观看提示：MV 有快速闪烁、高对比色切换和器官图形，可能引起不适。

<details>
<summary>点击查看作品封面</summary>

[<img src="Neurotoxin-cover.png" alt="Neurotoxin 神经毒剂，Scratch 舞台封面" width="550">](https://scratch.mit.edu/projects/1453232589/)

</details>

## 第一条提示词

> 音频照搬，画面仅参考官方。
>
> 图片SVG按照4:3比例，480x360。Scratch是有办法实现非线性动画的。注意我要你做动画而不是做PPT，一切都得动起来并且贴合这首歌的含义。

这是[最初那条消息](docs/CHAT.md#prompt-01)里的两段原话。我还指定了文件名、交付格式和测试要求：可以用 TurboWarp 测试，但作品不能依赖它特有的功能。

**AI 怎么生成 SB3？** 我在第一条提示词里提到，Codex 可以联网搜索，比如查查 `project.json` 的结构里需要包含哪些内容。我没有指定用 Python，也没有主动给 Codex 提供专用 Skills。

Codex 自己选择了用 Python 写脚本，没用 ScratchScript。它把文字和图形画成 SVG，把角色、积木和动画时间表写进 `project.json`，再连同音频打包成 SB3。点绿旗之后，负责播放的是 Scratch 积木。

想看代码，可以从 [make.py 的镜头顺序](.work/build/make.py) 开始，再看 [direction.py 怎么安排每个词的动作](.work/build/direction.py) 和 [project.py 怎么生成积木](.work/build/project.py)。

## 三次有用的返工

### 1. 卡点不准，怎样才算准？

> 卡点的位置还是没有全部纠正，应该在音频开始念某个单词的时候立刻出现。

比如第一个词 `Captivated`，歌词文件标在 8.135 秒，人声大约 7.84 秒就开始了。即使时间填对了，文字从透明或画面外入场，观众看见它时还是晚了。

Codex 分离人声，结合频谱和原片画面，整理出 [63 句、312 个单词的起止时间](.work/build/vocals.json)。接着让 Scratch 以每秒 30 帧跑完整首歌，检查每个词**第一次看得见**的时刻。实测与时间表的偏差在 17 毫秒以内；连读处的发音边界仍有估计成分。

[看我怎么提要求](docs/CHAT.md#prompt-04) · [看 Codex 怎么逐词校对](docs/CHAT.md#session-3)

### 2. 改得不如上一版，怎么办？

> 你自己和之前的版本比较吧

我原本只想让器官看起来没那么血腥，结果整幅画面的冲击力都弱了。我把旧版 SB3 发回去，Codex 在相同的 12 个时间点各截一张小图，把两个版本并排放在一起。

<details>
<summary>点击查看新旧版本对比图（左旧右新）</summary>

![同一时刻的两个版本，每组左边是旧版，右边是修改中的版本](.work/review/reference-vs-current.png)

</details>

对比之后才发现，除了器官，眼睛也缩小了，背景少了黑色衬托，歌词还淡得太早。后面几轮保留了逐词同步，把红黑对比调回来，再单独调整肺、脑和心形。

[看对比过程和后续反馈](docs/CHAT.md#prompt-45)

### 3. 不知道是哪块积木出错，也能描述问题

> 中间有一段白色背景，然后右下角是 眼睛的那一段，那个眼睛上方会闪动有一块黑色的遮罩，我不知道是什么原因。

我没给时间码。Codex 根据白底、右下角和眼睛这几个线索，找到了 00:42.47 到 00:43.52 之间四次盖住眼睛的黑色矩形。删掉遮罩后，它又回到那四个时间点检查，确认眼球动画还在。

[看定位和验证过程](docs/CHAT.md#prompt-49)

## 最后的视频也是我让 GPT 录的

SB3 做完后，我让 Codex 把它录成高度 1080 像素、每秒 30 帧的视频。第一版用 CPU 编码，录的时候我的 CPU 风扇吵得很，结果打开一看，画面还有点糊。

我就让它确认舞台 Canvas 的实际高度是不是 1080 像素，并提示它可以用英伟达 GPU 和 FFmpeg 来编码。查下来，上一版的 WebGL 绘图缓冲区已经是 1440 × 1080 了，但编码用的是 4:2:0 色度采样，细红字的边缘容易发糊。

重录时，Codex 用 RTX 3060 绘制画面，让 FFmpeg 调用 NVENC 硬件编码。它还提高了 SVG 造型的采样精度，同时导出了保留更多颜色细节的 4:4:4 版和兼容性更好的 4:2:0 版。两版都是 3 分 30 秒，共 6300 帧。

<details>
<summary>点击对比同一帧的计时器、文字和细线（左旧右新）</summary>

![重录前后的原尺寸局部对比](.work/review/1080p30-nvenc-pixelcheck.png)

</details>

[看我怎么要求重录](docs/CHAT.md#prompt-53) · [查看录制脚本](.work/player/movie.mjs) · [看封面怎么截的](docs/CHAT.md#prompt-54)

## 写在最后

要说有什么遗憾，大概就是这支 MV 发出去之后没什么流量吧。不过这也算在我意料之内。能有多少人看到，很大程度上还得看平台给不给推流。视频平台是这样，Scratch 官网和其他发布 Scratch 作品的平台也一样。

说实话，我觉得让 AI 用 Scratch 做东西没有任何意义。AI 完全可以用 HTML 做得更好。大家看惯了用 HTML 或者其他游戏引擎做出来的效果，再看这支 MV，可能就没那么震撼了。毕竟我一开始就要求它得在原版 Scratch 里跑，这确实限制了 AI 的发挥。

话是这么说，可回想一下，以前我们做 Scratch 作品，有了 Python，可能就会先用 Python 把数据处理好，再导进 Scratch；有了第三方扩展，碰上原版积木不好做的功能，可能也会借助扩展来实现。

现在有了 AI，能直接跟它说「你来帮我做个 Scratch 作品」，有多少人能经得住这个诱惑？尤其是看过 xQc 直播切片的。

反正我没忍住。我就想看看，非得让它用原版 Scratch，它到底能做到什么程度。

## 署名

- 原作：[让我的毒缓慢渗透你神经 - Neurotoxin 【Evil原创曲】](https://www.bilibili.com/video/BV1Znss6wErh/)
- Scratch 版画面：bddjr，使用 GPT 6.3 Astra 制作
- 演唱：Evil Neuro
- 作曲、编曲：Camellia（かめりあ）
- 作词：Camellia、QueenPb
- 中文译词：Zynote_

歌曲、歌词及译文的权利归各自权利人所有。仓库公开的是制作代码和对话记录，不对第三方素材另行授权。
