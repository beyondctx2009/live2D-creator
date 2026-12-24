# live2D-creator　[v1.8.0](https://github.com/beyondctx2009/live2D-creator/releases/tag/v1.8.0)

[English](README.md) · [繁體中文](README.zh-TW.md) · **简体中文** · [日本語](README.ja.md)

从角色立绘、分层 PSD 或文字设定开始，制作或升级适用于 **VTube Studio** 的 Live2D 虚拟形象（V 皮）。这个 Agent Skill 会引导 AI 助手补画被遮挡的区域、拆分部件、绑定并验收。你可以指定哪些部位要独立活动。

## 虚拟形象动态预览

| [02 ChatGPT](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/02_GPT%E5%A8%98_%E7%99%BD%E9%BE%99%E5%A8%98) · 白龙娘 | [03 DeepSeek](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/03_DeepSeek%E5%A8%98_%E9%B2%B8%E9%B1%BC%E5%A8%98) · 鲸鱼女仆 |
| :---: | :---: |
| ![02 ChatGPT 白龙娘](examples/WhiteDragon.webp) | ![03 DeepSeek 鲸鱼女仆](examples/WhaleMaid.webp) |
| [10 Gemini](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/10_Gemini%E5%A8%98) · 四角星猫娘 | [11 Claude](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/11_Claude%E5%A8%98_Anthropic) · 橘发大小姐 |
| ![10 Gemini 四角星猫娘](examples/StarCat.webp) | ![11 Claude 橘发大小姐](examples/LadyClaude.webp) |

这四张示例动图使用 `gpt-6.3-astra` 制作。这四款半身模型用原立绘拆分图层，通过 PhotoCraft 和 PSD2Live 制作。每段动图都由 Cubism Core 加载导出的模型，用预设动作渲染循环预览。仅公开预览。

## 安装

将这段话发给能在你电脑上安装技能的 Agent。

```text
请从以下网址为我的用户账号安装 live2d-creator 技能。
https://github.com/beyondctx2009/live2D-creator/tree/main/skills/live2d-creator
请确认整个技能文件夹已安装完成，并告诉我如何调用。
```

## 使用示例

> $live2d-creator 我要用这张立绘做半身直播，请推荐一个拆分档位，列出选项让我选。

> $live2d-creator 用我上传的立绘做标准版 V 皮，保留眼镜和原来的肤色。

> $live2d-creator 帮我设计一个原创的短发甜点师，用 Gemini 生成立绘，做精细版，重点是头发和手势。

> $live2d-creator 升级这份 PSD，让毛衣左右两侧的衣片独立回弹，保留现有表情。

## 选择精细程度

如果你还没选档，Agent 会先查看立绘或角色设定，根据用途推荐一档并说明原因。回复编号、名称或“你决定”即可，动作可以交给 Agent 设计。

| 档位 | PSD 参考层数 | 适用场景与动作 |
| --- | --- | --- |
| 1 简易 | 20–40 | 快速试做，眨眼、开闭嘴、小幅转头 |
| 2 基础 | 40–80 | 半身聊天，左右眼独立开合、视线与呼吸 |
| **3 标准** | **80–150** | **日常半身直播首选**，独立发束、身体跟随、配饰摆动和表情快捷键 |
| 4 精细 | 150–300 | 面部特写、眼神光、牙齿和舌头、手势和衣物物理效果 |
| 5 旗舰 | 300–500+ | 近景表演、大角度转头、五官联动与分段物理 |
| 6 自定义 | 按范围估算 | 选择基础档位后局部加强，例如基础版搭配精细头发 |

层数按单套角色估算。分别统计结构拆件和可动细节，另计替换手势与换装。升级前后用相同输入比较动作，不能只靠增加高光、物理组或参数提升档位。

绑定前先隐藏刘海、侧发和手，检查下方的额头、脸颊和下颌，再逐件叠回原图对照。旗舰版需保留这组检查图和动态验收记录。

制作[立体转头](skills/live2d-creator/references/turn.md)时，助手会以双眼各自的初始宽度为基准，跟踪鼻尖、嘴唇中心和下巴。先单独测试左右转头，再加入歪头、眨眼和说话。

拆分[眼睛](skills/live2d-creator/references/eyes.md)前，助手会先确认瞳孔形状，例如龙或猫的竖瞳。完成后逐帧检查眨眼，找出消失的刘海和重影。

## 服装可以单独设置

拆件档位、画质、服装设计和换装功能可以分开选。新模型默认一套衣服，袖子和饰品仍可独立摆动。需要特写时，Agent 会检查原图和导出贴图中单眼的像素宽度，并固定身体测试转头。

> 做适合特写的旗舰版。保留原来的白裙，不换装、不换色。请用同一段转头动作做前后对比。

## 立绘与图片生成

素材齐全时可以跳过图片生成。需要设计角色或补画时，助手会使用环境中任何可用的图片生成工具，例如对话内置功能、Codex、Antigravity 或本机 ComfyUI。小范围也可以直接在 PhotoCraft 等绘图软件中绘制。都找不到时会问你想用哪个工具，也可以提供提示词，方便你在其他工具中生成图片后传回来。

在普通聊天界面中，也可以附上繁体中文的 [Skill 指令](skills/live2d-creator/SKILL.md) 和[制作手册](skills/live2d-creator/references/production.md)，请助手用简体中文规划拆件。要导出可加载的模型，运行环境还需要文件访问权限和相应的制作工具。

## 制作工具与安装

