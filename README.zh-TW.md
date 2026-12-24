# live2D-creator　[v1.8.0](https://github.com/beyondctx2009/live2D-creator/releases/tag/v1.8.0)

[English](README.md) · **繁體中文** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

從角色立繪、分層 PSD 或文字設定開始，製作或升級 **VTube Studio** 用的 Live2D V皮。這個 Agent Skill 會引導 AI 助手補畫遮擋區域、拆件、綁定與驗收。你可以指定哪些部位要獨立活動。

## V 皮動態預覽

| [02 ChatGPT](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/02_GPT%E5%A8%98_%E7%99%BD%E9%BE%99%E5%A8%98) · 白龍娘 | [03 DeepSeek](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/03_DeepSeek%E5%A8%98_%E9%B2%B8%E9%B1%BC%E5%A8%98) · 鯨魚女僕 |
| :---: | :---: |
| ![02 ChatGPT 白龍娘](examples/WhiteDragon.webp) | ![03 DeepSeek 鯨魚女僕](examples/WhaleMaid.webp) |
| [10 Gemini](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/10_Gemini%E5%A8%98) · 四角星貓娘 | [11 Claude](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/11_Claude%E5%A8%98_Anthropic) · 橘髮大小姐 |
| ![10 Gemini 四角星貓娘](examples/StarCat.webp) | ![11 Claude 橘髮大小姐](examples/LadyClaude.webp) |

這四張範例動圖使用 `gpt-6.3-astra` 製作。這四款半身 V 皮以原立繪拆件，使用 PhotoCraft 和 PSD2Live 製作。每段動圖都由 Cubism Core 載入匯出的模型，以預設動作渲染循環預覽。僅公開預覽。

## 安裝

將這段話貼給能在你電腦上安裝技能的 Agent。

```text
請從以下網址為我的使用者帳號安裝 live2d-creator 技能。
https://github.com/beyondctx2009/live2D-creator/tree/main/skills/live2d-creator
請確認整個技能資料夾已安裝完成，並告訴我如何呼叫。
```

## 使用範例

> $live2d-creator 我要用這張立繪做半身直播，請推薦一個拆件檔位，列出選項讓我選。

> $live2d-creator 用我上傳的立繪做標準版 V皮，保留眼鏡和原本的膚色。

> $live2d-creator 幫我設計一個原創的短髮甜點師，用 Gemini 生圖，做精細版，重點是頭髮和手勢。

> $live2d-creator 升級這份 PSD，讓毛衣左右兩側的衣片獨立回彈，保留既有表情。

## 選擇細緻度

如果你還沒選檔，Agent 會先看立繪或角色設定，依用途推薦一檔並說明原因。回覆編號、名稱或「你決定」即可，動作可以交給 Agent 規劃。

| 檔位 | PSD 參考層數 | 適合用途與動作 |
| --- | --- | --- |
| 1 簡易 | 20–40 | 快速試作，眨眼、開閉嘴、小幅轉頭 |
| 2 基礎 | 40–80 | 半身聊天，左右眼獨立開合、視線與呼吸 |
| **3 標準** | **80–150** | **一般半身直播首選**，髮束、身體跟隨、配件回擺與表情快捷鍵 |
| 4 精細 | 150–300 | 臉部特寫、眼神光、齒舌、手勢與衣片物理 |
| 5 旗艦 | 300–500+ | 近距離演出、大角度轉頭、五官連動與分段物理 |
| 6 自訂 | 依範圍估算 | 選基底後局部加強，例如基礎版搭配精細頭髮 |

層數以單套角色估算。分列結構拆件和可動細節，另計替換手勢與換裝。升級前後用相同輸入比較動作，不能只靠增加高光、物理群組或參數升檔。

綁定前先隱藏瀏海、側髮和手，檢查底下的額頭、臉頰和下顎，再逐件疊回原圖比對。旗艦版須保留這組檢查圖與動態驗收紀錄。

製作[立體轉頭](skills/live2d-creator/references/turn.md)時，助手會以兩眼各自的中立寬度為基準，追蹤鼻尖、唇中和下巴。先單獨測左右轉，再加入歪頭、眨眼和說話。

拆[眼睛](skills/live2d-creator/references/eyes.md)前，助手會先確認瞳孔形狀，例如龍或貓的豎瞳。完成後逐格檢查眨眼，找出消失的瀏海和雙重殘影。

## 服裝可以獨立設定

拆件檔位、畫質、服裝設計和換裝功能可以分開選。新模型預設一套衣服，袖子和飾品仍可獨立擺動。需要特寫時，Agent 會檢查原圖和匯出貼圖中單眼的像素寬度，並固定身體測試轉頭。

> 做適合特寫的旗艦版。保留原本的白裙，不換裝、不換色。請用同一段轉頭動作做前後對照。

## 立繪與生圖

已有完整素材時可以跳過生圖。需要設計角色或補畫時，助手會使用環境裡任何可用的生圖工具，例如對話內建功能、Codex、Antigravity 或本機 ComfyUI。小範圍也可以直接在 PhotoCraft 等繪圖軟體裡畫。都找不到時會問你想用哪個工具，也可以提供提示詞，讓你在其他工具產圖後回傳。

在一般聊天介面，也可以附上繁體中文的 [Skill 指令](skills/live2d-creator/SKILL.md) 和[製作手冊](skills/live2d-creator/references/production.md)，請助手依照內容規劃拆件。要匯出可載入的模型，執行環境還需要檔案存取權限及對應的製作工具。

## 製作工具與安裝

