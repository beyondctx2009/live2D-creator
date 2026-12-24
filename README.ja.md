# live2D-creator　[v1.8.0](https://github.com/beyondctx2009/live2D-creator/releases/tag/v1.8.0)

[English](README.md) · [繁體中文](README.zh-TW.md) · [简体中文](README.zh-CN.md) · **日本語**

キャラクターの立ち絵、レイヤー分け済みの PSD、または文章で書いた設定から、**VTube Studio** 用の Live2D モデルを制作・改修するための Agent Skill です。AI アシスタントが、隠れた部分の描き足しからパーツ分け、モデリング、動作確認までをサポートします。個別に動かしたいパーツも指定できます。

## モデルの動作プレビュー

| [02 ChatGPT](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/02_GPT%E5%A8%98_%E7%99%BD%E9%BE%99%E5%A8%98) · 白龍娘 | [03 DeepSeek](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/03_DeepSeek%E5%A8%98_%E9%B2%B8%E9%B1%BC%E5%A8%98) · クジラのメイド |
| :---: | :---: |
| ![02 ChatGPT 白龍娘](examples/WhiteDragon.webp) | ![03 DeepSeek クジラのメイド](examples/WhaleMaid.webp) |
| [10 Gemini](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/10_Gemini%E5%A8%98) · 四つ星の猫娘 | [11 Claude](https://github.com/lmy414/ai-chan-sheets/tree/main/%E5%8F%82%E8%80%83%E5%8E%9F%E5%9B%BE/11_Claude%E5%A8%98_Anthropic) · オレンジ髪のお嬢様 |
| ![10 Gemini 四つ星の猫娘](examples/StarCat.webp) | ![11 Claude オレンジ髪のお嬢様](examples/LadyClaude.webp) |

4 点のプレビューアニメーションの制作に `gpt-6.3-astra` を使用しました。元のイラストをパーツに分け、PhotoCraft と PSD2Live で 4 体の上半身モデルを制作しました。各モデルを Cubism Core に読み込み、あらかじめ設定した動きをループ再生します。公開するのはプレビューのみです。

## インストール

パソコンにスキルをインストールできるエージェントに、次の文章を貼り付けてください。

```text
以下のフォルダーから live2d-creator をユーザー単位でインストールしてください。
https://github.com/beyondctx2009/live2D-creator/tree/main/skills/live2d-creator
フォルダーの中身がすべてそろっていることを確認し、スキルの呼び出し方を教えてください。
```

## 依頼の例

> $live2d-creator この立ち絵を使って上半身を映す配信をします。おすすめのレベルと理由を教えてください。選択肢を見てから決めたいです。

> $live2d-creator 添付の立ち絵から標準レベルのモデルを作ってください。眼鏡と元の肌の色はそのまま残してください。

> $live2d-creator ショートヘアのパティシエをオリジナルキャラクターとしてデザインし、Gemini で立ち絵を生成してください。詳細レベルで、特に髪の揺れと手の仕草を作り込んでください。

> $live2d-creator この PSD を使って、セーターの左右が別々に揺れて元に戻るようにしてください。既存の表情は残してください。

## 作り込みのレベル

レベルを指定しなければ、エージェントが立ち絵やキャラクター設定と用途をもとに、おすすめのレベルを理由とともに提示します。番号や名前で選ぶか、「おまかせ」と答えてください。動きの設計も任せられます。

| レベル | PSD レイヤー数の目安 | 用途と動き |
| --- | --- | --- |
| 1 簡易 | 20–40 | 試作向け。まばたき、口の開閉、小さな首振り |
| 2 基本 | 40–80 | 雑談配信向け。左右の目の開閉、視線、呼吸 |
| **3 標準** | **80–150** | **上半身を映す配信におすすめ**。髪束やアクセサリーの揺れ、上半身の追従、表情切り替えキー |
| 4 詳細 | 150–300 | 顔のアップ、目のハイライト、歯や舌、手の仕草、衣装の物理演算 |
| 5 最上位 | 300–500+ | 顔のアップ、大きな振り向き、表情の連動と多段の物理演算 |
| 6 カスタム | 内容に応じて見積もり | 基本レベルで髪だけ細かく分けるなど、特定の部位を重点的に調整 |

レイヤー数は基本衣装一着分の目安です。主要パーツと動く細部を分け、差し替え用の手や衣装は別に数えます。アップグレード前後の動きを同じ入力で比べます。ハイライトや物理グループ、パラメータの数だけでは品質を判定できません。

リギングの前に前髪、横髪、手を非表示にし、隠れていた額、頬、あごを確認します。パーツを一つずつ戻して原画と見比べ、最上位のプランでは確認用の画像と動作テストの記録を残します。

[顔の向きの調整](skills/live2d-creator/references/turn.md)では、左右の目幅をそれぞれ基準のポーズと比較し、鼻先、唇の中央、あごの動きを確認します。まず左右の振り向きだけを試し、次に首の傾き、まばたき、口の動きを組み合わせます。

[目](skills/live2d-creator/references/eyes.md)をパーツ分けする前に、竜や猫の縦長の瞳孔など、瞳孔の形を確認します。完成後はまばたきをコマごとに調べ、前髪の消失や二重写りを見つけます。

## 衣装を個別に設定する

パーツ分けのレベル、画質、衣装デザイン、着せ替えの有無を個別に選べます。新規モデルの初期設定は一着で、袖やアクセサリーは独立して動かせます。顔のアップを想定する場合は、原画と書き出したテクスチャで片目の幅をピクセル単位で確認し、胴体を固定して首振りをテストします。

> 顔のアップに向いた最上位モデルを作ってください。元の白いドレスを残し、着せ替えや色替えは不要です。同じ首振りの動きで変更前後を比較してください。

## 立ち絵と画像生成

素材がそろっていれば、画像生成は省略できます。キャラクターデザインや描き足しが必要な場合は、チャットの内蔵機能、Codex、Antigravity、ローカルの ComfyUI など、その環境で使える画像生成ツールを利用します。狭い範囲は PhotoCraft などのペイントソフトで直接描き足すこともできます。使えるツールが見つからない場合は、どれを使いたいかお尋ねします。アシスタントが用意したプロンプトを別のツールで使い、生成した画像をアップロードする方法もあります。

通常のチャットでは、繁体字中国語で書かれた[スキルの指示書](skills/live2d-creator/SKILL.md)と[制作ガイド](skills/live2d-creator/references/production.md)を添付して、パーツ分けの計画を日本語で依頼できます。実際にモデルを書き出すには、ファイルにアクセスでき、制作ツールを実行できる環境が必要です。

## 工程ごとに必要なソフトウェア

付属のスクリプトで PSD のレイヤーを分割する場合は [PhotoCraft](https://github.com/storytold/photocraft) の CLI を、自動リギングと書き出しには [PSD2Live](https://github.com/tsunehimatoi/psd2live) をインストールしてください。すでに完了した工程は省略できます。

手作業での微調整には [Live2D Cubism Editor](https://www.live2d.com/en/cubism/download/editor/) を使用できます。カメラによるトラッキングとホットキーの動作確認には [VTube Studio](https://denchisoft.com/) をインストールしてください。

## 付属ツール

| ツール | 必要な環境 | 用途 |
| --- | --- | --- |
| [split.ps1](skills/live2d-creator/scripts/split.ps1) | PowerShell 7.3+ と [PhotoCraft](https://github.com/storytold/photocraft) CLI | キャラクターに合わせて指定した多角形の選択範囲で PSD のレイヤーを分割 |
| [cutout.py](skills/live2d-creator/scripts/cutout.py) | Python 3.10+ · Pillow · NumPy · SciPy | [衣装・髪・飾りを輪郭に沿って切り分け](skills/live2d-creator/references/cloth.md)、隠れていた部分を前景のない下絵で補完 |
| [Export.java](skills/live2d-creator/scripts/Export.java) | Windows 版 [PSD2Live](https://github.com/tsunehimatoi/psd2live) 3.8.3 と互換性のある JDK | ベースモデルを書き出し、編集用プロジェクトで動きを調整 |
| [vts.py](skills/live2d-creator/scripts/vts.py) | Python 3.10 以降の標準ライブラリ | ファイルの参照先を確認し、実行に必要なデータを ZIP にまとめる |
| [rig_audit.py](skills/live2d-creator/scripts/rig_audit.py) | Python 3.10 以降の標準ライブラリ | パラメータ ID、物理出力、トラッキング入力、任意のレイヤー一覧を比較 |
| [reveal_audit.py](skills/live2d-creator/scripts/reveal_audit.py) | Python 3.10+ · Pillow · NumPy | 指定範囲が下地で覆われているかを検査します。残像や色の差は別途目視で確認します。 |
| [seam_audit.py](skills/live2d-creator/scripts/seam_audit.py) | Python 3.10+ · Pillow · NumPy | 連番 PNG の色の段差、隙間の候補、急な変化を抽出して[目視で確認](skills/live2d-creator/references/seams.md) |
| [motion_audit.py](skills/live2d-creator/scripts/motion_audit.py) | Python 3.10+ 標準ライブラリ | 追跡した座標から継ぎ目のずれと重なり幅を測り、比較動画の実際の拡大率を確認 |
| [hair_audit.py](skills/live2d-creator/scripts/hair_audit.py) | Python 3.10+ 標準ライブラリ | [髪の動きを検証](skills/live2d-creator/references/hair.md)。根元・中間・毛先で頭の回転と物理演算の出力に対する反応を個別に測定 |
| [turn_audit.py](skills/live2d-creator/scripts/turn_audit.py) | Python 3.10+ 標準ライブラリ | [顔の向きを比較](skills/live2d-creator/references/turn.md)。左右の目幅と、鼻先・唇の中央・あごの移動量を確認 |
| [range_audit.py](skills/live2d-creator/scripts/range_audit.py) | Python 3.10+ · NumPy · 各自で用意した Cubism Core | [書き出したモデルの全パラメータを走査](skills/live2d-creator/references/turn.md)し、突然消えるパーツや前後が入れ替わるパーツを探します。 |
| [blink_audit.py](skills/live2d-creator/scripts/blink_audit.py) | Python 3.10+ · Pillow · NumPy | [まばたきをコマごとに検査](skills/live2d-creator/references/eyes.md)し、隠れた前髪や半透明に重なった目を検出 |
| [cloth_audit.py](skills/live2d-creator/scripts/cloth_audit.py) | Python 3.10+ 標準ライブラリ | [衣装の揺れを検査](skills/live2d-creator/references/cloth.md)。実際のトラッキング範囲で動かないパーツ、弱い物理演算、一枚の布のように同時に動くレイヤーを検出 |
| [rest_audit.py](skills/live2d-creator/scripts/rest_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [書き出したモデルの静止状態を原画と比較](skills/live2d-creator/references/production.md#商用等級驗收表)し、欠けた影、破片、穴を拡大画像付きで一覧表示 |
| [speck_audit.py](skills/live2d-creator/scripts/speck_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [新旧版を同じポーズで比較](skills/live2d-creator/references/production.md#還原與動態要一起過)し、動いたときだけ現れる細かい点や裂けた縁を検出 |
| [overlay_audit.py](skills/live2d-creator/scripts/overlay_audit.py) | Python 3.10+ · Pillow · NumPy · SciPy | [頬の赤みや影のレイヤーを検査](skills/live2d-creator/references/hands.md)し、書き出す前に硬い縁や髪へのはみ出しを検出 |
| [atlas_bleed.ps1](skills/live2d-creator/scripts/atlas_bleed.ps1) | Windows · PowerShell 7 | [縮小時の黒い継ぎ目を調査](skills/live2d-creator/references/atlas.md)し、完全に透明な領域に輪郭の色を広げて別の PNG に保存 |

素材、ソフトウェア、必要なサービスのアカウントは各自でご用意ください。パッケージ化した後は、VTube Studio でトラッキング、ホットキー、物理演算の動作を確認してください。

このスキルで新規制作したモデルの ZIP 作成時に `--model-version v2 --built-with current` を指定すると、モデルのバージョン、制作時と梱包時のスキルのバージョン、MOC3 の SHA-256 を `live2d-creator.build.json` に記録します。制作時のバージョンが不明なら `--built-with` を省略してください。

## 謝辞

- [PSD2Live](https://github.com/tsunehimatoi/psd2live) — Live2D の自動リギングとモデルの書き出し
- [PhotoCraft](https://github.com/storytold/photocraft) — PSD の編集とレイヤーの分割
- [ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) — プレビュー 4 体の元イラスト

## ライセンス

スキル、スクリプト、ドキュメントには [MIT ライセンス](LICENSE) が適用されます。サンプル画像とアニメーションには[別のクレジットと利用条件](examples/CREDITS.md)があります。

元画像 [lmy414/ai-chan-sheets](https://github.com/lmy414/ai-chan-sheets) · 原画 [ZipZipPipe](https://space.bilibili.com/4168597) · クジラ娘の原案 上善无形
