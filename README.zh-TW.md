# live2D-creator

[English](README.md) · **繁體中文** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

從角色立繪、分層 PSD 或文字設定開始，製作或升級 **VTube Studio** 用的 Live2D V皮。這個 Agent Skill 會引導 AI 助手補畫遮擋區域、拆件、綁定與驗收。你可以指定哪些部位要獨立活動。

## V 皮動態預覽

| [02 ChatGPT](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/02_GPT%E5%A8%98_%E7%99%BD%E9%BE%99%E5%A8%98) · 白龍娘 | [03 DeepSeek](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/03_DeepSeek%E5%A8%98_%E9%B2%B8%E9%B1%BC%E5%A8%98) · 鯨魚女僕 |
| :---: | :---: |
| ![02 ChatGPT 白龍娘](examples/WhiteDragon.webp) | ![03 DeepSeek 鯨魚女僕](examples/WhaleMaid.webp) |
| [10 Gemini](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/10_Gemini%E5%A8%98) · 四角星貓娘 | [11 Claude](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/11_Claude%E5%A8%98_Anthropic) · 橘髮大小姐 |
| ![10 Gemini 四角星貓娘](examples/StarCat.webp) | ![11 Claude 橘髮大小姐](examples/LadyClaude.webp) |

這四款半身 V 皮以原立繪拆件，使用 PhotoCraft 和 PSD2Live 製作。每段動圖都由 Cubism Core 載入匯出的模型，以預設動作渲染 4 秒循環。僅公開預覽。

原圖來自 [lmy414/ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) · 原畫 [ZipZipPipe](https://space.bilibili.com/4168597) · 鯨魚娘原型 上善无形

Skill 和腳本採用 [MIT 授權](LICENSE)，不涵蓋角色圖像。[動圖署名與使用條件](examples/CREDITS.md)

## 安裝

1. 下載並解壓縮儲存庫 ZIP，或用 Git 複製儲存庫。
2. 將 [skills/live2d-creator](skills/live2d-creator) 整個資料夾複製到 AI 助手的技能目錄，保留資料夾名稱和內部結構。
3. 使用 Codex 時，個人安裝後應看到 `~/.agents/skills/live2d-creator/SKILL.md`。只在單一專案使用時，放在該專案的 `.agents/skills/live2d-creator/SKILL.md`。開啟新工作階段後，用 `$live2d-creator` 呼叫。

## 使用範例

> $live2d-creator 用我上傳的立繪做標準版 V皮，保留眼鏡和原本的膚色。

> $live2d-creator 幫我設計一個原創的短髮甜點師，用 Gemini 生圖，做精細版，重點是頭髮和手勢。

> $live2d-creator 升級這份 PSD，讓毛衣左右兩側的衣片獨立回彈，保留既有表情。

## 選擇細緻度

| 等級 | 動作與效果 |
| --- | --- |
| 基礎 | 眨眼、視線、說話、轉頭與呼吸 |
| 標準 | 加入分束頭髮、身體跟隨、配件擺動與表情快捷鍵 |
| 精細 | 依角色加強瞳孔、眼神光、牙齒、舌頭、髮尾、手臂關節和衣片物理 |
| 自訂 | 選擇起始等級，再指定要加強或保留的部位 |

## 立繪與生圖

已有完整素材時可以跳過生圖。需要設計角色或補畫時，助手會先確認目前的 ChatGPT 或 Gemini 能否生成或編輯圖片。若缺少必要功能，助手會詢問你想改用哪個工具，也可以提供提示詞，讓你在其他工具產圖後回傳。

在一般聊天介面，也可以附上繁體中文的 [Skill 指令](skills/live2d-creator/SKILL.md) 和[製作手冊](skills/live2d-creator/references/production.md)，請助手依照內容規劃拆件。要匯出可載入的模型，執行環境還需要檔案存取權限及對應的製作工具。

## 製作工具與安裝

使用隨附腳本拆分 PSD 圖層時，請安裝 [PhotoCraft](https://github.com/storytold/photocraft) CLI。自動綁定與匯出模型時，請安裝 [PSD2Live](https://github.com/tsunehimatoi/psd2live)。已有該步驟的成品就能跳過。

手動微調綁定可用 [Live2D Cubism Editor](https://www.live2d.com/en/cubism/download/editor/)。要實測攝影機追蹤與快捷鍵，請安裝 [VTube Studio](https://denchisoft.com/)。

## 隨附工具

| 工具 | 執行環境 | 用途 |
| --- | --- | --- |
| [split.ps1](skills/live2d-creator/scripts/split.ps1) | PowerShell 7 和 [PhotoCraft](https://github.com/storytold/photocraft) CLI | 依照為角色繪製的多邊形選區拆分 PSD 圖層 |
| [Export.java](skills/live2d-creator/scripts/Export.java) | Windows 版 [PSD2Live](https://github.com/tsunehimatoi/psd2live) 3.8.3 和相容的 JDK | 匯出基礎模型，供後續在可編輯專案中細修綁定 |
| [vts.py](skills/live2d-creator/scripts/vts.py) | Python 3.10 以上的標準函式庫 | 檢查檔案引用，將執行所需的素材打包成 ZIP |

請自備角色素材、軟體及需要的服務帳號。打包後請在 VTube Studio 實測追蹤、快捷鍵和物理效果。

## 致謝

- [PSD2Live](https://github.com/tsunehimatoi/psd2live) — Live2D 自動綁定與模型匯出
- [PhotoCraft](https://github.com/storytold/photocraft) — PSD 編輯與圖層拆分
- [ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) — 四款範例的原始立繪
