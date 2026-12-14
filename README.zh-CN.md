# live2D-creator

[English](README.md) · [繁體中文](README.zh-TW.md) · **简体中文** · [日本語](README.ja.md)

从角色立绘、分层 PSD 或文字设定开始，制作或升级适用于 **VTube Studio** 的 Live2D 虚拟形象（V 皮）。这个 Agent Skill 会引导 AI 助手补画被遮挡的区域、拆分部件、绑定并验收。你可以指定哪些部位要独立活动。

## 虚拟形象动态预览

| [02 ChatGPT](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/02_GPT%E5%A8%98_%E7%99%BD%E9%BE%99%E5%A8%98) · 白龙娘 | [03 DeepSeek](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/03_DeepSeek%E5%A8%98_%E9%B2%B8%E9%B1%BC%E5%A8%98) · 鲸鱼女仆 |
| :---: | :---: |
| ![02 ChatGPT 白龙娘](examples/WhiteDragon.webp) | ![03 DeepSeek 鲸鱼女仆](examples/WhaleMaid.webp) |
| [10 Gemini](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/10_Gemini%E5%A8%98) · 四角星猫娘 | [11 Claude](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/11_Claude%E5%A8%98_Anthropic) · 橘发大小姐 |
| ![10 Gemini 四角星猫娘](examples/StarCat.webp) | ![11 Claude 橘发大小姐](examples/LadyClaude.webp) |

这四款半身模型用原立绘拆分图层，通过 PhotoCraft 和 PSD2Live 制作。每段动图都由 Cubism Core 加载导出的模型，用预设动作渲染 4 秒循环。仅公开预览。

原图来自 [lmy414/ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) · 原画 [ZipZipPipe](https://space.bilibili.com/4168597) · 鲸鱼娘原型 上善无形

Skill 和脚本使用 [MIT 许可](LICENSE)，不涵盖角色图像。[动图署名与使用条件](examples/CREDITS.md)

## 安装

1. 下载并解压仓库 ZIP，或用 Git 克隆仓库。
2. 将 [skills/live2d-creator](skills/live2d-creator) 整个文件夹复制到 AI 助手的技能目录，保留文件夹名称和内部结构。
3. 使用 Codex 时，个人安装后的文件路径应为 `~/.agents/skills/live2d-creator/SKILL.md`。如果只在单个项目中使用，请放在该项目的 `.agents/skills/live2d-creator/SKILL.md`。打开新会话后，使用 `$live2d-creator` 调用。

## 使用示例

> $live2d-creator 用我上传的立绘做标准版 V 皮，保留眼镜和原来的肤色。

> $live2d-creator 帮我设计一个原创的短发甜点师，用 Gemini 生成立绘，做精细版，重点是头发和手势。

> $live2d-creator 升级这份 PSD，让毛衣左右两侧的衣片独立回弹，保留现有表情。

## 选择精细程度

| 等级 | 动作与效果 |
| --- | --- |
| 基础 | 眨眼、视线、说话、转头和呼吸 |
| 标准 | 增加独立发束、身体跟随、配饰摆动和表情快捷键 |
| 精细 | 根据角色特点细化瞳孔、眼神光、牙齿、舌头、发梢、手臂关节和衣物物理效果 |
| 自定义 | 选择起始等级，再指定要加强或保留的部位 |

## 立绘与图片生成

素材齐全时可以跳过图片生成。需要设计角色或补画时，助手会先确认当前的 ChatGPT 或 Gemini 能否生成或编辑图片。如果缺少必要功能，助手会询问你想改用哪个工具，也可以提供提示词，方便你在其他工具中生成图片后传回来。

在普通聊天界面中，也可以附上繁体中文的 [Skill 指令](skills/live2d-creator/SKILL.md) 和[制作手册](skills/live2d-creator/references/production.md)，请助手用简体中文规划拆件。要导出可加载的模型，运行环境还需要文件访问权限和相应的制作工具。

## 制作工具与安装

使用配套脚本拆分 PSD 图层时，请安装 [PhotoCraft](https://github.com/storytold/photocraft) CLI。自动绑定和导出模型时，请安装 [PSD2Live](https://github.com/tsunehimatoi/psd2live)。已有该步骤的成品即可跳过。

手动微调绑定可使用 [Live2D Cubism Editor](https://www.live2d.com/en/cubism/download/editor/)。要实测摄像头跟踪和快捷键，请安装 [VTube Studio](https://denchisoft.com/)。

## 配套工具

| 工具 | 运行环境 | 用途 |
| --- | --- | --- |
| [split.ps1](skills/live2d-creator/scripts/split.ps1) | PowerShell 7 和 [PhotoCraft](https://github.com/storytold/photocraft) CLI | 根据为角色绘制的多边形选区拆分 PSD 图层 |
| [Export.java](skills/live2d-creator/scripts/Export.java) | Windows 版 [PSD2Live](https://github.com/tsunehimatoi/psd2live) 3.8.3 和兼容的 JDK | 导出基础模型，后续可在可编辑的工程中细化绑定 |
| [vts.py](skills/live2d-creator/scripts/vts.py) | Python 3.10 及以上版本的标准库 | 检查文件引用，将运行所需的资源打包成 ZIP |

请自行准备角色素材、软件和所需的服务账号。打包后请在 VTube Studio 中测试跟踪、快捷键和物理效果。

## 致谢

感谢 [PhotoCraft](https://github.com/storytold/photocraft) 和 [PSD2Live](https://github.com/tsunehimatoi/psd2live) 的开发者提供拆分图层、绑定和导出工具，也感谢 lmy414 在 [ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) 整理了四款示例使用的原始立绘。
