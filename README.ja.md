# live2D-creator

[English](README.md) · [繁體中文](README.zh-TW.md) · [简体中文](README.zh-CN.md) · **日本語**

キャラクターの立ち絵、レイヤー分け済みの PSD、または文章で書いた設定から、**VTube Studio** 用の Live2D モデルを制作・改修するための Agent Skill です。AI アシスタントが、隠れた部分の描き足しからパーツ分け、モデリング、動作確認までをサポートします。個別に動かしたいパーツも指定できます。

## モデルの動作プレビュー

| [02 ChatGPT](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/02_GPT%E5%A8%98_%E7%99%BD%E9%BE%99%E5%A8%98) · 白龍娘 | [03 DeepSeek](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/03_DeepSeek%E5%A8%98_%E9%B2%B8%E9%B1%BC%E5%A8%98) · クジラのメイド |
| :---: | :---: |
| ![02 ChatGPT 白龍娘](examples/WhiteDragon.webp) | ![03 DeepSeek クジラのメイド](examples/WhaleMaid.webp) |
| [10 Gemini](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/10_Gemini%E5%A8%98) · 四つ星の猫娘 | [11 Claude](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/11_Claude%E5%A8%98_Anthropic) · オレンジ髪のお嬢様 |
| ![10 Gemini 四つ星の猫娘](examples/StarCat.webp) | ![11 Claude オレンジ髪のお嬢様](examples/LadyClaude.webp) |

元のイラストをパーツに分け、PhotoCraft と PSD2Live で 4 体の上半身モデルを制作しました。各モデルを Cubism Core に読み込み、あらかじめ設定した動きを 4 秒のループにしました。公開するのはプレビューのみです。

元画像 [lmy414/ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) · 原画 [ZipZipPipe](https://space.bilibili.com/4168597) · クジラ娘の原案 上善无形

スキルとスクリプトには [MIT ライセンス](LICENSE) が適用されます。キャラクター画像は対象外です。[クレジットと利用条件](examples/CREDITS.md)

## インストール

1. リポジトリの ZIP をダウンロードして展開するか、Git でクローンします。
2. [skills/live2d-creator](skills/live2d-creator) フォルダーを丸ごと、お使いの AI アシスタントのスキルディレクトリにコピーします。フォルダー名と内部構成はそのままにしてください。
3. Codex で個人用に使う場合は、`~/.agents/skills/live2d-creator/SKILL.md` があることを確認します。特定のプロジェクトだけで使う場合は、プロジェクト内の `.agents/skills/live2d-creator/SKILL.md` に配置します。新しいセッションを開き、`$live2d-creator` で呼び出します。

## 依頼の例

> $live2d-creator 添付の立ち絵から標準レベルのモデルを作ってください。眼鏡と元の肌の色はそのまま残してください。

> $live2d-creator ショートヘアのパティシエをオリジナルキャラクターとしてデザインし、Gemini で立ち絵を生成してください。詳細レベルで、特に髪の揺れと手の仕草を作り込んでください。

> $live2d-creator この PSD を使って、セーターの左右が別々に揺れて元に戻るようにしてください。既存の表情は残してください。

## 作り込みのレベル

| レベル | 動きと表現 |
| --- | --- |
| 基本 | まばたき、視線、口の開閉、顔の向き、呼吸 |
| 標準 | 髪束ごとの揺れ、顔の動きに合わせた上半身の動き、アクセサリーの揺れ、表情の切り替えキーを追加 |
| 詳細 | キャラクターに合わせて瞳孔、目のハイライト、歯、舌、毛先、腕の関節、衣装の物理演算を調整 |
| カスタム | ベースのレベルを選び、作り込む部分と現状を維持する部分を指定 |

## 立ち絵と画像生成

素材がそろっていれば、画像生成は省略できます。キャラクターデザインや描き足しが必要な場合は、現在の ChatGPT または Gemini で画像の生成・編集ができるか確認します。必要な機能が使えない場合は、代わりに使いたいツールをお尋ねします。アシスタントが用意したプロンプトを別のツールで使い、生成した画像をアップロードする方法もあります。

通常のチャットでは、繁体字中国語で書かれた[スキルの指示書](skills/live2d-creator/SKILL.md)と[制作ガイド](skills/live2d-creator/references/production.md)を添付して、パーツ分けの計画を日本語で依頼できます。実際にモデルを書き出すには、ファイルにアクセスでき、制作ツールを実行できる環境が必要です。

## 工程ごとに必要なソフトウェア

付属のスクリプトで PSD のレイヤーを分割する場合は [PhotoCraft](https://github.com/storytold/photocraft) の CLI を、自動リギングと書き出しには [PSD2Live](https://github.com/tsunehimatoi/psd2live) をインストールしてください。すでに完了した工程は省略できます。

手作業での微調整には [Live2D Cubism Editor](https://www.live2d.com/en/cubism/download/editor/) を使用できます。カメラによるトラッキングとホットキーの動作確認には [VTube Studio](https://denchisoft.com/) をインストールしてください。

## 付属ツール

| ツール | 必要な環境 | 用途 |
| --- | --- | --- |
| [split.ps1](skills/live2d-creator/scripts/split.ps1) | PowerShell 7 と [PhotoCraft](https://github.com/storytold/photocraft) CLI | キャラクターに合わせて指定した多角形の選択範囲で PSD のレイヤーを分割 |
| [Export.java](skills/live2d-creator/scripts/Export.java) | Windows 版 [PSD2Live](https://github.com/tsunehimatoi/psd2live) 3.8.3 と互換性のある JDK | ベースモデルを書き出し、編集用プロジェクトで動きを調整 |
| [vts.py](skills/live2d-creator/scripts/vts.py) | Python 3.10 以降の標準ライブラリ | ファイルの参照先を確認し、実行に必要なデータを ZIP にまとめる |

素材、ソフトウェア、必要なサービスのアカウントは各自でご用意ください。パッケージ化した後は、VTube Studio でトラッキング、ホットキー、物理演算の動作を確認してください。

## 謝辞

- [PSD2Live](https://github.com/tsunehimatoi/psd2live) — Live2D の自動リギングとモデルの書き出し
- [PhotoCraft](https://github.com/storytold/photocraft) — PSD の編集とレイヤーの分割
- [ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) — プレビュー 4 体の元イラスト
