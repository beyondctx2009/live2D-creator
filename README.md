# live2D-creator　[v1.8.0](https://github.com/beyondctx2009/live2D-creator/releases/tag/v1.8.0)

**English** · [繁體中文](README.zh-TW.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

Create or upgrade a Live2D avatar for **VTube Studio** from a character illustration, a layered PSD, or a written concept. This Agent Skill guides an assistant through drawing missing details, separating parts, rigging, and testing. You choose which parts should move independently.

## Animated preview

| [02 ChatGPT](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/02_GPT%E5%A8%98_%E7%99%BD%E9%BE%99%E5%A8%98) · White dragon | [03 DeepSeek](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/03_DeepSeek%E5%A8%98_%E9%B2%B8%E9%B1%BC%E5%A8%98) · Whale maid |
| :---: | :---: |
| ![02 ChatGPT White dragon](examples/WhiteDragon.webp) | ![03 DeepSeek Whale maid](examples/WhaleMaid.webp) |
| [10 Gemini](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/10_Gemini%E5%A8%98) · Star cat | [11 Claude](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/11_Claude%E5%A8%98_Anthropic) · Lady Claude |
| ![10 Gemini Star cat](examples/StarCat.webp) | ![11 Claude Lady Claude](examples/LadyClaude.webp) |

We used `gpt-6.3-astra` to create these four animated previews. These four upper-body models were built from the supplied illustrations with PhotoCraft and PSD2Live. Each loop shows scripted motion rendered from the exported model with Cubism Core. Only the previews are published.

## Install

Paste this request into an agent that can install skills on your computer.

```text
Install the live2d-creator skill for my user account from the folder below.
https://github.com/beyondctx2009/live2D-creator/tree/main/skills/live2d-creator
Verify that the full folder is installed and tell me how to invoke the skill.
```

## Try a request

> $live2d-creator I’ll use this character for waist-up streams. Recommend a detail level and let me choose.

> $live2d-creator Build a standard avatar from my illustration. Keep the glasses and the original skin tone.

> $live2d-creator Design an original pastry chef with short hair. Use Gemini to generate the artwork and focus the detailed rig on hair and hand gestures.

> $live2d-creator Upgrade this PSD. Let the left and right sweater panels move independently and keep my existing expressions.

## Choose a detail level

If you haven’t picked a level, the agent reviews your artwork or concept, recommends one level and explains why. Reply with a number or name, or say “choose for me.” You can leave the motion design to the agent.

| Level | Estimated PSD layers | Best for |
| --- | --- | --- |
| 1 Simple | 20–40 | Quick prototypes with blinks, mouth movement and small head turns |
| 2 Basic | 40–80 | Talking avatars with independent eyes, gaze and breathing |
| **3 Standard** | **80–150** | **Most waist-up streams** with separate hair locks, torso movement, swaying accessories and expression hotkeys |
| 4 Detailed | 150–300 | Close-ups, eye highlights, teeth and tongue, hand gestures and clothing physics |
| 5 Flagship | 300–500+ | Close-up performance, head turns, coordinated facial movement and layered physics |
| 6 Custom | Varies | Choose a base and refine specific parts, such as detailed hair on a basic rig |

Plan for one base look. Report structural parts and moving details separately, then list alternate gestures and outfits. Verify motion with matching inputs before and after an upgrade. Extra highlights, physics groups or parameters alone cannot establish a quality tier.

Before rigging, hide the fringe, side locks and hands. Check the forehead, cheeks and jaw underneath, then restore each part and compare with the original. For a flagship build, keep these images with the motion review.

For [head turns](skills/live2d-creator/references/turn.md), the agent checks each eye against its own resting width and tracks the nose, mouth and chin. It tests left and right turns in isolation before adding head tilt, blinking and speech.

Before splitting the [eyes](skills/live2d-creator/references/eyes.md), the agent confirms the pupil shape, such as vertical slits for a dragon or cat. It then steps through each blink to catch missing hair and double images.

## Choose the outfit separately

Choose rig detail, image quality, clothing design and outfit switching independently. New models keep one outfit by default. Sleeves and accessories can still move. For close-ups, the agent checks how many pixels each eye gets in the source and the exported texture, then tests head turns with the torso held still.

> Build a flagship rig for close-ups. Keep the original white dress with no outfit or color switches. Show a side-by-side head turn.

## Artwork and image generation

If your artwork is complete, skip image generation. For a new design or missing details, the assistant uses any image tool available to it, such as the one built into your chat, Codex, Antigravity or a local ComfyUI. It can also paint small areas in PhotoCraft or another editor. If nothing suitable is available, it asks which tool you want to use. You can also take a prompt to another image tool and return the result.

In a regular chat, attach the [skill instructions](skills/live2d-creator/SKILL.md) and [production guide](skills/live2d-creator/references/production.md), both written in Traditional Chinese, and ask the assistant to work in English. A chat can help plan the layers. Exporting a working model requires file access and the relevant production tools.

## Software for each step

For the bundled scripts, install the [PhotoCraft](https://github.com/storytold/photocraft) CLI to separate PSD layers and [PSD2Live](https://github.com/tsunehimatoi/psd2live) to rig and export the model. You can skip either step if you already have its output.

Use [Live2D Cubism Editor](https://www.live2d.com/en/cubism/download/editor/) to refine a model by hand. Install [VTube Studio](https://denchisoft.com/) to try the exported avatar with camera tracking and hotkeys.

## Included tools

| Tool | Requirements | Purpose |
| --- | --- | --- |
| [split.ps1](skills/live2d-creator/scripts/split.ps1) | PowerShell 7.3+ and [PhotoCraft](https://github.com/storytold/photocraft) CLI | Split PSD layers using polygons drawn for your character |
| [cutout.py](skills/live2d-creator/scripts/cutout.py) | Python 3.10+ · Pillow · NumPy · SciPy | [Cut clothing, hair and ornaments along their outlines](skills/live2d-creator/references/cloth.md) and fill what they covered from clean background plates |
| [Export.java](skills/live2d-creator/scripts/Export.java) | [PSD2Live](https://github.com/tsunehimatoi/psd2live) 3.8.3 on Windows and a compatible JDK | Export a base model for further rigging in the editable project |
| [vts.py](skills/live2d-creator/scripts/vts.py) | Python 3.10+ standard library | Check file references and package the runtime assets as a ZIP |
| [rig_audit.py](skills/live2d-creator/scripts/rig_audit.py) | Python 3.10+ standard library | Compare parameter IDs, physics outputs, tracking inputs and optional layer inventories |
| [reveal_audit.py](skills/live2d-creator/scripts/reveal_audit.py) | Python 3.10+ · Pillow · NumPy | Check whether an isolated backing covers every required pixel. Inspect the artwork separately for ghosting and color changes. |
| [seam_audit.py](skills/live2d-creator/scripts/seam_audit.py) | Python 3.10+ · Pillow · NumPy | Flag sharp color boundaries, possible gaps and sudden changes in numbered PNG frames for [visual review](skills/live2d-creator/references/seams.md) |
| [motion_audit.py](skills/live2d-creator/scripts/motion_audit.py) | Python 3.10+ standard library | Use tracked points to check seam alignment, overlap and the actual zoom in comparison videos |
| [hair_audit.py](skills/live2d-creator/scripts/hair_audit.py) | Python 3.10+ standard library | [Check hair motion](skills/live2d-creator/references/hair.md) with separate head turns and physics outputs at the roots, midsections and tips |
| [turn_audit.py](skills/live2d-creator/scripts/turn_audit.py) | Python 3.10+ standard library | [Compare head turns](skills/live2d-creator/references/turn.md) using recorded eye widths and nose, mouth and chin positions |
| [range_audit.py](skills/live2d-creator/scripts/range_audit.py) | Python 3.10+ · NumPy · your own Cubism Core | [Sweep every parameter](skills/live2d-creator/references/turn.md) of the exported model for parts that suddenly vanish or change places. |
| [blink_audit.py](skills/live2d-creator/scripts/blink_audit.py) | Python 3.10+ · Pillow · NumPy | [Check blinks](skills/live2d-creator/references/eyes.md) frame by frame for covered hair and overlapping half-transparent eyes |
| [cloth_audit.py](skills/live2d-creator/scripts/cloth_audit.py) | Python 3.10+ standard library | [Check clothing motion](skills/live2d-creator/references/cloth.md) within your own tracking range for stiff parts, weak physics and layers that move as one |
| [rest_audit.py](skills/live2d-creator/scripts/rest_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [Compare the exported model at rest with the drawing](skills/live2d-creator/references/production.md#商用等級驗收表) and list lost shadows, scraps and holes with close-ups |
| [speck_audit.py](skills/live2d-creator/scripts/speck_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [Compare two versions in the same poses](skills/live2d-creator/references/production.md#還原與動態要一起過) and find specks and torn edges that only appear in motion |
| [overlay_audit.py](skills/live2d-creator/scripts/overlay_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [Check blush and shade overlays](skills/live2d-creator/references/hands.md) for hard rims before export and for color that spills onto the hair |
| [atlas_bleed.ps1](skills/live2d-creator/scripts/atlas_bleed.ps1) | Windows · PowerShell 7 | [Check dark seams at stream size](skills/live2d-creator/references/atlas.md) and extend edge colors into fully transparent pixels in a new PNG |

Bring your own artwork, software, and any required service accounts. Test tracking, hotkeys, and physics in VTube Studio after packaging.

Versioned ZIPs include `live2d-creator.build.json` with the model version, the Skill versions used to create and package it, and a SHA-256 checksum of the MOC3. To record the current Skill as the creator of a new model, add `--model-version v2 --built-with current` to the ZIP command. For an older model of unknown origin, omit `--built-with`.

## Acknowledgments

- [PSD2Live](https://github.com/tsunehimatoi/psd2live) — Automatic Live2D rigging and model export
- [PhotoCraft](https://github.com/storytold/photocraft) — PSD editing and layer separation
- [ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) — Source illustrations for the four previews

## License

The [MIT License](LICENSE) covers the Skill, scripts, and documentation. The preview artwork has [separate credits and terms](examples/CREDITS.md).

Source illustrations [lmy414/ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) · Artwork by [ZipZipPipe](https://space.bilibili.com/4168597) · Original whale character by 上善无形
