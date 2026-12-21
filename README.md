# Palette Forge v0.3

日本語 · [English](#english) · [简体中文](#简体中文)

Minecraft Java 版のリソースパックや PNG の色を、別の画像から作ったパレットに合わせます。インストール不要で、画像の処理はブラウザ内で完結します。

## 使い方

1. [PaletteForge.html](./PaletteForge.html) を開き、GitHub の **Download raw file** で保存します。ダウンロードした HTML を Chrome で開きます。
2. 「色を変える画像」に ZIP または PNG を、「色の見本」にクライアント JAR、リソースパック ZIP、または PNG を指定します。ファイルが手元にないときは「サンプルで試す」から始められます。
3. 「配色」で変換方法を選びます。初期設定は「陰影を残す」です。見本と同じ色だけに揃えるには「見本の色だけ使う」を選んでグラデーションをオフにします。
4. 「ブラシ」で保護したい部分を左ドラッグします。3D の回転は右ドラッグです。Ctrl + Z で一筆戻ります。複数の面が同じ画素を使っている場合、まとめて変わります。
5. 「PNG 保存」で現在の画像を、「ZIP 書き出し」でパック全体を保存します。ZIP では左の一覧でチェックした画像だけを変換します。

「まとめて変更」で名前やフォルダを指定して一括編集できます。作業を再開するには「設定ファイル」から設定を保存し、次回も同じ元ファイルと見本を選んでから設定を開きます。

### 自動で選ばれた見本を確認する

- 見本にクライアント JAR を指定すると、パスやファイル名だけでは決められない場合にアイテム定義とモデルも調べます。ベッドは頭側と足側をまとめ、ろうそく・鎖・ドアなどはアイテムの表示に使う画像を探します。
- **推定** は関連素材で色を補った候補です。例えば、ゲーム内で染まる旗には同色の羊毛などを使います。推定も初期状態でチェックされます。外すには検索欄を空にして「推定のみ」→「解除」を選び、一覧を「すべて」に戻します。
- 「色の見本を選ぶ」で見本を変更できます。「自動に戻す」で複数枚の見本もまとめて復元します。判断できない画像は「未対応」に残ります。
- 旧設定を開くと以前の選択を保ちます。新たに見本が付いた画像を変換するには、一覧でチェックしてください。

## v0.3

- 金のリンゴとエンチャントされた金のリンゴの輪郭が実を覆う問題を修正。反転した輪郭用の面を描画方向で判定し、ブラシの当たり判定にも反映します。
- ファイル選択と編集画面を分離。「配色」と「ブラシ」を切り替えて使えます。
- 右上から日本語・英語・簡体字中国語を選べます。

3D は直方体モデルの簡易プレビューです。ゲームの特殊効果、動的な着色、親モデルの継承、パック固有の条件分岐には対応していません。アニメーションのプレビューは先頭フレームを使います。ゲーム本体と素材は同梱していません。

## English

Download [PaletteForge.html](./PaletteForge.html) using **Download raw file** and open it in Chrome. Pick an original ZIP or PNG and a palette source (client JAR, ZIP or PNG files). Use **Colors** to choose the mapping and **Brush** to edit regions. Drag to paint, right-drag to orbit, and press Ctrl + Z to undo a stroke. Save the current PNG or export the pack with only checked textures recolored. Use **Project** to save settings and reload them with the same input files.

With a client JAR, automatic matching can follow static item models and combine multiple textures, such as both halves of a bed. **Estimated** entries use related colors, such as dyed wool for a banner. They start checked. To exclude them, clear the search, filter by **Estimated only** and uncheck the visible rows. Restoring an older project leaves newly matched rows unchecked.

The 3D preview supports cuboid models and the first animation frame. In-game effects, tints, parent inheritance and pack-specific conditions are not simulated.

## 简体中文

使用 GitHub 的 **Download raw file** 下载 [PaletteForge.html](./PaletteForge.html)，用 Chrome 打开。选择原始 ZIP 或 PNG，再选择配色来源（客户端 JAR、ZIP 或多张 PNG）。在「配色」中选择转换方式，在「画笔」中局部编辑。左键拖动绘制，右键拖动旋转，Ctrl + Z 撤销一笔。可保存当前图片或导出整个资源包，只有勾选的图片会重新配色。通过「项目」保存设置，下次打开相同的原图和参考图后即可恢复。

使用客户端 JAR 时，工具会参考静态物品模型，也能合并床头和床尾等多张参考图。标有「估算」的条目会借用相关素材的颜色，例如用同色羊毛为旗帜配色。此类条目默认勾选。要排除它们，请清空搜索框，选择「仅估算匹配」，再取消勾选当前列表。打开旧项目时，新增匹配项保持未勾选。

3D 预览支持长方体模型和动画首帧，不模拟游戏内特效、染色、父模型继承及资源包特有的条件设置。

## 開発を再開する / Development

[開発ガイド](DEVELOPMENT.md) に実装の構成、検証済みの範囲、未解決事項をまとめています。[作業方針](AGENTS.md) も参照してください。

Start with the [development guide](DEVELOPMENT.md) and [working agreements](AGENTS.md). The HTML file is the complete application source. No build is required.

## Regression tests

With Python, Playwright and Chrome installed, run the following commands from the repository root.

```sh
python -m pip install playwright
python -B test_preview.py
python -B test_workflow.py
python -B test_matching.py
```

The tests create their own images and packs locally. They check inverted outlines from five angles, all three languages, model-based matching, estimated palettes, palette merging, brush undo, settings and exported pixels.
