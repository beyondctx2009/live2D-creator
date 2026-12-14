# live2D-creator

**English** · [繁體中文](README.zh-TW.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

Create or upgrade a Live2D avatar for **VTube Studio** from a character illustration, a layered PSD, or a written concept. This Agent Skill guides an assistant through drawing missing details, separating parts, rigging, and testing. You choose which parts should move independently.

## Animated preview

| [02 ChatGPT](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/02_GPT%E5%A8%98_%E7%99%BD%E9%BE%99%E5%A8%98) · White dragon | [03 DeepSeek](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/03_DeepSeek%E5%A8%98_%E9%B2%B8%E9%B1%BC%E5%A8%98) · Whale maid |
| :---: | :---: |
| ![02 ChatGPT White dragon](examples/WhiteDragon.webp) | ![03 DeepSeek Whale maid](examples/WhaleMaid.webp) |
| [10 Gemini](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/10_Gemini%E5%A8%98) · Star cat | [11 Claude](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/11_Claude%E5%A8%98_Anthropic) · Lady Claude |
| ![10 Gemini Star cat](examples/StarCat.webp) | ![11 Claude Lady Claude](examples/LadyClaude.webp) |

These four upper-body models were built from the supplied illustrations with PhotoCraft and PSD2Live. Each loop shows four seconds of scripted motion rendered from the exported model with Cubism Core. Only the previews are published.

Source illustrations [lmy414/ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) · Artwork by [ZipZipPipe](https://space.bilibili.com/4168597) · Original whale character by 上善无形

The Skill and scripts use the [MIT License](LICENSE). The character art is excluded. [Preview credits and terms](examples/CREDITS.md)

## Install

1. Download and extract the repository ZIP, or clone the repository.
2. Copy the entire [skills/live2d-creator](skills/live2d-creator) folder into your agent’s skills directory. Keep the folder name and its contents together.
3. In Codex, check that the file is at `~/.agents/skills/live2d-creator/SKILL.md` for personal use or `.agents/skills/live2d-creator/SKILL.md` inside a single project. Start a new session and invoke `$live2d-creator`.

## Try a request

> $live2d-creator Build a standard avatar from my illustration. Keep the glasses and the original skin tone.

> $live2d-creator Design an original pastry chef with short hair. Use Gemini to generate the artwork and focus the detailed rig on hair and hand gestures.

> $live2d-creator Upgrade this PSD. Let the left and right sweater panels move independently and keep my existing expressions.

## Choose a detail level

| Level | What moves |
| --- | --- |
| Basic | Blinking, gaze, speech, head turns, and breathing |
| Standard | Adds separate hair locks, torso movement, accessory physics, and expression hotkeys |
| Detailed | Adds pupils, catchlights, teeth, tongue, hair tips, arm joints, and clothing physics where applicable |
| Custom | Choose a starting level and specify which parts to refine or keep |

## Artwork and image generation

If your artwork is complete, skip image generation. For a new design or missing details, the assistant checks whether ChatGPT or Gemini can generate or edit images in your session. If the required tool is unavailable, it asks which alternative you prefer. You can also take a prompt to another image tool and return the result.

In a regular chat, attach the [skill instructions](skills/live2d-creator/SKILL.md) and [production guide](skills/live2d-creator/references/production.md), both written in Traditional Chinese, and ask the assistant to work in English. A chat can help plan the layers. Exporting a working model requires file access and the relevant production tools.

## Software for each step

For the bundled scripts, install the [PhotoCraft](https://github.com/storytold/photocraft) CLI to separate PSD layers and [PSD2Live](https://github.com/tsunehimatoi/psd2live) to rig and export the model. You can skip either step if you already have its output.

Use [Live2D Cubism Editor](https://www.live2d.com/en/cubism/download/editor/) to refine a model by hand. Install [VTube Studio](https://denchisoft.com/) to try the exported avatar with camera tracking and hotkeys.

## Included tools

| Tool | Requirements | Purpose |
| --- | --- | --- |
| [split.ps1](skills/live2d-creator/scripts/split.ps1) | PowerShell 7 and [PhotoCraft](https://github.com/storytold/photocraft) CLI | Split PSD layers using polygons drawn for your character |
| [Export.java](skills/live2d-creator/scripts/Export.java) | [PSD2Live](https://github.com/tsunehimatoi/psd2live) 3.8.3 on Windows and a compatible JDK | Export a base model for further rigging in the editable project |
| [vts.py](skills/live2d-creator/scripts/vts.py) | Python 3.10+ standard library | Check file references and package the runtime assets as a ZIP |

Bring your own artwork, software, and any required service accounts. Test tracking, hotkeys, and physics in VTube Studio after packaging.

## Acknowledgments

Thank you to the maintainers of [PhotoCraft](https://github.com/storytold/photocraft) and [PSD2Live](https://github.com/tsunehimatoi/psd2live) for the tools we used to build the demo models, and to lmy414 for collecting the source illustrations in [ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets).