使用配套脚本拆分 PSD 图层时，请安装 [PhotoCraft](https://github.com/storytold/photocraft) CLI。自动绑定和导出模型时，请安装 [PSD2Live](https://github.com/tsunehimatoi/psd2live)。已有该步骤的成品即可跳过。

手动微调绑定可使用 [Live2D Cubism Editor](https://www.live2d.com/en/cubism/download/editor/)。要实测摄像头跟踪和快捷键，请安装 [VTube Studio](https://denchisoft.com/)。

## 配套工具

| 工具 | 运行环境 | 用途 |
| --- | --- | --- |
| [split.ps1](skills/live2d-creator/scripts/split.ps1) | PowerShell 7.3+ 和 [PhotoCraft](https://github.com/storytold/photocraft) CLI | 根据为角色绘制的多边形选区拆分 PSD 图层 |
| [cutout.py](skills/live2d-creator/scripts/cutout.py) | Python 3.10+ · Pillow · NumPy · SciPy | [沿轮廓拆出衣服、发束与配件](skills/live2d-creator/references/cloth.md)，并用干净底图补上被遮住的部分 |
| [Export.java](skills/live2d-creator/scripts/Export.java) | Windows 版 [PSD2Live](https://github.com/tsunehimatoi/psd2live) 3.8.3 和兼容的 JDK | 导出基础模型，后续可在可编辑的工程中细化绑定 |
| [vts.py](skills/live2d-creator/scripts/vts.py) | Python 3.10 及以上版本的标准库 | 检查文件引用，将运行所需的资源打包成 ZIP |
| [rig_audit.py](skills/live2d-creator/scripts/rig_audit.py) | Python 3.10 及以上版本的标准库 | 比较参数 ID、物理输出、追踪输入和可选的图层清单 |
| [reveal_audit.py](skills/live2d-creator/scripts/reveal_audit.py) | Python 3.10+ · Pillow · NumPy | 检查独立底图能否覆盖指定区域。残影与色差需另行目视检查。 |
| [seam_audit.py](skills/live2d-creator/scripts/seam_audit.py) | Python 3.10+ · Pillow · NumPy | 标记连续编号 PNG 中的硬边、疑似裂缝和突变，供[逐帧复查](skills/live2d-creator/references/seams.md) |
| [motion_audit.py](skills/live2d-creator/scripts/motion_audit.py) | Python 3.10+ 标准库 | 用跟踪坐标检查接缝偏移、遮挡余量及对比视频的实际放大倍率 |
| [hair_audit.py](skills/live2d-creator/scripts/hair_audit.py) | Python 3.10+ 标准库 | [检查发束联动](skills/live2d-creator/references/hair.md)，分别测量发根、中段和发梢对转头与物理输出的响应 |
| [turn_audit.py](skills/live2d-creator/scripts/turn_audit.py) | Python 3.10+ 标准库 | [比较转头](skills/live2d-creator/references/turn.md)时的双眼宽度，以及鼻尖、嘴唇中心和下巴的位移 |
| [range_audit.py](skills/live2d-creator/scripts/range_audit.py) | Python 3.10+ · NumPy · 自备 Cubism Core | [扫过导出模型的每个参数](skills/live2d-creator/references/turn.md)，找出会突然消失或前后跳动的部件。 |
| [blink_audit.py](skills/live2d-creator/scripts/blink_audit.py) | Python 3.10+ · Pillow · NumPy | [逐帧检查眨眼](skills/live2d-creator/references/eyes.md)，找出被遮住的刘海和半透明重叠的眼睛 |
| [cloth_audit.py](skills/live2d-creator/scripts/cloth_audit.py) | Python 3.10+ 标准库 | [检查衣服与配件的摆动](skills/live2d-creator/references/cloth.md)，在你的跟踪范围内找出不动的部件、太弱的物理和整片同步的图层 |
| [rest_audit.py](skills/live2d-creator/scripts/rest_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [对比导出模型的静止画面与原稿](skills/live2d-creator/references/production.md#商用等級驗收表)，列出缺失的影子、碎片与破洞并附近拍 |
| [speck_audit.py](skills/live2d-creator/scripts/speck_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [对比新旧版的同一组姿势](skills/live2d-creator/references/production.md#還原與動態要一起過)，找出只在摆动时才出现的碎点和撕裂边缘 |
| [overlay_audit.py](skills/live2d-creator/scripts/overlay_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [检查腮红与阴影图层](skills/live2d-creator/references/hands.md)，在导出前找出硬边，以及溢到头发上的颜色 |
| [atlas_bleed.ps1](skills/live2d-creator/scripts/atlas_bleed.ps1) | Windows · PowerShell 7 | [排查缩小后的拼接黑线](skills/live2d-creator/references/atlas.md)，将边缘颜色延伸至全透明区域并另存为 PNG |

请自行准备角色素材、软件和所需的服务账号。打包后请在 VTube Studio 中测试跟踪、快捷键和物理效果。

为新模型打包时加上 `--model-version v2 --built-with current`。ZIP 内的 `live2d-creator.build.json` 记录模型版本、制作和打包所用的 Skill 版本以及 MOC3 的 SHA-256。旧模型若无制作记录，省略 `--built-with`。

## 致谢

- [PSD2Live](https://github.com/tsunehimatoi/psd2live) — Live2D 自动绑定与模型导出
- [PhotoCraft](https://github.com/storytold/photocraft) — PSD 编辑与图层拆分
- [ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) — 四款示例的原始立绘

## 许可

Skill、脚本和文档采用 [MIT 许可](LICENSE)。示例图片和动图另有[署名及使用条件](examples/CREDITS.md)。

原图来自 [lmy414/ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) · 原画 [ZipZipPipe](https://space.bilibili.com/4168597) · 鲸鱼娘原型 上善无形
