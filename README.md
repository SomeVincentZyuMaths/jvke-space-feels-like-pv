# JVKE · this is what space feels like

[下载 V1.2 成片](https://github.com/SomeVincentZyuMaths/jvke-space-feels-like-pv/releases/download/v1.2/JVKE-this-is-what-space-feels-like-v1.2-1080p60.mp4) · [四款投稿封面](https://github.com/SomeVincentZyuMaths/jvke-space-feels-like-pv/releases/tag/v1.2) · [简体中文 SRT](subtitles/space.zh-CN.srt) · [English SRT](subtitles/space.en.srt)

| 花枝星轨 | 星夜编曲谱 |
| :---: | :---: |
| [![花枝环绕金色轨道与斜体歌名](docs/covers/01-orbit.jpg)](https://github.com/SomeVincentZyuMaths/jvke-space-feels-like-pv/releases/download/v1.2/01-orbit.jpg) | [![判定线上的钢琴和弦与三色频谱](docs/covers/02-score.jpg)](https://github.com/SomeVincentZyuMaths/jvke-space-feels-like-pv/releases/download/v1.2/02-score.jpg) |
| **黑胶唱片** | **星球倒影** |
| [![暖白唱片内页与花枝黑胶唱片](docs/covers/03-vinyl.jpg)](https://github.com/SomeVincentZyuMaths/jvke-space-feels-like-pv/releases/download/v1.2/03-vinyl.jpg) | [![星球、花枝和水面上的歌名倒影](docs/covers/04-eclipse.jpg)](https://github.com/SomeVincentZyuMaths/jvke-space-feels-like-pv/releases/download/v1.2/04-eclipse.jpg) |

点击预览可下载 1920 × 1080 的 JPG 原图。第二款取自成片 **01:16.4**，金色竖线上有六个音同时延响，底部是同一时刻的混音频谱。

## B 站投稿简介

```text
JVKE《this is what space feels like》｜星夜编曲谱

前奏里，先听钢琴，再看音条穿过金线。到 01:16.4，高低两个八度的 D、F、A 同时亮起，右下角也能看到对应的六个琴键。跟着 192 根频谱柱和双语逐词高亮，听听这首歌里藏了多少层声音。

原唱 JVKE
作曲 ZVC / Jake Lawson
中文译词 伤感咩吖
钢琴谱采用 PianoBlox Sheets 的 Hard 版，九个片段共 553 个音符与录音对齐。
https://pianoblox.com/generated/songs/this-is-what-space-feels-like-jvke/hard.json

GitHub 项目仓库
https://github.com/SomeVincentZyuMaths/jvke-space-feels-like-pv

原曲、录音、歌词、译词、封面美术及钢琴改编谱的版权归各自原作者或权利人所有。
```

## 星夜编曲谱 V1.2

1920 × 1080，60 fps。原曲约 03:03，曲末多留 4 秒展示出处。前奏用单曲封面作全幅背景，镜头缓慢平移，花枝上的光随混音变化。前奏结束后，双语歌词从画面中心靠近，英文逐词高亮，中文按对应短语高亮。

V1.2 在钢琴音条与判定线的交点加了暖金色星芒。每个音按自己的起音时间和力度亮起，延音期间留一小点柔光，松键后用 0.13 秒淡出。英文单词和中文短语的眩光沿正在唱的笔画移动，穿镜前逐渐收弱。

V1.1 的频谱从低频的橄榄绿渐变到中频的花蕊金和高频的花苞粉。钢琴采用象牙白和暖金色，四盏拍灯沿用 V1 的时序，亮起时带有星芒和余辉。歌词从中心穿镜时按运动速度加入模糊，并在接近镜头的最后几帧渐隐。音轨折叠和频谱柱也做了平滑处理。

## B 站上传字幕

按投稿语言下载 [简体中文](subtitles/space.zh-CN.srt) 或 [英文](subtitles/space.en.srt) 的原始文件，分别上传。两份 UTF-8 字幕共用 46 句人声时间轴，从 00:35.977 到 03:02.319。每句从首词起音显示到末词唱完，前奏、句间休止和片尾留空。

在项目根目录运行 `uv run --python 3.12 src/v1.2/export_subtitles.py` 可重新导出两份字幕。脚本读取 `lyric/` 下的双语 LRC、`word_times.json` 和 `zh_phrases.json`，用 `score/arrangement.npz` 里的录音时长校验时间范围。[字幕导出脚本](src/v1.2/export_subtitles.py)

## 跟着画面听

- **00:07** 先看前奏的钢琴音条和右下角键盘。通过金色竖线的音符会同步点亮对应琴键。
- **00:40.7** 第一声独立的 *Space* 在画面中心放大。人声和贝斯音高取自录音分轨，底鼓、军鼓、镲用三种记号区分。
- **01:16.4** 两个八度的 D、F、A 同时延响。高低音区各有三个发光的交点，可以对照右下角的六个琴键。
- **01:22** 快唱处，人声轨将密集的英文单词错开成两行。小字提前约 0.48 秒从播放线右侧渐显，上方双语歌词提前约 0.25 秒入场。
- **02:04.7** 可对照人声音高、伴奏和钢琴缩谱。下方 192 个频带覆盖 20 Hz 到 20 kHz，摆锤采用 146 BPM 拍点。

## 素材与时间轴

演唱 JVKE，网易云歌词标注作曲 ZVC / Jake Lawson，中文译词为伤感咩吖。音频为 320 kbps MP3，原封面为 1500 × 1500 JPEG。原曲、录音、歌词、译词、封面和改编谱的版权归各自原作者或权利人所有。[网易云音乐](https://music.163.com/song?id=2084320592) · [Apple Music](https://music.apple.com/us/song/1707404623)

网易云提供了逐行歌词。使用分离后的人声做英文强制对齐，再按乐句调整起拍和长音，并映射到中文短语。全片共 46 句、250 个英文词，快唱和混响处的词界为估计值。[人声对齐](src/analysis/align.py) · [乐句校时](src/analysis/timing.py)

钢琴音符取自 PianoBlox Sheets 的 Hard 版公开改编谱。文件标注来源为 `user-provided`，原始 MIDI 文件名为 `candidate-1-hard.mid`，未列个人编谱者。用录音与曲谱的音高分布对齐后，在以下九个时段使用了 553 个谱音。其余时间高、低音区显示分轨分析的录音谐波。[谱面](https://pianoblox.com/sheets/this-is-what-space-feels-like-jvke) · [逐音文件](https://pianoblox.com/generated/songs/this-is-what-space-feels-like-jvke/hard.json)

| 录音时间 | 录音时间 | 录音时间 |
| --- | --- | --- |
| 00:00.96–00:44.98 | 00:54.98–00:59.98 | 01:09.92–01:19.86 |
| 01:24.88–01:29.98 | 01:35.02–01:39.98 | 01:59.98–02:10.04 |
| 02:19.98–02:29.98 | 02:39.98–02:45.00 | 02:54.90–02:59.88 |

## 重新渲染

渲染需要 Windows、FFmpeg、FFprobe、uv、OpenGL、Georgia 和 Noto Serif SC。将配套录音放在 `music/space.mp3`，单曲原画放在 `cover/space.jpg`，逐音文件放在 `score/hard.json`，准备好上面的歌词及时序数据后，从项目根目录运行下列命令。渲染器会检查录音和曲谱的 SHA-256，完成后在资源管理器选中 MP4。

```powershell
uv run --python 3.12 src/v1.2/render.py
```

生成四款封面需要原画 `cover/space.jpg` 和 V1.2 成片。使用 Release 的 MP4 时，将它保存为 `output/v1.2/JVKE - this is what space feels like (V1.2 1080p60).mp4`。运行 `uv run --python 3.12 src/v1.2/covers.py`，原图写入 `output/v1.2/covers/`，小图写入 `docs/covers/`。[封面生成脚本](src/v1.2/covers.py)

[V1.2 渲染入口](src/v1.2/render.py) · [钢琴交点](src/v1.2/score.glsl) · [逐词发光](src/v1.2/lyrics.glsl) · [眩光合成](src/v1.2/reflow.glsl) · [频谱和拍灯](src/v1.2/instruments.glsl) · [原画背景与星光](src/v1.2/night.glsl) · [编曲谱分析](src/analysis/analyze.py) · [歌词校时](src/analysis/timing.py) · [V1.1 渲染入口](src/v1.1/render.py) · [V1 渲染入口](src/render.py)
