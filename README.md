# Palette Forge v0.10

日本語 · [English](#english) · [简体中文](#简体中文)

Minecraft Java 版・統合版のリソースパックや PNG・TGA の色を、別の画像から作ったパレットに合わせます。インストール不要で、画像の処理はブラウザ内で完結します。

## 使い方

1. [PaletteForge.html](./PaletteForge.html) を開き、GitHub の **Download raw file** で保存します。ダウンロードした HTML を Chrome で開きます。
2. 「色を変える画像」に ZIP・MCPACK・PNG・TGA のいずれかを、「色の見本」に画像、別のリソースパック、または画像を含む JAR を指定します。ファイルが手元にないときは「サンプルで試す」から始められます。
3. 「配色」で「全体設定」か「この画像だけ」を選び、使いたい項目をチェックします。初期状態では「見本の色に合わせる」「陰影を残す」「パーツの色移りを抑える」が有効です。
4. 「ブラシ」で保護したい部分を左ドラッグします。3D の回転は右ドラッグです。Ctrl + Z で一筆戻し、Ctrl + Y または Ctrl + Shift + Z でやり直します。複数の面が同じ画素を使っている場合、まとめて変わります。
5. 「PNG 保存」で現在の画像を、「ZIP 書き出し」または「MCPACK 書き出し」でパック全体を保存します。パックでは左の一覧でチェックした画像だけを変換します。

「まとめて変更」で名前やフォルダを指定して一括編集できます。作業を再開するには「設定ファイル」から設定を保存し、次回も同じ元ファイルと見本を選んでから設定を開きます。

### モデル・元画像・見本をまとめて探す

左の検索欄に `sword` などと入力します。読み込んだファイルからモデル名、アイテム名、画像名、フォルダを検索します。バニラの画像も探すには、先に「色の見本」でクライアント JAR を選んでください。

- **3D** には、元画像と見本の両方からプレビュー可能な直方体モデルが並びます。複数のモデルが同じ画像を使っていても、モデルごとに開けます。統合版の共通部分とサブパックの別も表示します。
- **元画像** で画像を選ぶと 2D で開きます。3D の結果から開くと、そのモデルが選択されます。書き出しと一括編集の単位は元画像です。共有画像の一部だけを変えたい場合は、3D で「このモデルの範囲だけ自動配色」を押してください。
- **色の見本** には読み込んだ見本側の画像が出ます。見本側のモデルや画像を開いても編集内容は変わりません。「見本に追加…」「この見本に変更…」のあとで選択を確定します。見本側のモデルから選ぶ場合は、パス欄の画像全体を参照します。
- 件数ボタンを押して絞り込み、もう一度押すとすべての種類が表示されます。検索欄を空にすると元の一覧に戻ります。Java 版の平面アイテムは対応する画像として探せます。動的なモデル切り替え、特殊メッシュ、読み込んでいない画像を必要とするモデルには表示できないものがあります。

### 書き出す前に変更を見比べる

パックを開いて「変更を確認」を押すと、チェック済みの全画像を変換し、左に元画像、右に変換結果を表示します。ファイルはまだ保存されません。

- 最大色差（Δ）は変化が最も大きい画素の OKLab 距離を100倍した値です。変更率の分母は完全に透明な部分を除いた画素数です。縮小画像では小さな変更を見つけやすいように変化のあった画素を優先します。
- 「推定のみ」「エラーのみ」などで絞り込めます。「検索結果を除外」は現在のページ以外も含む全検索結果に作用します。「除外予定」を選ぶと除外した画像を戻せます。エラーがある画像は除外するか、編集画面で修正してください。
- 「選択を反映」で元の一覧に戻ります。画像を押すと選択を反映してその画像を開きます。「キャンセル」または Esc で、確認画面内の選択変更を破棄します。「反映して書き出す」でパックを保存します。処理中の「中止」は画像ごとの区切りで停止します。

### 共有画像の一部だけを変える

3D でモデルを選んで「このモデルの範囲だけ自動配色」を押します。モデル候補が12件以上なら名前で絞り込み、Enter で先頭の候補を表示できます。見本が未指定なら「見本を選ぶ」から指定してください。

- 表示モデルが今の画像から使う範囲に、配色・色調整・グラデーションを限定します。別モデルを表示しても範囲は固定されます。「表示モデルの範囲に変更」で置き換え、「範囲を解除」で画像全体に戻せます。「モデルの範囲指定あり」で画像を探せます。
- 画像1枚につき指定できる範囲は1モデル分です。手動の画素指定は範囲外でも優先します。ほかのモデルが同じ画素を使っている場合、その部分は一緒に変わります。
- 一筆ごとの履歴は直近に描いた12画像について各25操作まで保持します。履歴は設定ファイルに含まれません。見本なしの色調整中も、ブラシで元の色を保護できます。

### 統合版のパックを使う

- 暗号化されていない `.mcpack` をそのまま選べます。`manifest.json` と `textures/` を含む ZIP も認識します。Java 版の ZIP を元にして統合版の色を使うこともできます。出力のパック形式は元画像側で決まります。
- 共通画像とサブパックを一覧で切り替えられます。**書き出し対象は全グループのチェック済み画像**です。1グループだけ変換するには、検索と絞り込みを解除して「解除」を押し、グループを選んで「表示分を選択」を押してください。
- ファイル名が短い場合は `salmon` などの識別子でも検索できます。複数のアイテムで別々の部分を使う共有画像は、見本を手動で選んでください。1枚の画像に行った編集は、その画像を使う全モデルに反映されます。
- 法線・高さ・材質用の画像は、テクスチャセットの指定とファイル名から判別して元のまま残します。TGA は非圧縮・RLE の24/32ビットに対応します。変更した TGA は非圧縮で保存します。中身が PNG の場合は拡張子を維持して PNG で保存します。
- ルートにマニフェストがあるパックは MCPACK で保存します。外側にフォルダがある ZIP は ZIP のままです。マニフェストの UUID とバージョンを保持するので、元のパックが導入済みだと重複扱いになる場合があります。元のファイルを保管してください。
- 3D は画像と対応付けられた直方体の静止プレビューです。アニメーション制御、特殊メッシュ、材質効果は再現しません。対応するモデルが見つからない画像は 2D で編集できます。

### 自動で選ばれた見本を確認する

- 見本にクライアント JAR を指定すると、パスやファイル名だけでは決められない場合にアイテム定義とモデルも調べます。ベッドは頭側と足側をまとめ、ろうそく・鎖・ドアなどはアイテムの表示に使う画像を探します。
- **推定** は関連素材で色を補った候補です。草やツタのような無彩色の見本には代表的な草色・葉色を掛けます。推定も初期状態でチェックされます。外すには検索欄を空にして「推定のみ」→「解除」を選び、一覧を「すべて」に戻します。
- 「見本を選ぶ（複数可）」で見本を変更できます。「自動に戻す」で複数枚の見本もまとめて復元します。判断できない画像は「未対応」に残ります。
- 旧設定を開くと以前の選択を保ちます。新たに見本が付いた画像を変換するには、一覧でチェックしてください。

### 見本を直す

- 左の一覧には元画像のサムネイルが表示されます。中央の見本画像や色の **×** で、その画像や色を自動配色から外せます。外した色は **↶** で復帰します。「見本の変更を戻す」は画像ごとに直前の1回を戻します。見本の組み合わせを変えると除外色はリセットされます。
- 「表示別の見本」が出たら、アイコン・手持ち・両方から選べます。槍などは表示先の定義を優先し、手掛かりが少ない場合は名前や解像度を使います。変換元の解像度は変わりません。
- 「見本を選ぶ（複数可）」で、同じ素材または全素材の道具をまとめて追加できます。剣・斧・ツルハシ・クワ・シャベル・槍の名前に対応します。
- 「パーツの色移りを抑える」は隣接画素の平均色や、色違いの画像に共通する色を参考にします。柄や支柱の色が布や金属に混じる場合に使います。見本に同じ色があれば、その色を優先します。設定欄に、通常の最近色から候補を変更した画素数を表示します。誤判定した場合は「この画像だけ」でオフにできます。
- 「グラデーション」の「左右・上下の対称を保つ」をオンにすると、透明な余白を除いた輪郭から対称軸を探します。画像全体で対称でなければ、離れたパーツでも判定します。左右の模様や陰影が異なっていても、グラデーションの強さは鏡写しになります。元の色の違いは残ります。左右・上下の適用画素数を設定欄で確認できます。

### 素材とパーツを選ぶ

- 2番のファイル選択で JAR・ZIP・MCPACK・PNG・TGA をまとめて開けます（合計 300 MB 未満）。同じパスは先に読み込んだファイルが優先です。重複した候補もファイル名を確認しながら追加できます。複数 PNG だけを開くと全色をまとめて使います。
- 「見本を選ぶ（複数可）」で候補をチェックします。検索を変えても選択は残ります。「次の候補を表示」で300件ずつ読み進められます。「表示中を追加」は読み込んだ候補をまとめて追加します。見本の合計は重複を除いて 8,192 色までです。
- 生き物入りバケツは生き物・水・容器で別々の見本を使います。3D の下に並ぶパーツ名を押すと、同じモデルの別画像に移れます。チェック印はその画像が ZIP の変換対象であることを示します。
- 旗は布に染料の色を掛け、支柱の色を別に抽出します。水はバケツの金属色を除外します。草やツタの色はバイオームによって変わるため目安です。補正を外すには見本選択の「元の見本を使う」をチェックします。
- 洞窟のツタの実、ヒトミソウの開閉や発光、釣り竿の浮きなどの関連色は、見本に該当画像があればまとめて候補に入ります。状態変化や発光そのものは再現しません。

### 色とドットの調整

- **適用先** は「全体設定」と「この画像だけ」を切り替えます。「全体設定に戻す」でその画像の配色・数値の上書きを解除します。選んだ見本やブラシの指定は残ります。
- **陰影を残す** と **近い色だけ置換** は両方チェックできます。色差の上限（1〜50）を小さくすると、見本から離れた色は置換しません。その後の色調整は、ブラシで保護した画素を除き全体にかかります。
- 見本の色に限定するには「見本の色に合わせる」だけを有効にし、手動指定を確認します。半透明の重なりは画面上で混色します。
- **色調整** は彩度・明るさ・コントラストをそれぞれ −100〜100 で変更します。配色とグラデーションの後に適用し、ブラシで指定した画素は保護します。元画像だけを開いたら「見本なしで色調整」から直接始められます。
- **グラデーション** は強さ（0〜100%）、最短の長さ（2〜16,384 ドット）、1ドットの幅（0＝自動、1〜64 px）を数値指定できます。全体設定のほか「この画像だけ」や「まとめて変更」から個別に調整できます。例えば 2 倍拡大した画像で最短 2 ドットなら、4 px 以上連続した色を 2 px 刻みで変換します。
- v4 以前の設定を読み込むと、従来の 1 px 単位と元の参照を引き継ぎます。新しい自動判定を使うにはドット幅を 0 にし、対象画像で「自動に戻す」を押します。新規保存は v9 です。v6 以前では色移り抑制と対称処理がオフで始まります。

### グラデーションの種類

「配色」→「グラデーション」→「色の変え方」で選択します。変換後に同じ色が連続する部分に適用します。最短の長さを下回る部分、ブラシ指定、透明な画素は変えません。

| 種類 | 効果 |
|---|---|
| 見本の色で補間 | 見本にある明暗の間の色を作る |
| 明度 | 色相を保ち、明るさを変える |
| 彩度 | 明るさを保ち、鮮やかさを変える。無彩色は変化しない |
| 明度と彩度 | 明るさと鮮やかさを一緒に変える |

見本なしでも明度・彩度を選べます。対称にしたい場合は「左右・上下の対称を保つ」をオンにしてください。たとえば横に5ドット並ぶ部分では両端が同じ強さになり、中央に向かって変化します。「変化の向きを反転」で中央と両端の強弱を入れ替えます。2ドットだけの左右対称な並びでは両端が同じ強さになるため差が出ません。

## v0.10

- 左の検索欄から元画像、3Dモデル、見本側の画像を開けるようにしました。画像が共通でもモデルごとに選べます。見本側のプレビューと編集画面は独立しています。
- Java 版のアイテム定義・モデル名・親モデルから画像を探し、統合版の見本側でもモデルを検索できます。設定形式は v9 のままです。

## v0.9

- 「変更を確認」で変換前後を比較し、保存前に対象を絞れるようにしました。確認と書き出しは途中で中止できます。
- 3D のモデル検索、モデルが画像を使う範囲への自動配色の限定、画像ごとのブラシ履歴とやり直しに対応しました。
- 設定 v9 に自動配色の範囲を保存します。v1〜v8 の設定も引き続き開けます。

## v0.8

- 統合版の MCPACK を変換元と見本に指定できるようにしました。共通画像とサブパックの絞り込み、PNG・TGA の読み書き、材質用画像の保護に対応します。
- ベッド、槍、花、染料などの版ごとの別名や、エンティティの定義を使って見本を探します。共有画像の自動配色を抑え、統合版の直方体モデルをプレビューできます。設定形式は v8 のままです。

## v0.7.1

- 読み込んだ画像と一覧の行を再利用し、テクスチャの切り替えや一括設定のプレビューを高速化しました。
- 明るさ、彩度、コントラストの調整では配色とグラデーションの計算結果を再利用します。3D 回転中は角度に合わせて描画を更新します。
- 一筆ごとの取り消しには変更した画素の元の値だけを記録します。ZIP と PNG の処理で一時データのコピーを削減しました。
- 設定形式は v8 のままです。既存の入力ファイルと設定をそのまま使えます。

## v0.7

- すべてのテクスチャで色移り抑制の判定を見直しました。パーツの推定が外れたときに、元の色から大きく離れた候補を選びにくくしました。
- フレームとパーツの輪郭で対称を判定し、適用結果を画素数で表示します。
- 明度・彩度・両方のグラデーションを追加しました。全体、画像ごと、一括の設定に対応します。設定形式は v8 です。v1〜v7 も読み込めます。

## v0.6

- 一覧のプレビュー、見本画像・色の除外と復帰、複数の道具の一括追加に対応しました。色移り抑制と対称グラデーションは全体・個別・一括で設定できます。
- Mod を含む表示先別のテクスチャを関連付けます。2D ベッドは同じパスの見本に続いて、統合版形式の `textures/items/bed_black.png` や `textures/items/black_bed.png` なども探します。該当するアイコンがなければ Java 版のモデルや素材から選びます。統合版パック全体の変換には対応していません。
- `ominous_banner` は布と染料から配色を推定し、`banner_pattern_template` は各模様の共通色を優先します。ゲーム内の模様の重なりは再現しません。
- 設定形式 v7 で除外色と新しいチェック状態を保存します。v1〜v6 も読み込めます。

## v0.5.1

- 色の見本に自作の PNG や他のリソースパックも使えるよう、案内を明確にしました。読み込み仕様は従来どおりです。

## v0.5

- 配色・グラデーション・色調整をチェック式に統合。色差、倍率、3D の回転角も数値入力できます。最初の画面のサンプルは宝石の元画像、見本の8色、変換後の比較です。
- 透明な余白のあるドット絵の判定を修正。左右に画像の寸法を表示し、その下にドット幅と色が変わった画素数を分けて表示します。16×16 の画像で 196 px の色が変わっても、出力は 16×16 です。
- スポーンエッグは卵の見本を初期値とし、対応画像があれば「モブ」「卵とモブ」を個別に選べます。色違いの種類は候補欄で選んでからボタンを押します。
- 設定形式 v6 で色調整の有効状態と画像ごとの値を保存。v1〜v5 も読み込めます。

## v0.4

- 複数の JAR・ZIP・PNG から見本を選べるようになりました。旗や草木、バケツの各パーツの見本も自動で選びます。
- グラデーションのドット幅を自動判定します。強さ・最短の長さ・幅は数値でも指定できます。
- 「近い色だけ陰影を残す」と、見本なしでも使える彩度・明るさ・コントラストの調整を追加しました。
- 3D で半透明の面を重ねて表示し、別パーツの画像にも移動できるようにしました。設定は v5 で保存し、v1〜v4 も読み込めます。

## v0.3

- 金のリンゴとエンチャントされた金のリンゴの輪郭が実を覆う問題を修正。反転した輪郭用の面を描画方向で判定し、ブラシの当たり判定にも反映します。
- ファイル選択と編集画面を分離。「配色」と「ブラシ」を切り替えて使えます。
- 右上から日本語・英語・簡体字中国語を選べます。

3D は直方体モデルの簡易プレビューです。ゲームの特殊効果、動的な着色、パック固有の条件分岐には対応していません。アニメーションのプレビューは先頭フレームを使います。ゲーム本体と素材は同梱していません。

## English

Download [PaletteForge.html](./PaletteForge.html) using **Download raw file** and open it in Chrome. Pick a ZIP, MCPACK, PNG or TGA as the original. Pick one or more palette sources in those formats or a client JAR. Use **Colors** to choose the mapping and **Brush** to edit regions. Drag to paint, right-drag to orbit, and press Ctrl + Z to undo a stroke. Save the current PNG or export the pack with only checked textures recolored. Use **Project** to save settings and reload them with the same input files.

With a client JAR, automatic matching can follow static item models and combine multiple textures, such as both halves of a bed. **Estimated** entries use related colors, such as dyed wool for a banner. They start checked. To exclude them, clear the search, filter by **Estimated only** and uncheck the visible rows. Restoring an older project leaves newly matched rows unchecked.

Select several JAR, ZIP, MCPACK, TGA or PNG files at once. The first matching path wins, and duplicate sources remain selectable. Use the part buttons under a 3D model to inspect separate palettes. Water, foliage and banners can use processed samples. Choose **Use raw samples** to opt out. Related textures can include berries, emissive flowers and fishing hooks.

Choose **Global** or **Current only**. Check preservation, close matches, gradients and color adjustments independently. Spawn eggs default to the egg palette. Where available, pick a mob or combine both per image. Both previews show pixel dimensions. The count below shows how many pixels changed color. Set gradient strength, minimum run and pixels per dot (0 detects upscaling). Projects through v4 default to 1 pixel per dot. Use **Adjust without a palette** after choosing the original to change saturation, brightness and contrast directly. The preview blends translucent layers. Export preserves original alpha.

The texture list previews originals. Use × to remove a reference or exclude a swatch, ↶ to restore a color, or **Undo palette change** to reverse the last change. Combine tool sets and switch between icon and held textures where available. **Reduce color bleed between parts** uses neighboring colors and shared swatches. **Preserve mirror symmetry** mirrors gradients on symmetric axes only. Bed icons can use Bedrock-style reference paths. Ominous banners and pattern templates use estimated palettes.

Under **Gradient type**, choose palette blending, lightness, saturation or both. The last three work without a reference. Grays stay gray in saturation mode. Mirroring checks silhouettes in each animation frame and disconnected parts, and mirrors intensity while retaining the original details. Two mirrored dots have equal intensity. The status shows how many pixels were affected. Color bleed reduction keeps exact matches and uses material names only as hints.

**Version 0.10** searches both inputs. Type `sword` in the left search box to see 3D models, originals and palette images. Load a client JAR as a palette source to include vanilla images. Click a count to filter, and click it again to show all results. Open a model to see it in 3D or an original to view its pixels. Reference previews do not modify the original. Add or replace a reference and confirm in the picker. Model references use the entire indicated texture. The picker can load more results in groups of 300. Export still operates on original files.

**Version 0.9** adds **Review changes**. Compare checked images before export, sort by largest OKLab color shift (Δ × 100) or changed percentage, and exclude results across all pages. Click an image to apply the selection and edit it. Cancel discards changes to this selection. Stop a scan or export between files.

Use **Limit automatic color to this model** in 3D to restrict automatic edits to one model’s texture area. Search long model lists and press Enter to display the first match. Changing the preview does not move the area. Manual edits still apply. Models that share pixels will change together. Settings v9 save the area and the app reads v1–v8. Undo and redo up to 25 strokes per texture on the 12 most recently painted textures with Ctrl+Z and Ctrl+Y. History is kept only in this session.

Version 0.8 supports unencrypted Bedrock resource packs on either side. Search by entity ID or filter the original by subpack. Export includes checked images across **all** subpacks. Select palettes manually for shared atlases. Detected material maps and the manifest are preserved. The same UUID may conflict with an installed copy. Static cube previews do not run animation controllers. True-color 24/32-bit TGA files can be raw or RLE and are written uncompressed after edits.

Version 0.7.1 speeds up pack loading, texture switching, tone adjustments, rotation and ZIP export. Existing v8 settings still work.

The 3D preview supports cuboid models and the first animation frame. In-game effects, tints and pack-specific conditions are not simulated.

## 简体中文

使用 GitHub 的 **Download raw file** 下载 [PaletteForge.html](./PaletteForge.html)，用 Chrome 打开。选择原始 ZIP、MCPACK、PNG 或 TGA，再选择配色来源（以上格式或客户端 JAR）。在「配色」中选择转换方式，在「画笔」中局部编辑。左键拖动绘制，右键拖动旋转，Ctrl + Z 撤销一笔。可保存当前图片或导出整个资源包，只有勾选的图片会重新配色。通过「项目」保存设置，下次打开相同的原图和参考图后即可恢复。

使用客户端 JAR 时，工具会参考静态物品模型，也能合并床头和床尾等多张参考图。标有「估算」的条目会借用相关素材的颜色，例如用同色羊毛为旗帜配色。此类条目默认勾选。要排除它们，请清空搜索框，选择「仅估算匹配」，再取消勾选当前列表。打开旧项目时，新增匹配项保持未勾选。

可同时选择多个 JAR、ZIP、MCPACK、TGA 和 PNG。相同路径优先使用第一个文件，仍可手动选择其他来源。点击 3D 模型下方的部件可查看各自的参考图。水、草木和旗帜可使用经处理的颜色，勾选「使用原始参考图」可取消处理。关联图包括洞穴藤蔓的果实、发光花朵和钓鱼浮标。

选择「全局设置」或「仅此图」，可同时勾选保留明暗、仅替换相近色、渐变和颜色调整。刷怪蛋默认使用蛋的颜色，有对应素材时可单独选择生物或两者的颜色。两张预览图都显示尺寸，下方另列变色像素数。渐变可输入强度、最短长度和每点像素数，0 为自动识别，v4 及更早的项目默认 1。打开原图后可选择「无需参考图直接调色」，调整饱和度、亮度和对比度。3D 预览混合半透明层，导出保留原图透明度。

贴图列表显示原图缩略图。按 × 移除参考图或排除某种颜色，按 ↶ 恢复颜色。「撤销色板更改」可回退一步。可批量添加工具，按需切换图标和手持贴图。「减少部件之间的串色」参考相邻颜色和共用色。「保持左右或上下对称」只在原图对称的方向上镜像渐变。床的图标支持基岩版参考路径，不祥旗帜和旗帜图案模板采用估算配色。

在「渐变类型」中可选参考色插值、明度、饱和度或两者。后三种无需参考图。饱和度渐变不会改变灰色。镜像功能按动画帧和独立部件的轮廓判断对称方向，保留原图细节，只镜像渐变的强度。两个对称像素的强度相同。状态栏显示受影响的像素数。防串色功能保留完全匹配的颜色，材质名称只作为参考。

**0.10 版**可在左侧输入 `sword` 同时搜索两个输入中的 3D 模型、原图和参考图。要包含原版图片，请先将客户端 JAR 作为参考来源加载。点击数量筛选，再次点击显示全部。选择模型打开 3D 视图，选择原图打开 2D 视图。预览参考图不改变编辑内容。添加或更换参考图后请在选择窗口确认。模型参考色取自所示的整张纹理。参考图列表每次可继续加载 300 项。导出仍以原图为单位。

**0.9 版**新增「检查更改」。可以对比已选图片，按最大色差（OKLab 距离 × 100）或更改比例排序，跨页排除搜索结果。点击图片即可应用选择并编辑。取消会放弃本次选择更改。检查和导出可在图片之间停止。

在 3D 界面中选择「仅对当前模型范围自动配色」。模型较多时可搜索名称并按回车显示首个匹配项。切换预览不改变已选范围。范围外的手动编辑仍然生效，使用相同像素的模型也会改变。设置 v9 保存所选范围，仍可打开 v1 至 v8。使用 Ctrl+Z 撤销、Ctrl+Y 重做，当前会话保留最近编辑的 12 张纹理各 25 笔操作。

0.8 版支持将未加密的基岩版资源包用作原图或参考图。可按实体标识符搜索或按子包筛选原图。导出包含所有分组中已勾选的纹理。共享图集请手动指定参考图。识别到的材质贴图和清单将保留原样，相同的 UUID 可能与已安装的资源包冲突。静态方块模型预览不执行动画控制器。支持未压缩及 RLE 压缩的 24/32 位真彩色 TGA，修改后以未压缩格式保存。

0.7.1 版优化了资源包加载、贴图切换、调色、旋转和 ZIP 导出。可继续使用 v8 设置。

3D 预览支持长方体模型和动画首帧，不模拟游戏内特效、染色及资源包特有的条件设置。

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
python -B test_controls.py
```

The tests create their own images and packs locally. They check inverted outlines from five angles, all three languages, model-based matching, estimated palettes, palette merging, brush undo, settings translucent layers, dot grids, adjustments and exported pixels.