使用隨附腳本拆分 PSD 圖層時，請安裝 [PhotoCraft](https://github.com/storytold/photocraft) CLI。自動綁定與匯出模型時，請安裝 [PSD2Live](https://github.com/tsunehimatoi/psd2live)。已有該步驟的成品就能跳過。

手動微調綁定可用 [Live2D Cubism Editor](https://www.live2d.com/en/cubism/download/editor/)。要實測攝影機追蹤與快捷鍵，請安裝 [VTube Studio](https://denchisoft.com/)。

## 隨附工具

| 工具 | 執行環境 | 用途 |
| --- | --- | --- |
| [split.ps1](skills/live2d-creator/scripts/split.ps1) | PowerShell 7.3+ 和 [PhotoCraft](https://github.com/storytold/photocraft) CLI | 依照為角色繪製的多邊形選區拆分 PSD 圖層 |
| [cutout.py](skills/live2d-creator/scripts/cutout.py) | Python 3.10+ · Pillow · NumPy · SciPy | [沿輪廓拆出衣服、髮束與配件](skills/live2d-creator/references/cloth.md)，並用乾淨底圖補上被擋住的部分 |
| [Export.java](skills/live2d-creator/scripts/Export.java) | Windows 版 [PSD2Live](https://github.com/tsunehimatoi/psd2live) 3.8.3 和相容的 JDK | 匯出基礎模型，供後續在可編輯專案中細修綁定 |
| [vts.py](skills/live2d-creator/scripts/vts.py) | Python 3.10 以上的標準函式庫 | 檢查檔案引用，將執行所需的素材打包成 ZIP |
| [rig_audit.py](skills/live2d-creator/scripts/rig_audit.py) | Python 3.10 以上的標準函式庫 | 比較參數 ID、物理輸出、追蹤輸入與選填的圖層清單 |
| [reveal_audit.py](skills/live2d-creator/scripts/reveal_audit.py) | Python 3.10+ · Pillow · NumPy | 檢查獨立底圖能否覆蓋指定區域。殘影與色差另做目視檢查。 |
| [seam_audit.py](skills/live2d-creator/scripts/seam_audit.py) | Python 3.10+ · Pillow · NumPy | 標記連號 PNG 中的硬邊、疑似裂縫與突變，供[逐幀複查](skills/live2d-creator/references/seams.md) |
| [motion_audit.py](skills/live2d-creator/scripts/motion_audit.py) | Python 3.10+ 標準函式庫 | 用追蹤座標檢查接點偏移、遮擋餘量及對比影片的實際放大倍率 |
| [hair_audit.py](skills/live2d-creator/scripts/hair_audit.py) | Python 3.10+ 標準函式庫 | [檢查髮束連動](skills/live2d-creator/references/hair.md)，分開量測髮根、中段和髮尾對轉頭與物理輸出的反應 |
| [turn_audit.py](skills/live2d-creator/scripts/turn_audit.py) | Python 3.10+ 標準函式庫 | [比較轉頭](skills/live2d-creator/references/turn.md)時的兩眼寬度，以及鼻尖、唇中和下巴的位移 |
| [range_audit.py](skills/live2d-creator/scripts/range_audit.py) | Python 3.10+ · NumPy · 自備 Cubism Core | [掃過匯出模型的每個參數](skills/live2d-creator/references/turn.md)，找出會突然消失或前後跳動的部件。 |
| [blink_audit.py](skills/live2d-creator/scripts/blink_audit.py) | Python 3.10+ · Pillow · NumPy | [逐格檢查眨眼](skills/live2d-creator/references/eyes.md)，找出被蓋掉的瀏海和半透明重疊的眼睛 |
| [cloth_audit.py](skills/live2d-creator/scripts/cloth_audit.py) | Python 3.10+ 標準函式庫 | [檢查衣服與配件的擺動](skills/live2d-creator/references/cloth.md)，在你的追蹤範圍內找出不動的部件、太弱的物理和整片同步的圖層 |
| [rest_audit.py](skills/live2d-creator/scripts/rest_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [比對匯出模型的靜止畫面與原稿](skills/live2d-creator/references/production.md#商用等級驗收表)，列出缺掉的影子、碎片與破洞並附近拍 |
| [speck_audit.py](skills/live2d-creator/scripts/speck_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [比對新舊版的同一組姿勢](skills/live2d-creator/references/production.md#還原與動態要一起過)，找出只在擺動時才出現的碎點和撕裂邊緣 |
| [overlay_audit.py](skills/live2d-creator/scripts/overlay_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [檢查腮紅與陰影圖層](skills/live2d-creator/references/hands.md)，在匯出前找出硬邊，以及溢到頭髮上的顏色 |
| [atlas_bleed.ps1](skills/live2d-creator/scripts/atlas_bleed.ps1) | Windows · PowerShell 7 | [排查縮小後的拼接黑線](skills/live2d-creator/references/atlas.md)，將邊緣顏色延伸至全透明區並另存 PNG |

請自備角色素材、軟體及需要的服務帳號。打包後請在 VTube Studio 實測追蹤、快捷鍵和物理效果。

新版模型打包時加上 `--model-version v2 --built-with current`。ZIP 內的 `live2d-creator.build.json` 記錄模型版號、製作與打包所用的 Skill 版本，以及 MOC3 的 SHA-256。舊模型若無製作紀錄，省略 `--built-with`。

## 致謝

- [PSD2Live](https://github.com/tsunehimatoi/psd2live) — Live2D 自動綁定與模型匯出
- [PhotoCraft](https://github.com/storytold/photocraft) — PSD 編輯與圖層拆分
- [ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) — 四款範例的原始立繪

## 授權

Skill、腳本與文件採用 [MIT 授權](LICENSE)。範例圖片與動圖另有[署名及使用條件](examples/CREDITS.md)。

原圖來自 [lmy414/ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) · 原畫 [ZipZipPipe](https://space.bilibili.com/4168597) · 鯨魚娘原型 上善无形
