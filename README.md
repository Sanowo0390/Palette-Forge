# Palette Forge v0.4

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
- **推定** は関連素材で色を補った候補です。草やツタのような無彩色の見本には代表的な草色・葉色を掛けます。推定も初期状態でチェックされます。外すには検索欄を空にして「推定のみ」→「解除」を選び、一覧を「すべて」に戻します。
- 「見本を選ぶ（複数可）」で見本を変更できます。「自動に戻す」で複数枚の見本もまとめて復元します。判断できない画像は「未対応」に残ります。
- 旧設定を開くと以前の選択を保ちます。新たに見本が付いた画像を変換するには、一覧でチェックしてください。

### 素材とパーツを選ぶ

- 2番のファイル選択で JAR・ZIP・PNG をまとめて開けます（合計 300 MB 未満）。同じパスは先に読み込んだファイルが優先です。重複した候補もファイル名を確認しながら追加できます。複数 PNG だけを開くと全色をまとめて使います。
- 「見本を選ぶ（複数可）」で候補をチェックします。検索を変えても選択は残ります。「表示中を追加」は表示した最大 300 件を追加します。見本の合計は重複を除いて 8,192 色までです。
- 生き物入りバケツは生き物・水・容器で別々の見本を使います。3D の下に並ぶパーツ名を押すと、同じモデルの別画像に移れます。チェック印はその画像が ZIP の変換対象であることを示します。
- 旗は布に染料の色を掛け、支柱の色を別に抽出します。水はバケツの金属色を除外します。草やツタの色はバイオームによって変わるため目安です。補正を外すには見本選択の「元の見本を使う」をチェックします。
- 洞窟のツタの実、ヒトミソウの開閉や発光、釣り竿の浮きなどの関連色は、見本に該当画像があればまとめて候補に入ります。状態変化や発光そのものは再現しません。

### 色とドットの調整

- **近い色だけ陰影を残す** は指定した色差の範囲で見本の色味を使い、元の明るさを保ちます。見本の色に限定する場合は「見本の色だけ使う」を選び、グラデーションと色調整を切り、手動指定を確認してください。半透明の重なりは画面上で混色します。
- **色調整** は彩度・明るさ・コントラストをそれぞれ −100〜100 で変更します。配色とグラデーションの後に適用し、ブラシで指定した画素は保護します。元画像だけを開いたら「見本なしで色調整」から直接始められます。
- **グラデーション** は強さ（0〜100%）、最短の長さ（2〜16,384 ドット）、1ドットの幅（0＝自動、1〜64 px）を数値指定できます。全体設定のほか「この画像だけ変更」内の「数値を編集」や「まとめて変更」から個別に調整できます。例えば 2 倍拡大した画像で最短 2 ドットなら、4 px 以上連続した色を 2 px 刻みで変換します。
- v4 以前の設定を読み込むと、従来の 1 px 単位と元の参照を引き継ぎます。新しい自動判定を使うにはドット幅を 0 にし、対象画像で「自動に戻す」を押します。新規保存は v5 です。

## v0.4

- 複数の JAR・ZIP・PNG から見本を選べるようになりました。旗や草木、バケツの各パーツの見本も自動で選びます。
- グラデーションのドット幅を自動判定します。強さ・最短の長さ・幅は数値でも指定できます。
- 「近い色だけ陰影を残す」と、見本なしでも使える彩度・明るさ・コントラストの調整を追加しました。
- 3D で半透明の面を重ねて表示し、別パーツの画像にも移動できるようにしました。設定は v5 で保存し、v1〜v4 も読み込めます。

## v0.3

- 金のリンゴとエンチャントされた金のリンゴの輪郭が実を覆う問題を修正。反転した輪郭用の面を描画方向で判定し、ブラシの当たり判定にも反映します。
- ファイル選択と編集画面を分離。「配色」と「ブラシ」を切り替えて使えます。
- 右上から日本語・英語・簡体字中国語を選べます。

3D は直方体モデルの簡易プレビューです。ゲームの特殊効果、動的な着色、親モデルの継承、パック固有の条件分岐には対応していません。アニメーションのプレビューは先頭フレームを使います。ゲーム本体と素材は同梱していません。

## English

Download [PaletteForge.html](./PaletteForge.html) using **Download raw file** and open it in Chrome. Pick an original ZIP or PNG and a palette source (client JAR, ZIP or PNG files). Use **Colors** to choose the mapping and **Brush** to edit regions. Drag to paint, right-drag to orbit, and press Ctrl + Z to undo a stroke. Save the current PNG or export the pack with only checked textures recolored. Use **Project** to save settings and reload them with the same input files.

With a client JAR, automatic matching can follow static item models and combine multiple textures, such as both halves of a bed. **Estimated** entries use related colors, such as dyed wool for a banner. They start checked. To exclude them, clear the search, filter by **Estimated only** and uncheck the visible rows. Restoring an older project leaves newly matched rows unchecked.

Select several JAR, ZIP or PNG files at once. The first matching path wins, and duplicate sources remain selectable. Use the part buttons under a 3D model to inspect separate palettes. Water, foliage and banners can use processed samples. Choose **Use raw samples** to opt out. Related textures can include berries, emissive flowers and fishing hooks.

**Keep shading on close colors** combines the distance limit with lightness preservation. Set gradient strength, minimum run and pixels per dot (0 detects upscaling). Older projects default to 1 pixel per dot. Use **Adjust without a palette** after choosing the original to change saturation, brightness and contrast directly. The preview blends translucent layers. Export preserves original alpha.

The 3D preview supports cuboid models and the first animation frame. In-game effects, tints, parent inheritance and pack-specific conditions are not simulated.

## 简体中文

使用 GitHub 的 **Download raw file** 下载 [PaletteForge.html](./PaletteForge.html)，用 Chrome 打开。选择原始 ZIP 或 PNG，再选择配色来源（客户端 JAR、ZIP 或多张 PNG）。在「配色」中选择转换方式，在「画笔」中局部编辑。左键拖动绘制，右键拖动旋转，Ctrl + Z 撤销一笔。可保存当前图片或导出整个资源包，只有勾选的图片会重新配色。通过「项目」保存设置，下次打开相同的原图和参考图后即可恢复。

使用客户端 JAR 时，工具会参考静态物品模型，也能合并床头和床尾等多张参考图。标有「估算」的条目会借用相关素材的颜色，例如用同色羊毛为旗帜配色。此类条目默认勾选。要排除它们，请清空搜索框，选择「仅估算匹配」，再取消勾选当前列表。打开旧项目时，新增匹配项保持未勾选。

可同时选择多个 JAR、ZIP 和 PNG。相同路径优先使用第一个文件，仍可手动选择其他来源。点击 3D 模型下方的部件可查看各自的参考图。水、草木和旗帜可使用经处理的颜色，勾选「使用原始参考图」可取消处理。关联图包括洞穴藤蔓的果实、发光花朵和钓鱼浮标。

「仅对相近色保留明暗」可同时限制色差并保留明度。渐变可输入强度、最短长度和每点像素数，0 为自动识别，旧项目默认 1。打开原图后可选择「无需参考图直接调色」，调整饱和度、亮度和对比度。3D 预览混合半透明层，导出保留原图透明度。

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
python -B test_editor.py
```

The tests create their own images and packs locally. They check inverted outlines from five angles, all three languages, model-based matching, estimated palettes, palette merging, brush undo, settings translucent layers, dot grids, adjustments and exported pixels.
