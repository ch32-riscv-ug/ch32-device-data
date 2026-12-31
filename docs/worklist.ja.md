# 作業リスト

README自動生成の対象は**データシートとEVTを持つ12リポジトリのTOP**と**org TOP（.github）**です。両方とも特殊処理なしの全自動生成を目標にします。根拠は[docs/extraction-survey.ja.md](extraction-survey.ja.md)、データ構造は[evidence/README.ja.md](../evidence/README.ja.md)。

状態: ✅完了 / 🔜次 / ⬜未着手 / ❓要確認（人の判断待ち）

**解決済みの項目の詳細は [worklist-archive.ja.md](worklist-archive.ja.md) に移した**（2026-08-25 棚卸し）。
この文書に残るのは、索引表と、まだ生きている項目だけ。

## 進捗

テーブルごとの信頼度は [table-reliability.ja.md](table-reliability.ja.md)（どのテーブルがどこまで固いか・既知の穴の所在）。


| 区分 | 完了 | 残り |
|---|---:|---:|
| データ収集 | 11 | **0**（A11を2026-09-01に受入） |
| README生成 | 7 | 0 |
| 画像 | 3 | 0（C3 は 2026-11-04 に閉じた。C1・C2 は 2026-09-16 に閉じた——C1 は133枚の実測で切れ0・名前の食い違い0、C2 は `evidence/figures.csv` で生成 README がページ直リンクになった） |
| 検査・運用 | 17 | 1（D7。**再生成のCI化は見送り**——下の D7 に実測と理由） |
| PDF構造化 | 4 | 0（**D19 も 2026-09-16 に完了**——最後の項目「境界で1字が重なる隣接セル」のツール側が0件になった。残るのは版面がそう刷っている2種だけ。**D18は2026-09-10に完了**——PDFを直接読む生成器が実行経路から居なくなった） |
| consumerからの依頼 | 15 | 2（**R-37（X035 USER bit 3〜7）を2026-10-02に回答——表に既にあった**。**R-36（綴りで照合してよい列＝`columns.csv` の `spelling`）を2026-10-01に受領・同日実装**。**R-35（ESIG・VREFINT）を2026-10-01にcoreから受領・同日実装**。**R-33・R-34（契約外の表を公開面へ）は2026-09-30に受領・同日公開**——公開面を `index/` の下だけにした。[public-surface](public-surface.ja.md)。**R-28〜R-30を2026-09-01にch32rvから受領、翌日までに3件とも資料から取れるぶん完結**。R-29は完全解決（debug_wiring＋全27 series確定）、R-28は**納品受け入れ済**（実測6台と全一致・gap 7は2026-10-08に公式EVTから補完済み）、R-30はRMから取れるぶん完結（option 2表＋WRPR粒度。残りは実測照合）。R-27 は H417 の実測待ちが1行。R-20は機械収集ぶんまで、残りはconsumerの要否次第） |
| 表示（G系） | 13 | 0 |
| 既知の穴（F系） | 67 | 8（下の F 台帳で ✅ が付いていない行の数。資料側の記録が F-7・F-33・F-43〜46・F-62・F-63。**F-51 は 2026-09-23 に資料側が直って解決**（英語版 RM 1.7→1.8 の格子が値1を PF12/PF13/PE7 に当てた）。**F-76**（`CH32V006K8U6` を datasheet が書いていない）は 2026-09-16 に解決した——資料側の穴は残るが、EVT が名乗る型番を兄弟の規則で目録に入れて出荷品に追いついた。F-4 と F-24 は残りだけが資料側で実害なし。**ツール側の穴は0**——F-74（条件の添字が離れる）は 2026-09-16 に解決した。F-68（格子が言っているのに `basis` が言わない）は 2026-09-16 に残りも解消した（pad の綴り・合成名・`LPT_INn`・ETH の接口名で 193 行）。残った ADC のトリガは資料の食い違いで F-73。F-61（論理積の条件を `(field, value)` で表せない remap 格子）は 2026-09-16 に**案 C**（新しい表 `pin_conditions`）で解決した。F-71（ページ境界で割れた rowspan セル）と G13（折り返しを群と読む）は 2026-09-16 の `CH32X035DS0.en` V2.3 受入で見つけて同日に修理した。同日の**サブエージェント監査が見つけた4つ**のうち F-67・F-69・F-70 は同日に修理。F-66（`basis` が実際に効いた出所を言っていない）は同日に修理した。F-64（signal を先に合わせて食い違いを対にする）と F-65（自動更新に台帳の再記録を足し、`workflow_ledger` で機械化）は 2026-09-15 に修理。F-60 は 2026-09-10 に修理（見出しを読めない表が前の格子を終わらせていなかった）。F-57・F-58 は 2026-08-29、F-59 は 2026-09-04 に解決） |

（2026-08-25 棚卸し＋2026-08-28 の監査ぶん。次にやる順は [次の作業](#次の作業優先順) にある）

## 着手順の方針

1. **自動取得できるもの**を先行（原典から機械抽出。腐らない）
2. 次に**自動取得できず更新頻度が低いもの**（一度書けば持つ）
3. **自動取得できず、そこそこ更新するもの**は「検出だけ自動化」して運用でカバーする

| 対象 | 更新の起点 | 頻度 | 検出手段 |
|---|---|---|---|
| エラッタ本文 | datasheet改版 | 年数回 | ✅ `scan_errata.py` |
| 翻訳辞書 | 新シリーズの未知ラベル | 新シリーズごと | ✅ CJK検査（CIが落ちる） |
| 画像 | 新シリーズ・新パッケージ | 新シリーズごと | ⬜ C2 check_images.py |
| 上流ツールの版 | MounRiverのリリース | 年数回 | ✅ `toolchains.yml`（週次・API取得） |

**載せないもの**: Arduinoコア・ツールチェーンの**チップ別対応状況**は生成物に入れません。自分たちがコントロールできない上流の状態を写すと必ず陳腐化し、しかも検出手段がないためです（サンプルの存在を対応宣言として扱わないルールとも整合）。org TOPからorg内リポジトリへのリンクは、リンク自体が腐らないので維持します。

**上流ツールの「版」は別**（2026-08-27）: どの `MRS_Toolchain_*` が最新か、は上流が公開しているJSON APIから機械で取れるので `catalog/toolchains.csv` に持ちます。上の表でいう1（自動取得できる）で、腐れば差分か赤いrunとして出ます。載せないのは**チップ別の対応状況**——人が書き写すしかなく、検出手段がないもの——だけです。

この方針により、残る全項目が「自動取得」か「人が書くが機械が検出する」のどちらかに収まります。

## A. データ収集

- [x] ✅ **A1 エラッタ** — 21件、全件が中英両版のページ根拠つきconfirmed。`pipeline/extract/scan_errata.py`で増分検出（NEWがあれば終了コード1）
- [x] ✅ **A11 消費電流とウェイクアップ時間** — **受入完了**（2026-09-01・判定はユーザー委任で実施）。経緯: **一度実装して差し戻した**（2026-08-29）。取れた行そのものは有望だった（`I_DD` 83行・`t_wusleep`/`t_wustop`/`t_WUSTDBY` が全 series・`I_HV`）が、**土台が不健全**だと分かったため入れていない。<br>**分かったこと**: `build_operating.py` の表の探し方は**キャプション駆動**で、`MARKER` が名指ししているのは「一般動作条件・発振器・ADC 特性」だけ。消費電流・Flash・I/O・リセット・低消費モードの表は、**「マーカーが当たったページの次のページも1ページだけ見る」という継続規則で偶然拾えていただけ**で、どの表が読まれるかがページ割りに依存する。その結果**中英で読む表の集合が食い違い**、記号での対応付けがずれて、`I_DD` 83行のうち18行が conflict になった——**資料の食い違いではなく私の抽出の食い違い**。両論を basis に残す規約は資料が食い違ったときのもので、抽出が食い違ったものをそこに流し込むのは規約の悪用になる。<br>**新しい経路のPoC（2026-08-31）**: PDF→構造化JSON→構造検査→値抽出→確認HTMLへ分離した（[実測と形式](structured-extraction-poc.ja.md)）。V003・L103・H417・V007の消費電流/ウェイクアップ対象表で、JSON経由とPDF直読みを比較し、**V003 86行、L103 zh184/en168行、H417 zh109/en110行、V007 zh/en64行が記号・min/typ/max・単位まで全件一致**。V007の英版 `3-9-2` 重複と、タイミング図を表と誤認した候補も値抽出前に検出した。これは今後の**全datasheet＋RM移行の回帰標本**として残す。全体bundle案、review sidecar、Markdown/HTML、移行計画はD16で文書化済み。正本CSVは未変更。<br>**新経路でのcandidate生成が完了**（2026-09-01・D18工程4）: `pipeline/extract/datasheet/extract_low_power.py`が**caption選定**（ページ割りに依存しない——旧実装の根因を除去）・**断片の結合**（列数が同じなら位置、違えばx座標の和集合。続き断片の繰り返しheader行はstateに触れず飛ばす）・**表番号スコープの2段階zh/en照合**で**1,208行**を生成（confirmed 1,200・conflict 6・reference 2。I_DD 1,054・I_HV 52・t_wu系51ほか）。**全16 datasheetでzh/enの行数が完全対称・偽conflictゼロ**（旧実装は18件）。conflict 6件は原文突き合わせで**全て資料側の齟齬と裁定**——H417のstop電流3件（en 2.4/1.4/1.3 vs zh 4.4/1.8/1.7 mA）・L103のt_wustop（en 7us/zh 13us）・V006の待機電流（10.6/10.7uA）・V407のt_WUSTDBY（en us/zh **ms**の単位差）——受入時に資料側の問題台帳へ。reference 2件はL103の`I_DD_VBAT`（en版だけが行を持つ・単位欄なし）。candidateは`.cache/pipeline-candidates/operating_conditions_with_a11.csv`で、**凍結1,588行は不変**（unchanged 1588/missing 0を`compare_csv`で機械確認）。**受入と正本切替**（2026-09-01）: `index/operating_conditions.csv`は**2,796行**（confirmed 2,575／reference 181／conflict 40）になり、正本生成元は[`pipeline/extract/datasheet/build_operating_conditions.py`](../pipeline/extract/datasheet/build_operating_conditions.py)（凍結ロジックの基礎行＋A11行。再実行同一を確認）。受入の最中にmirror自動更新で**CH32X315DS0のzh版が改版**され、基礎行2行がconfirmed→conflictへ（新zh版はFlash時間`t_prog_page`/`t_erase_sec`のmaxを書かない）、A11側にX315のI_DD典型値改定2件が加わった——**計10件のconflictは全て原文裁定済みの資料側齟齬**で両論をbasisに記録（原本が動けば合意が崩れてconflictに降格する、という設計どおりの挙動）。**zh単独版の扱いは決着**（2026-09-02調査）: どちらも**WCHの比較表にまだ無いSKUの文書**だった——`CH32V006DS2.zh`は実は**CH32M006（A8U7）のdatasheet**（35ページ・電気特性フル装備）、`CH32M030DS2.zh`は**M030の新variant K9U7/C9U7**の引脚定義補遺。catalogは比較表の写しなので行の置き場が無く、**抽出しないのが正しい**。比較表にSKUが載れば日次update経由でproductsに現れ、通常経路が拾う（文書は変換済み・preview可読）。<br>**将来の順番**（本番移行の事前調査は **D17**。`operating_conditions.csv` を最初の移行CSVにすると決めた——2026-09-01): (1) PDF直読みを構造化bundleへ置き換える、(2) 承認済み表だけから中英を照合、(3) 既存1,588行を不変に保ったまま追加する。表パーサ規則は、結合セルの引き継ぎを**記号が変わったら捨てる**、値の列を割るのは**同じ名前が2箇所以上にある表だけ**——普通の min/typ/max 表を3行に割る回帰を試験で固定する。
- [x] ✅ **A2 電気的特性** — `index/operating_conditions.csv` 全27 series（2026-08-29 に 304 → 1,588 へ拡張。当初は62行でクロック上限F_*と動作電圧V_DDだけだった。**2026-09-01、A11の受入で2,796行に**——正本生成元はD18の`pipeline/extract/datasheet/build_operating_conditions.py`へ移行）。クロック・電源電圧・発振器・ADC・Flash・I/O レベル・リセットのタイミングまで。**採る行は記号の一覧ではなく「頭字が名乗る物理量に単位が合っているか」で決める**（`UNIT_FOR`）
- [x] ✅ **A3 remap** — `remap_fields`/`remap_routes`。**2026-09-16 に `remap_routes` の確定化を済ませた**（案 B。datasheet の pin 表と application manual の両方が述べている経路が `confirmed` 4,354行・片方だけが `reference` 483行・`conflict` 1行）。併せて `basis` の版の印が `:en` の決め打ちだった嘘を直した（F-75）。`remap_fields` には**行ごとの確度を付けない**と決めた（同日）——行が複合で列ごとに出所が違うため。代わりに consumer が書く `bits` を固定した: header と manual が同じ register に違う bit を言ったら `conflict`（全corpus実測 0 件）。2026-08-20に作り直し: `bits`がbitごとにregister名を持つようになり、PCFR1とPCFR2にまたがるselectorを表せる。`peripheral`/`role`列で`TX1`/`UTX`/`USART1_TX`の綴り差を吸収。value=0の既定経路を同じ表に収録。CH32V407/V467はRM未mirrorでも header+datasheet から生成する。`tools/check_tables.py`が表だけで整合を検査する（bit形式、値の幅、route値がvalid_valuesに含まれること）
- [x] ✅ **A4 公称主周波数** — U2/U1が最初に見る値。**現状は誤解を招く**: CH32V003のMax clockが電気的特性の50MHzで出るが、公称は48MHz（DS1ページ目「48MHz system main frequency」）。product_attributesには8シリーズ分しか無く自由文（`Max: 144MHz`、`40MHz@Zero-wait; Max: 192MHz@Non-zero wait`）。DS第1章の特徴リストから全シリーズ抽出し、`Main clock`列と`Fmax (HCLK)`列を分離する
- [x] ✅ **A5 EVT例題索引** — U1/U3への効果が最大。材料は全12リポジトリの`EVT/<FAMILY>_List_EN.txt`（周辺→例題→1行説明のツリー）に揃っている。パースして`evidence/evt_examples.csv`へ
- [x] ✅ **A6 機能フラグ（USB/Ethernet/CAN/PD/DVP…）** — `evidence/features.csv`新設（2026-08-23）。比較表からは作れない（[調査結果はarchive](worklist-archive.ja.md)）ので、**機能説明章の節見出し**を採った。節番号は言語に依らないので中英が厳密に対応する
- [x] ✅ **A7 メモリマップ** — `index/memory_map.csv`新設（2026-08-23）。**DS 1.2章ではなくEVTヘッダーの`*_BASE`から**。相対の連鎖を解く処理は`extract_addresses`が既に持っていた
- [x] ✅ **A8 書き込み方式** — **A6の副産物**（2026-08-23）。`1-wire Serial Debug Interface (SDI)`／`2-wire SDI Serial Debug Interface`が節見出しとして立っているので、`curated/`への手書きは不要だった
- [x] ✅ **A10 型番×能力の縦持ち索引** — `index/capabilities.csv`新設（2026-08-29。1,828行）。`evidence/product_attributes.csv`（155種類の綴り・1,844行）**だけ**から作る。`index/parts.csv`は横長なので比較表の属性を13列しか持てず、残りは綴りを知っている人しか引けなかった。属性→能力の対応は**総当たりの辞書**（`pipeline/build/build_capabilities.py`の`CAPABILITIES`）で、regex で畳まないのは`adc`（チャネル数）と`adc_unit`（ユニット数）のように**似た綴りで意味が違う**ものが混ざるため。辞書に無い属性が現れたら生成が落ちる。`stated`列が資料の言い方（`count`＝素の整数1,182行／`marker`＝`√`160行／`text`＝`8+2`等365行）を言い、`count`が入るのは`stated=count`のときだけで**数える規則は当てない**。**新しい PDF は読んでいない**（既存の証拠の並べ替え）
- [x] ✅ **A9 割り込みベクタ表** — `index/interrupts.csv`新設（2026-08-23）。**RM側と書いたのは材料の見落とし**で、EVTヘッダーの`IRQn_Type`列挙が番号・名前・説明を全部持っている。variantで番号が入れ替わるので`#if`の条件を`condition`列に持つ

## B. README生成

- [x] ✅ **B1 12リポジトリのTOP生成** — Series/Documents/比較表/ピン表/remap/Errata/Diagrams。日次でミラーが取得
- [x] ✅ **B2 org TOPの生成** — 現行はリポジトリ一覧＋横断文書＋toolchain
- [x] ✅ **B3 org TOP「型番から探す」** — **今あるデータだけで作れる**（series.csv: series→family、products.csv: part_number→family）。CH32M007がCH32V006に、CH32M103がCH32L103に、CH32V317がCH32V307に入っている件が検索者に見えるようになる。～~これができれば`curated/readme-extras/CH32V20x.md`（V205分離の手書きNotes）を削除して**特殊処理ゼロ**にできる~～ → **この見通しは誤りだった**（2026-08-24に確認。手書きNotesは消さない。[記録](worklist-archive.ja.md)）
- [x] ✅ **B4 節構成の組み替え** — `build_readme.render`がU1→U2→U3順（Quick start → Series → Product comparison → Pinout reference → Pin definitions → remap → Block diagrams → Errata → EVT examples → Documents → Evaluation boards → Reference）。棚卸しで確認（2026-08-26）
- [x] ✅ **B5 org TOP「機能から探す」** — `feature_tags.csv`（tag→series）から`## Find by feature`表をorg TOPに生成（2026-08-26）。datasheet粒度のタグ（`precision=datasheet`）はその旨を注記
- [x] ✅ **B6 評価ボード情報** — `eval_boards.csv`（117行）から`### Evaluation boards`節を生成済み（`eval_board_lines`）。棚卸しで確認（2026-08-26）
- [x] ✅ **B7 Series表の`varies-by-package`を空欄にしない** — 利用者の指摘（2026-08-27）。CH32V303/V305のFlash・SRAMが`-`だったのは「資料に無い」ではなく「型番で違う」。`series_bytes`が型番側の実値を全部並べる（`128K/256K`）。**空欄だと不明との区別が読む側に付かない**のが理由。複数値になる族のREADMEには読み方の1行を添える。影響: V006・V103・V20x・V307の4リポジトリ

## C. 画像（保留）

**現時点では生成READMEに画像を使いません。** ピン配置図は「パッケージ→型番→データシート」の
対応表で代替しています。**留保の理由は切り出しの品質ではなくなった**——2026-09-16 の実測で
C1（切り出し品質）は閉じたので、あとは**採否そのものの判断**（C3 の構成図が17シリーズ分
揃わないこと、画像をミラー側リポジトリに置く運用）だけが残っている。

- [x] ✅ **C1 切り出し品質** — 2026-09-16に**測り直したら、残っていたのは1つだけ**だった。
  `pipeline/extract/images/extract_images.py` は **133枚**（architecture 27・pinout 81・package 25）を生成する。
  - **図の縁**: `check_images.suspicious` が挙げるのは133枚中**1枚**（`pinout_CH32V407WEU6_QFN68`）で、
    これは**偽陽性**。版面を描画して確かめたところ、`CH32V407DS0` p.20 は**ピン番号 18〜34 を
    フッタ罫線の上に刷っていて**（字形は y=774.35..782.28、罫線は 780.6..781.0）、図の帯に
    罫線が入るのは資料側の版面どおり。切れている画像は**0枚**。
  - **ファイル名と図中型番**: 実測は 81名中**7件**。うち**5件はツールの不具合で直した**——
    `find_pinouts` の `done`（代表型番の図で作ったか）が**文書ごと**だったので、同じピン配置を
    複数のデータシートが描くとき（`CH32V002F4P6` の TSSOP20 は V002・V004・V006 の3冊にある）
    **あとの文書が代表型番の図を上書き**していた。`main` で持ち回るようにして 7 → 2。
    残る2件は**検出側の誤り**で、版面の見出しは `CH32V103Cx`・`CH32V303RxT6/CH32V303RCT7` と
    伏字・スラッシュを含む。伏字を展開して当てると**食い違いは0件**。
    出力の注記を展開後の `parts[0]` から**版面に刷られた見出しそのもの**に変えて、
    この照合を出力だけで再現できるようにした。
  - **⛔ 縁の偽陽性を消すために本文下端を罫線の外まで広げる案は戻した**——`body_bounds` の
    既定（`page.height - FOOTER`）より罫線由来の値のほうが下になるページで、罫線を跨ぐ図が
    拾えるようにする案。V407 のピン番号は完全に入るようになるが、**12枚が動いて2枚が悪くなる**
    （`package_LQFP64`・`package_QFN68X7` が余白ごと広がり、フッタ罫線が画像の底に入る）。
    **再突入の条件**: 罫線を図の一部として扱うか外すかを、図ごとに決められる材料が要る。
- [x] ✅ **C2 ページ番号リンク** — 2026-09-16に `evidence/figures.csv` を新設して実装した。
  生成 README の `Packages & pinout drawings` の `[en]`/`[zh]` が `#page=N` 付きになり、
  読者が表紙ではなく図そのものに着く（12ファイル・81行が変わった）。
  - **表の形**: `series, part_number, kind, document, page_zh, page_en, confidence, basis`。
    `kind` はいま `pinout` だけ。**`page_zh`・`page_en` を別の列に持つ**——両版で割り付けが
    違うのは食い違いではないので、この表は構造上 `conflict` を持たない。**103型番すべてが
    両版に図を持つ**ので全行 `confirmed`。
  - **読み手は bundle**（`pipeline/extract/datasheet/extract_figures.py`）。PDF は開かない。
    素直に書くと落ちるところが2つあった: **(a) 章の終わりは行の順で決まる**
    （`CH32V003DS0.en` は p.13 の一番上に SOP8 の図を置き、その下に `2.2 Pin Description`
    が来る。ページ本文をまとめて見てから語を探すとこの図が丸ごと落ちる）、
    **(b) 見出しの型番が語で割れる版がある**（`CH32V006DS0.zh` p.12 は `CH32V0 06F8P7`。
    間隔が近い隣の語と繋いだ綴りも試す）。
  - **中文版の章見出しの綴りは `引脚排列`**だった。凍結tool `pipeline/extract/images/extract_images.py` の
    `PINOUT_CHAPTER` は `引脚分布|引脚图` しか持っておらず、**英語版しか読まないので
    誰も気づいていなかった**。全16冊の中文版がこの綴り。
  - **図の見出しは型番に見えて型番でないことがある。** 2026-09-16 に ArduinoCore-CH32 から
    「`CH32V006E8R1` が `CH32V006DS0` に在るのに `products.csv` に無い」と報告があったが、
    **これは型番ではない**——版面が刷っているのは `CH32V006E8R`（温度グレードの桁を省いた形。
    zh p.10 x=258.00..322.55 y=555.91）で、続く `1` は**図の左側のピン番号**
    （x=170.16..174.46 y=562.61、6.7pt 下）。ページ本文を平坦化すると隣り合って見える。
    全corpus走査でも `CH32V006E8R1` はこの2箇所（zh p.10・en p.14）だけで、どちらも同じ形。
    `CH32M006A8U6`（`CH32V006DS2.zh` p.35）も同じ類で、**命名規則の説明の例**
    （`系列产品命名规则举例：`）であって订购の行ではない。
  - **受入は全206（103行×2版）を別の読み方で読み直した**。主は**ミラーの原本 PDF**を
    pdfplumber で開き、**語の座標を使わない読み方**（行の綴りから空白を落として `CH32` の
    位置で切る）で読む実装——**191が一致・食い違い0**。残る15は `extract_text_lines` が
    図の中の見出しを行として返さないためで、別々に当てた: 英語版7件は凍結tool
    `extract_images.py`（3つ目の実装。PDF直読み＋`extract_words`）の版面と**ページまで一致**、
    中文版8件は**原本を描画して目視**（`CH32V002DS0.zh` p.10 の F4P6/F4U6、`CH32V004DS0.zh`
    p.10 の F6P1/F6U1、`CH32L103DS0.zh` p.13、`CH32M030DS0.zh` p.13、`CH32V205DS0.zh` p.14）。
    英語版はこれとは別に、凍結tool が版面を報告する90行とも**食い違い0**で一致している。
  - 検査は `check_tables.figures_sane`（型番と document の対応・ページが正の整数・
    confidence がページの数と一致・`basis` の `p.N` が列と同じ・**全型番に行が在ること**）。
    **5通りに壊して落ちることを確認**した。
- [x] ✅ **C3 シリーズ構成図** — 2026-11-04 に閉じた。**WCH の製品ページに公式の系统框图がある series だけ載せ、無い series のために描かない**（ユーザー判断）。製品ページの本文は API（`getArticle?alias=<SERIES>.html`）から取れ、27 series 中 21 に図がある。無い 6（H415・H416・V305・V467・X033・X305）は個別の製品ページが無い。`tools/fetch_system_diagrams.py` が `curated/system-diagrams.csv` を書き、画像を mirror の `image/system_<SERIES>.<png|jpg>` に置く。生成 README の Block diagrams は公式の図＋畳んだデータシートの内部構成図。WCH は図を差し替える（2026-10 に多数）ので、ときどき再実行して差分を見る。`tools/build_system_figures.py` の自前生成は使わない

## D. 検査・運用

- [x] ✅ **D1 参照結合検査** — `tools/check_tables.py`が全51テーブル（目録8・証拠33・索引10）の参照結合・書式・数の不変量を検査（`check_counts.py`が比較表の数とpin側の数を突き合わせる）
- [x] ✅ **D2 中国語混入検査** — `#`より左のデータ列にCJKがあればCIが落ちる
- [x] ✅ **D3 エラッタ増分検査** — `pipeline/extract/scan_errata.py`（ミラーPDFが要るのでCIではなく手動運用）
- [x] ✅ **D5 画像の検査** — 寸法異常と同一切り出しの共有を機械検出（目視の前段。実際に4件の欠損を捕捉）
- [x] ✅ **D6 読んだ原典の版を記録** — `catalog/sources.csv`新設（2026-08-23）。mirror 12本のcommitとその日付。**生成時刻は入れない**（毎回書き換わると「差分が出たら異常」の判定が使えなくなる）。生成物の差分の原因を「入力が変わった」と「再生成を忘れた」に切り分けるため
- [ ] ⬜ **D7 生成のGitHub Actions化** — 日次起動・datasheetかEVTが変わっていたら全生成。**計画のみ**（下記）。抽出の作り込みが落ち着くまでは手動
- [x] ✅ **D16 PDF構造化ワークフローのPoC・実現可能性・移行計画** — 対象を電気特性に限定せず、**datasheet全34版＋RM全21版**と定義。原本PDF→ページ物理層（L0）→ページを跨ぐ文書論理層（L1）→review・注釈層（L2）→領域別抽出という候補を[PoC最終報告](structured-document-workflow.ja.md)にした。V003英版datasheet 37ページは本文・語・図形・表・結合セル座標が旧経路と全件一致し、`extract_products`の4型番も一致。V003英版RM 188ページを変換し、`extract_registers`も310 fields・notes 16件まで一致した。既存`tools/`とCSVはbaselineとして凍結し、新実装は工程別の`pipeline/`で並走、入力bundleが揃ったCSVから旧新比較後に置き換える方針。原文block IDは表示分割と独立させ、将来HTML anchorとしてCSVからURLで指せる。人向け表示を文書・章・原本ページのどの単位にするかは未決定。**このlayer・schema・IDは本番仕様ではない**。実作業開始時に文書inventory、既存tool、変換engine、難所fixture、性能、結合規則を再調査し、architecture decisionと本番schemaを決めてから実装する。**今回の範囲はここまで**。正本CSVと本番経路は変更しない。**その再調査を D17 として起こした**（2026-09-01）
- [x] ✅ **D17 PDF構造化の本番移行・事前調査** — **完了**（2026-09-01。同日着手・同日完了）。調査報告は[structured-migration-survey.ja.md](structured-migration-survey.ja.md)——項目1（inventory再棚卸し）✅: 55版＋将来10版の所在・SHA-256・ページ数を確定、欠落0・複数mirror写し全一致、**zh/enで版番号がずれる文書3件を発見**（M030DS0・X315DS0・X315RM）。項目3（fixture）は11難所×7文書で確定、項目4（engine選定）は**決着**——ゼロベースの候補一次調査と予備実測の上で**現行pdfplumberを本線、限界が出たら候補から追加**（pypdfium2は非空白文字完全一致・約23倍速の高速L0控え、PyMuPDFはAGPLで除外、Docling等ML系は表構造の監査用。トリガー3種を調査報告に明文化）。pdfplumber基準線を実測（変換0.31s/p・bundle 125KB/p→55版で約1.3GB・検査50ms/p）、**変換の唯一の非決定性を特定**（pdfminerがinline imageへ付けるid()由来name。1,042頁中14頁のみ、正規化で潰せる——「bundle非保存＋manifestコミット」案の成立を裏付け）。項目2（baseline走査）は方法確定・台帳は凍結時。項目5（標本監査）は第一回済み——fixture 7文書をbundle化して既知難所8種を検査、**全難所がL0に材料を残す**ことを確認。RMは表の85%がページ継続で**L1の表結合が主戦場**、zh/en対応は**caption番号だけでV003 30/30・H417 104/104の1:1（衝突0）**。header/footer roleの精度も実測（2026-09-01）——**擬陽性0**（本文の誤カットなし）だが**zh版footerを系統的に取りこぼす**（V003 zh 30/31頁等）。本番converterは反復ベースのheader/footer検出を要件にする（項目8の第一歩の成立条件。PoC exporterは該当role行をHTMLコメント化済みで仕組み自体はある）。項目8（表示用途）は確認済み（2026-09-01）——**PDFと同じ内容をMarkdown/HTMLでそのまま読む。第一歩はheader/footer除去だけ、図の扱いが主課題、分割は後**。**項目6の設計案と項目7の受入条件は同日ユーザーが「いまの方針のまま」で暫定承認**——実装で前提が崩れたら調査報告へ戻る。残余（環境差のCI検証・凍結hash台帳）と`WCH-LinkUserManual.PDF`の対象追加（同日ユーザー判断。zh 24p/en 29p・mirror済み・R-29/R-28の一次資料）は**D18**へ引き継ぐ
- [x] ✅ **D18 PDF構造化の本実装（`pipeline/`）** — D17完了・設計暫定承認（2026-09-01）を受けた実装フェーズ。仕様は[調査報告](structured-migration-survey.ja.md)の設計案（bundle非保存＋manifestコミット・L2 sidecar正本・stable ID・無効化規則）と[D16報告](structured-document-workflow.ja.md)の移行順どおり。対象は55版＋将来12版（core-manual 8・PACKAGE 2・**WCH-LinkUserManual 2**）。<br>**工程**: (0) **baseline凍結**——CSV 53表のhash台帳と凍結commitを記録し、旧`tools/`のPDF直読み19本と正本CSVを参照実装として更新停止（解除は明示的に） → (1) `pipeline/ingest`——本番converter（決定性の正規化＝pdfminerのid()由来name等、**反復ベースのheader/footer検出**、manifestだけコミット、review sidecarは正本）、67版の一括変換、CIでの環境差検証 → (2) L1結合（列構造一致。継続flagだけでは不足＝D17実測） → (3) L2 sidecar（承認・canonical ID・zh/en対応。DSはcaption番号で候補生成＝的中率100%実測） → (4) `extract`——**`operating_conditions.csv`の1,588行を新経路で再現一致→A11行を追加**（最初の移行CSV） → (5) 旧新比較→CSV単位切替（受入5条件: schema互換・説明できない欠落0・追加変更行の原文リンク・consumer検査合格・再実行同一）。<br>**早期の抽出対象**: WCH-Link manual（R-29の未記載11 series・R-28手順）とRMのdebug章・option bytes章（R-30）。完了条件はD16の5点。<br>**着手**（2026-09-01）——工程(1)のingestを実装: [`pipeline/ingest/convert.py`](../pipeline/ingest/convert.py)（D17の2欠陥を修正。決定性の正規化＝id()由来の画像名を捨てる、header/footerは**反復ベース**＝数字を畳んだ同綴りが縁から同距離に25%以上のページで繰り返す行。V003 zh/enで本文・語・表・文字は旧PoC bundleと**完全一致**、version+page footerの取りこぼしは**en 35/35・zh 30/30でゼロ**になり、TOCページでfooter/headerがheadingに化けていた12行も直った——反復判定をheading判定より先に置いたため）、[`convert_all.py`](../pipeline/ingest/convert_all.py)（catalogの67版・incremental・並列）。**manifest正本の置き場は`structured/<stem>.<lang>/`に決定**（review sidecarも同じ場所。`manifests/`はWCH APIの写しなので使わない）。環境差検証は[`pipeline/checks/compare_manifest.py`](../pipeline/checks/compare_manifest.py)＋`.github/workflows/structured-repro.yml`（週次・原本変更と環境非再現を別の出口で報告）。**凍結台帳`pipeline/baseline/tables.csv`生成済み**（54表・165,646行）——**凍結の宣言はこの台帳を含むcommitで行う**（ユーザーのcommit操作）。<br>**一括変換の実測**（2026-09-01）: **67版・11,016ページを32分（4並列）で全変換**、bundle総量1.2GB（`.cache/`・非コミット）、コミットする`structured/`のmanifest正本は**4.0MB**。2回目の起動は全67版をup-to-dateとして跳ばす（incremental確認済み）。**決定性の最終証明**: H417 RM（1,042ページ・最大文書）が本番converterの2回の独立変換で**byte一致**——PoCの14ページ非決定は正規化で消えた。**独立検証ゲート（`check_document_bundle`: schema・原本/page/geometryのhash・全ページ性・ID・bbox・表span・読み順）も全67版合格・失敗0**。<br>**(0) baseline凍結成立**（2026-09-01）: 台帳を含むcommit `8d706cd` をユーザーがpush。以後、旧`tools/`のPDF直読み19本は参照実装として更新停止。<br>**(4) 最初の移行CSVの第一関門を通過**（2026-09-01）: `pipeline/extract/pdfcompat.py`（bundle互換層＋**原本hashの入口ゲート**。bundle欠落・hash不一致は停止、PDFへのsilent fallbackなし）で凍結した`build_operating`ロジックをbundle入力で走らせ、**`operating_conditions.csv`の1,588行がbyte一致で再現**（confirmed 1,379/ref 179/conflict 30・診断メモまで同一。実行15.6秒——表検出が変換時に済んでいるためPDF直読みの数分から短縮）。candidateは`.cache/pipeline-candidates/`（正本には書かない・dual-writeなし）。比較道具は`pipeline/reconcile/compare_csv.py`（unchanged/added/changed/missingを列名まで特定。正負両テスト済み）。<br>**A11のcandidate生成も完了**（同日）: `extract_low_power.py`——caption選定・断片結合（L1「列構造一致」の最初の実装）・表番号スコープの2段階zh/en照合で**1,208行・全16 datasheetでzh/en完全対称・偽conflictゼロ**（詳細はA11の項）。<br>**最初のCSV切替が完了**（2026-09-01）: A11受入（ユーザー委任）により`operating_conditions.csv`の正本生成元が`pipeline/extract/datasheet/build_operating_conditions.py`へ移行（詳細はA11の項）。**進め方の更新**（同日ユーザー）: 途中の受入儀式は最小化し、**まず全CSV群で「新経路が従来データ以上」を達成**してからまとめて切替。カバレッジ100%へ向けブラッシュアップ継続。**CI環境差検証もクローズ**（`structured-repro.yml`緑をユーザー確認——bundle非保存・manifestのみコミット設計の最後の前提が実証された）。**残り**: 他CSV群の旧新パリティ（datasheet表群・RM本文/表群・core/package）、L1結合の一般化、L2 sidecar、zh単独版の扱い。<br>**旧新パリティのスコアボード**（2026-09-01開始。[`pipeline/extract/run_frozen.py`](../pipeline/extract/run_frozen.py)——凍結toolのコードを変えず`pdfplumber`属性だけ互換層へ差し替え、`--out`のcandidateを凍結CSVとbyte比較）: **operating_conditions＝切替完了（正本）**／**features・adc_internal・flash_geometry・debug_data＝byte一致**／**timers・memory_configs＝値一致**（差はbasisのページ番号のみ——X315RM・V407RM zhの改版でページが1枚ずれた。現行原本への追随として採用済み）。**datasheet表群も完了**（2026-09-01）: `build_all`はbundle入力・直列（`--jobs 1`で子プロセス不要）41分で102 SKU・未解決0。下流の`build_pins`/`build_tables`/`build_remap`で**12表中9表がbyte一致**——pins 4,563行・pin_functions 28,483行・product_attributes・products・errata・series・families・cores・documents。**差分3表は全て新X315 zh版由来の改善で採用**——packages（LQFP64の`?pin-table`不一致印が解消＝新版のpin表が64 leadに一致）、remap_fields/remap_routes（CH32X305の`PD0_1_REMAP`経路が各+1行＝新版で取れるようになった事実。287/4,838行）。**RM表群・EVT系も完了**（2026-09-01）: `build_registers`は**register_fields（33,365行・最大）がbyte一致**、register_blocks/registers/register_layoutsは**新X315 EVTヘッダ＋新RMへの追随**として採用（USBSSD構造体の再定義で registers 4,995→4,932行。ARGB base移動0x40023400→0x40025000は新RMのアドレス表がconfirmed）。残る全生成器の一括パリティ: **opa_cmp_registers・interrupts・systick・clock_init・clock_prescalers・clock_enables・evt_variants・pin_alternate・usbpd_plumbing＝byte一致**、**dma_requests（zhページずれのみ）・memory_map・clock_configs/sources/symbols・evt_examples・eval_boards・link_firmware・sources＝現行mirrorへの追随として採用**（実は12 mirror全部が2026-08-29に更新されていた——sourcesの記録がそれ）。<br>**凍結の明示的な例外を1件**: `build_usbpd_plumbing.py`はmain内のローカル変数が`import paths`をshadowして**単体でも常にUnboundLocalErrorで落ちる潜在バグ**（CSVを再生成しない限り誰も踏まないF-54型。パリティ実行が発見）——改名のみ修理し、修理後**byte一致**。<br>**別型CLIの2本も解決**（2026-09-01）: `extract_package_dims`は`extract()`を`build_tables`が呼ぶのでpackages.csvのパリティで実証済みのうえ、単体でもzh/en各105 entryがPDF直読みとbundleで完全一致。`scan_errata` と `extract_package_dims` は **2026-09-10 に新経路へ退役した**（第11号。`pipeline/extract/scan_errata.py`・`pipeline/extract/package/extract_package_dims.py`）。`extract_images`はasset rendererが後継。**これで凍結PDF tool 19本の全部が「新経路で従来以上」を達成——PDFを直接読む工程は実行経路から消えた**。<br>**R-29完全解決＋新経路初の新規evidence表**（2026-09-01）: `evidence/debug_wiring.csv`（WCH-Link manualの配線表＋両対応注記。zh版のページ跨ぎ表はL1結合で読む）を新設し、`debug_interfaces`が全27 series確定（詳細はR-29の項）。<br>**一括再生成entry point＝実行経路の整理**（2026-09-01）: [`pipeline/publish/regenerate.py`](../pipeline/publish/regenerate.py)——bundle再変換（incremental）→切替済みevidence（operating_conditions・debug_wiring）→下流index（debug_interfaces・conflicts・build_index）→検査3本、を1コマンドで順に呼ぶ（失敗した段で停止）。`--verify`で凍結パリティ一式＋エラッタ増分検査、`--human`で図描画→人向けMarkdown→差ゼロ検査。**全段成功23秒・実行後の`git status`差分ゼロ＝再生成の冪等を実測**。あわせてCIの赤を修理——`build_conflicts.py`のKEYSに`debug_wiring`が未登録でupdate.ymlの4連鎖が落ちていた（R-29の登録儀式の見落とし。`series`を鍵に追加、conflicts.csvは200行のまま無変化）。evidence/README両言語の生成手順とoperating_conditions節に残っていた旧tool参照（`build_operating.py`）も正本生成器へ更新。<br>**converter 1.2.0——header/footer反復検出の規則を2つ追加**（2026-09-02）: R-30の抽出が「**V00X RM zhのp198以降のfooter 32ページ（14%）が未分類**→本文行扱いになり、直前の表が『ページ末で終わっていない』と判定されてbit割当表のL1結合が切れ、復位値が欠ける」を発見。全コーパス実測で同型の取りこぼしを確認——横向きpin表ページのfooter（V407 DS enの5ページ＝縁距離が変わる）、章ごとに綴りが変わるheaderの変種（V20x DS enの3ページ）、footer位置の途中変更。原因は(綴り×縁距離)キーの25%閾値で部分群が割れること。1.2.0で**厳格帯(6%)は同綴り同距離3ページ以上で合格**・**合格した綴りは帯内なら距離が違っても余白扱い**を追加（ページ番号だけの`#`は新規則から除外——数字だけの本文を巻き込まない）。V00X zhで先行検証（role変更33行ちょうど・巻き添え0）→67版を再変換（11,017ページ・22分）→**全コーパスのrole差分72行を全件目視して全部がheader/footerと確認**（paragraph→footer 45・heading→footer 15・heading→header 7・paragraph→header 5。V20x DS enでfooterがheadingに化けていた4ページも直った）。正本CSVは不変（operating_conditions再生成もbyte一致・scan_errataのbundle出力も旧経路baselineとbyte一致のまま）。**表結合は3,759→3,770**（footer分類の修正で11本の連鎖が新たに繋がった——V00X zhのbit割当表もその1つ）、図caption 100%・警告0・67文書parity全合格を維持。<br>**工程(5) CSV群の一括切替が成立**（2026-09-02）: [`run_patched.py`](../pipeline/extract/run_patched.py)（凍結toolをコード不変・引数そのままでbundle入力実行し**正本へ書かせる**正規実行形）＋`regenerate.py --full`（build_all直列→datasheet/RM表群→EVT系→新経路evidence→索引→family README→検査、を生成手順の依存順で）。**初回実行（約1.5時間）で全正本CSV・family READMEがbyte一致**——唯一の差分（registers 9行が偽conflict化）は原本でも新経路でもなく、**`--rm-cache`が原本更新後も無検証で再利用される罠**だった（08-26製のcacheがX315 RM改版前のARGB番地0x40023400を返した。`check_docs`が捕捉→revert→**cache無しの`build_registers`をbundleで再実行して19分・差分ゼロを確認**）。対処: `--full`と生成手順からcacheを外し、READMEに実績つきで警告。**生成手順の正本もbundle入力形へ書き換え**（evidence/README両言語——PDF読みtoolは`run_patched`経由、正面玄関は`regenerate.py --full`。素の`tools/<name>.py`でのPDF直読みは実行経路の外）。<br>**人向け出力の精度向上——回転文字と偽caption**（2026-09-02、ユーザー指摘「PDFから取り込んだ表示外の文字が残っている気がする」を受けた精査）: まず**隠しテキストの疑いを棚卸し**——render_mode=3（不可視）・白文字・ページ外・1pt未満は全PDFで**ゼロ**（健全）。正体は**封装図・引脚配置図の90°回転ラベル**だった: 図がcaptionを持たない（節見出しで導入される）ためasset化されず、pin番号・pad名が**鏡順の文字**（`33DDV`＝VDD33、`3OSIM/3DDS/11CP`＝PC11/SDD3/MISO3の逆）として本文に流出——**3,515行／全datasheet**（RMは0）。大フォントのラベルがlevel-1見出しに化ける実例も（H417 DS p26「@VDD33 power」）。対策2段: (1) **renderer/exporter**——回転文字10個以上を含むcaption無しgraphicsクラスタを**独立asset**として描画し（asset 3,337→3,676）、exporterは領域に入った時点で画像を埋め込み→領域内の行は折りたたみへ（引脚配置図が完全なPNGになることを目視確認）。(2) **converter 1.3.0**——回転行をx0で列に分割しglyph matrixの向きで組み直す（`PA14 PA13 PA12/OTG_DP…`と読める形に。5,858行を再構成。回転charの`size`はグリフ幅寄りで不安定なので語間はピッチ中央値×1.9で判定）、回転行をheading判定から除外、**表caption番号regexを行頭にanchor**（「注：表21-4的…」型の参照文caption **14件を根治**）。`page["text"]`は不変なので凍結toolのbyte一致は崩れない。**検証**: role変化はlist-item→paragraphの8行のみ・caption変化は除去14件のみ・凍結パリティ6/6 byte一致・scan_errata byte一致・regenerate全緑・Markdown差ゼロ67文書・**流出3,515→76行**（残りはクラスタ外の散在ラベルで、文字自体は読める形になった）。偽caption根治で不要になった暫定decision 6件を削除し、caption除去で露出した本物の対7組（enはcaption行を印刷せず参照文のみ——15-2 GTPM×4等）＋行頭Table型参照文1件を追記録（**残差0を維持**）。<br>**左右ビュアーの偶奇バグ修正＋ページ境界のセル結合**（2026-09-02、ユーザー報告）: (1) viewer.htmlで**PDFが偶数ページだけ表示されない**——`about:blank`を挟む二段src設定がナビゲーション競合を起こし、前ページの偶奇に依存して交互に失敗していた。iframe要素ごと作り直す方式に変更（`replaceChildren`。必ず新規ナビゲーションになる）。(2) **ページ境界でセルの中身が割れた行の結合**（X035RM 3-1のMCO[2:0]説明の続き`Other: No clock output.`が独立行になっていた——ユーザー指摘）。`logical_tables.fold_boundary_spills`——結合表で「1列だけ非空・他は全部空」かつ**ページ境界（row_pagesが変わる）**の行を、直前の同列セルへ改行連結。**境界限定が肝**——全コーパス実測で境界限定1,937件は全て本物のセル続き、境界を外すと9,527件になり製品比較表の縦並びセル（`2*ADC`/`2*DAC`）を誤結合する。exporterとparityが共通で呼び、**切替済み抽出器の凍結CSVは呼ばない**（人向け出力専用・冪等）。1,937セル／50文書を結合、67文書parity緑。**継続セルはグリッドから削除**して空行を残さない（rowspanに覆われていない`_folded_rows`だけ落とす安全策——跨ぐrowspanがあれば残す）。(3) **セル内の段落復活**（ユーザー指摘「4行が1行になっている」）——`<td>`は`\n`を空白に潰すので、PDFの物理行の切れ目を`<br>`で残す（`cell_html`。MCO説明が`control:`／`100:…`／`101:…`／`Other:…`の4行に戻る）。折り返しか意図的な改行かの区別はpdfminerに情報が無く原理的に不可能だが、**原本も同じ位置で折り返している**ので物理行そのままが「差ゼロ」に最も近い。parityも同じ`<br>`変換で検査。(4) **caption無し表の偽caption除去**（ユーザー指摘「`table-3-1@1`が6つある」）——captionを持たない表（レジスタのビット図・説明表。原本でも表番号が無い）が、continuation継承で前ページの表番号（logical_id）を借りて`<caption>`に出していた。**captionを持つ表だけが`<caption>`を出す**よう変更、内部IDは追跡用にコメントへ。偽caption 22,356個が消え、残る4,225個は全て`Table`/`表`で始まる本物（67文書parity緑）。<br>**人向け出力の仕上げ——強調・ヘッダ・折り返し（converter 1.4.0）**（2026-09-02、ユーザー「表の1行目は見た目変えられる？ボールドやイタリックは取れない？」＋「セルが3行に分割」）: (1) **太字/斜体は取れる**——fontnameで判定（BoldMT/ItalicMT。全コーパスで太字3%・斜体3.5%）。converterがline/cellに`bold`/`italic`を持ち（textは不変＝正本CSV無傷。schemaに追加）、exporterが`<strong>`/`<em>`で再現（見出しは`#`で済むのでparagraph/list-item/cellのみ）。(2) **表の1行目を`<th>`**（原本の見出し行Bit/Name/Access…がそのままヘッダ。continuation断片はrow>0なので`<td>`）。(3) **セル内の折り返しと意図的改行を文字種で出し分け**（前回`<br>`一律だったのを改良）——句読点終わりは`<br>`（MCO説明の項目リスト）、識別子途中`USAR`+`T1`は直結、英単語は空白。parityはexporterの`cell_html`と揃える。<br>**PUA記号（Wingdings/Symbol）を正規化**（2026-09-02、ユーザー「大きな黒丸みたい」＝`U+F06C`）: datasheetの箇条書き等がWingdings/Symbolフォントの記号をPUA（私用領域）のまま持つ（fontで●等に見えるが文字コードは意味不明）。全コーパスで5種を実測——`U+F06C`（●・8824個）・`U+F06E`（■）・`U+F0B7`（•）・`U+F0B4`（×）・`U+F0B1`（±）。exporterの`pua_normalize`で対応記号へ（**exporterだけ**＝bundle/正本CSVは不変・再変換不要）。parityも同じ正規化で検査。<br>**二段組を分離（converter 1.5.0）**（ユーザー「二段組が段組みになっていないで左右に連結」「1ページ目のFeaturesは確定で2段組・あきらめないで」）: datasheetのoverview/featuresページは散文が2カラムで、pdfplumberの行抽出が左カラムと右カラムを**同一行に結合**する（`- QingKe…core ● 3-group analog vol`のように左右が混ざり読めない）。**見出しで限定**して安全に分離——(1) `document_type==datasheet`かつ本文に`Overview/Features/概述/主要特性/功能概述`見出し（この限定で製品比較表・bit図・pin表を除外。全51対象ページが全部overview系＝誤検出0）、(2) 列境界は表外wordのx0の中央域（幅35〜60%）最大ギャップ（X035DS0.en p1で295）、(3) 分離は見出しbottom以降を左カラム全行→右カラム全行でcrop抽出（**タイトルは全幅帯に残す**——境界で`CH`と`H32…`に裂けるのを防ぐ。見出しの重複も回避）。境界が出ないページ（左右カラムが隣接して谷が無い版）は分離せず現状維持（安全側・誤爆なし）。**試行錯誤の記録**: 中央帯密度→overview逃す、行内ギャップ→表1012件誤爆、word行頭ピーク→閾値がp1を僅かに逃す、を経て見出し限定＋最大ギャップに到達。<br>**bit図の縦分割ビット名の結合は断念**（ユーザー「USART1RSTが3行に分割」）: X035RM p18で`USART1RST`が狭いセルに入りきらず`USAR`(行1)/`T1`(行2)/`RST`(行4)と**3つの別セル**（find_tablesが行ごとに分割・回転文字ではない横書き）。同列の縦連続セルを連結する汎用ロジックを試作したが、**全コーパス6009件中ほぼ半分が壊れた**（FV2x/H417の複雑なbit図で列境界の丸め・複数ビット混在により`RAMLRAVM L`・`PLL3POLNL3`と文字が交互になる）。X035の単純ケースは直るが他を壊すので撤回。**PDF自体も同じ狭いセルで縦3行に表示**しているので差ゼロの観点では現状が忠実——まさに「register系はつらい」領域。<br>**残タスクの総ざらい**（2026-09-02、ユーザー「できることは全部やって」）: (1) **回転ラベルの本文漏れは実は0**——1.3.1後に「asset外かつ表外の回転ラベル行」を精査すると**真の漏れ0**。以前の「76行」は計測が表内の行（`<td rowspan="3">H416RDU6</td>`等の縦書き型番ヘッダ・表セルとして正しく描画）を漏れと数えた偽陽性だった。回転文字は行・表セルの両方で組み直され、asset化か表セル描画のどちらかに収まり、本文への裸漏れはゼロ。(2) **最後のPDF直読み`extract_images`も入口ゲート経由に**——`pipeline/extract/images/run_extract_images.py`が`pdfplumber.open`だけを原本hashゲートに差し替える（pixelのcropは原本PDFが要りpdfcompatでは差し替え不可なので、openでhash照合だけ挟む。render_assetsと同じ考え）。欠落・hash不一致で停止するのをnegative test（manifest一時改変→復元）で確認。これで**PDFを直接読む全工程が「原本とbundleのずれを検出できる」実行経路の要件を満たす**。(3) cross_engineのregenerate統合は見送り——pypdfium2依存を本体（uv.lock）に持ち込まない方が良く、scan_errataと同じ手動検査のまま。<br>**取り込み正しさの独立検証（cross_engine）**（2026-09-02、ユーザー「取り込みが正しいのかを検証したい」への答え）: bundleの文字取り込みを**別実装のPDFエンジンpypdfium2**と突き合わせる`pipeline/checks/cross_engine.py`。converter(pdfplumber=pdfminer)とpypdfium2は独立実装なので、両者が取る文字マルチセットが一致すれば「片方のエンジンの癖で化けた・落ちた」が排除できる。読み順・header/footer分離は両エンジンで違うので**順序でなく文字集合**を比較。pypdfium2の**ハイフン誤読**（`-`をU+0002で読む・全コーパスで実測）は正規化。**全67版で新種取りこぼし0**——bundleは独立エンジンが取る文字を一文字残らず取り、546文字はむしろbundleが多く取る（回転ラベル等でbundleが完全）。唯一の差14文字（H417RM.zh 11・V103DS0.en 3）は**数式・単位記号のToUnicode化け**（`fxxx freq(max) !`の`!`、`RAIN R !" < Ts f #$ %`の`#$%`——元フォントが壊れ両エンジンとも読めない。lost_subscriptsと同類）で、`KNOWN_MISSED`に名前と数で固定（増えたら落ちる。KNOWNを減らすとNEWが出て赤になるのをnegative testで確認）。手動運用（mirror PDFとpypdfium2が要る・CIには入れない）。<br>**回転文字は表セルの中にも居た（converter 1.3.1）**（2026-09-02、「あとできるものある？」の棚卸しで着手）: 1.3.0が直したのは**行**だけで、表セルの文字（`table.extract()`由来）は鏡順のまま——**322表／43文書**、実例は引脚定义表の縦書き型番ヘッダ`6UEW714H`＝H417WEU6。セルにも同じ組み直しを適用（`cells[].text`と`extracted_rows`の両方。回転文字2個以上のセルだけ再構成）。**正本CSVは旧toolも同じ鏡順を読んで正規化していたため無事**だったが、人向け出力の表には裸で出ていた。検証は再変換後に`--full`のbyte比較で（旧toolが読む入力が変わるため、差分が出れば改善として個別裁定）。<br>**L2の初回review実施——対応付け残差とconflictの裁定**（2026-09-02、**ユーザー委任**「精査して判定できそうなのはそのまま承認でいい」）: (1) **対応付け残差83番号→0**。全残差を両版のcaption原文（ADC2は表の中身のR32_ADC2_*）で照合し、**151 decisionsを30 sidecarへ記録**（対45組・単独24件。canonicalは章内で自己整合な側の番号、食い違いはnoteに英語で）。過程で**「番号一致＝自動対応」が偽対を作る章**を発見——H417RM en版のch31は番号が系統的にずれ（zh 31-7=帧格式 vs en 31-7=MACFFR。multisetでは数が釣り合い残差に出ない）、ch22は番号系列が二重（en独自のCCC群7表が22-2..22-8を使い、後半のFIFO/エラー/寄存器群が再び22-2..22-6）、EthernetのTDes表3枚は**27-xと章違いの誤植**。表の形（列数差≥2）の検査で炙り出し、テキストで全対を裁定した。他にもen版の番号重複・±1ずれ・章digit誤り（V205 DS「4-2」、V205 RM「22-2」×2、X035 RM「14-4」×2、V103 DS「2-2」×2、V007 DS「3-9-2」×2、L103 RM 4件、M030 zh「7-17」、H417 zh「10-35/36」「38-1」等）と、**片版にしか無い表**（en欠落: FV2xの主机接收缓冲区・模式D FSMC_BCR1（V205 RMも）・M030のDMA映射表・M103G8R6専有引脚等。zh欠落: X315 RM 12-18）を全て記録。`propose_pairs.py`はsidecarのdecisionを尊重して残差から外すようにした（**現在の残差0**）。converterの「参照文をcaption誤認」（`注：表21-4的…`等6件）はnoteで無害化し、修正は次のconverter版へ持ち越し。<br>**conflictの裁定（第三の証拠があるものだけ）**: option系14件のうち**10件をconfirmedへ**——M030のOB base 6行（zh＋EVTヘッダの2根拠一致）、X315の`USBHSDLEN`（EVT `ch32x3x5_flash.h`）、FV2xの`RAM_CODE_MOD`×2（OBR読み出し側）、X035の`xxxb`（`rule:bit-width`＝[7:5]は3bit）。いずれも異議をbasisの`!`に保持（`adjudicate`callbackと`FIELD_VERDICTS`表として実装＝根拠がコードに残る）。**残る4件は証拠が無く裁定不能のままconflict**（IWDG_SW/IWDGSWの綴り——OBR読み出し側は第三の綴り`WDG_SW`で決め手にならない、M030のRST_MODE表記、X315のWRPR粒度——EVTにDBMODEの痕跡なし）。**operating_conditionsの40件も再精査したが不変**——8件は綴りの差（記録済み）、残りは値そのものの食い違い（H417のstop電流2.4vs4.4mA等）で**実測かWCHの確認でしか決められない**。conflicts索引は214→204行。<br>**zh/en対応付けreviewの工程を確定**（2026-09-02）: 全32文書ペアで表caption番号の対称性を実測——**16ペアは完全一致（自動対応）、非対称の残差は全コーパスで83番号**（大半は±1ずれ: L103 DS 2-2/2-3、X315 RM 23-4/23-5等。最大はH417 RMのzh 11/en 16番号）。工程は「**番号一致は自動、残差だけ人がreview**」で閉じる——[`propose_pairs.py`](../pipeline/review/propose_pairs.py)が残差を両版のcaption原文・同章のen候補つきで並べ（X315の3対は一目で決まる。en単独表=zhに無い表も可視化——X315 RM enの12-18等）、人が決めたら`record_decision.py --canonical`で両blockへ同じcanonical番号を記録する（reviewスキーマの`canonical_table_number`が最初から持っていた欄）。<br>**L2 sidecarの実行部を実装**（2026-09-02——D16完了条件(3)「未承認blockを正本生成に使わない」・(5)「原本更新時に古いreviewを自動流用しない」の機械化）: 器は最初からあった（schema `structured-document-review.schema.json`・converterの「原本が変われば再変換を止める」ゲート）が、**読む側が無かった**。`pipeline/common/review_sidecar.py`（rejectedのblock集合を返す。sidecarの`source_sha256`がmanifestと違えば読む側でも停止）を新経路の抽出器3本（extract_low_power・extract_option_bytes・extract_debug_wiring）に配線——**rejectedの表は正本生成から外れ、必須の表が拒否されたら黙って劣化せず停止する**（X035RM.zhの構造表をrejectして生成が止まることをnegative testで確認・試験後sidecarは削除）。判断の記録は`pipeline/review/record_decision.py`（実在しないblock IDを拒否・schema検証・文書statusの遷移）。classifier群のdoctest（figure_captions・lost_subscripts・review_sidecar）を`check.yml`に追加。<br>**追加toolトリガーの初発火——添字が`*`に化けるglyph**（2026-09-02）: operating_conditionsの既知の穴(1)「`0.45*V+*0.41`」の正体を特定——**PDFのToUnicodeが添字glyph（V_DDのDD等）を`*`に写している**（本文10.6ptに対し7pt、`0.45*V*+0.41`の2つ目の`*`が添字）。調査報告が明文化した「欠落→追加tool」トリガーの初の実例だが、**控えのpypdfium2でも出力が同一**＝文字層のengine追加では解決しない（候補は描画+OCRかfont形状解析——保留）。判定規則「直前の実文字よりサイズ≤0.85の`*`」を`pipeline/common/lost_subscripts.py`に一本化（脚注の`*`や図中ラベルの乗算記号`USART*8`は同サイズなので除外——H417 RMで確認）。**806 glyph／14文書を実測**（H417 DS 462・V205 DS 136…。zh/enで非対称の文書もある——FV2x RMはzhだけ破損）。**人向け出力の該当ページ冒頭に警告を出し、parity検査で印を必須化**（negative test済み・67文書全緑）。<br>**R-30: option bytesの2表を新設**（2026-09-02）: `index/option_bytes.csv`（98行）＋`index/option_byte_fields.csv`（106行）——詳細はR-30の項と[信頼度表](table-reliability.ja.md)。抽出中に**M030のOB base番地がzh/enで食い違う**のを発見（en 0x1FFFF800はコピペ疑い・EVTヘッダはzhの0x1FFFF300を支持）——**第三の証拠による裁定**を`prefer`として実装（debug_interfacesのV002/V004と同じ型。zh/en照合のキーは番地でなく**表内の相対offset**）。`build_conflicts`のSTATEDを`(列名=値)`形へ拡張（alternativeに写る行 125→138）。<br>**previewリポジトリ**（2026-09-01、ユーザー発案）: `structured-markdown`（11kファイル・95MB）の確認用に、**使い捨てのpreviewリポジトリ**（推奨名 `ch32-device-data-preview`）へ1コミット公開してGitHub Pagesで見る。`export_markdown.py --all`がトップindexを生成し、[`publish_preview.sh`](../pipeline/review/publish_preview.sh)が**毎回orphan branchを作り直してforce push**（履歴は常に1コミット・repoが育たない）。PagesのJekyll既定（相対.mdリンク変換・README index化）で成立、Liquid危険文字ゼロを確認済み。ビルド時間切れ時はgithub.comのファイルビューが代替。**左右同期ビュアー**（2026-09-02、ユーザー要望「PDFとhtmlを左右に同じページで開いて同時にページ移動」）: `export_markdown.py --all`がpreviewのトップに`viewer.html`を生成——左に原本PDF（ブラウザ内蔵viewer・`#page=N`頭出し）、右にJekyllが描画した同ページ。文書選択・ページ入力・←→キーで両側が同時に動き、状態はURL hashに残る（ページをそのまま共有できる）。PDFとpreviewが同一origin（ch32-riscv-ug.github.io）なのでiframeで成立。素のHTML（front matter無し）なのでLiquidは素通し。<br>**preview初公開のフィードバック反映**（2026-09-01）: (1) **図中のパース文字が図の下に重複表示**されていた→消さずに（検索・コピーに有用——ユーザー）`<details><summary>🖼 Text parsed from the figure above</summary>`の折りたたみに**全体をくくって**出す。図領域がページ下端に届くとfooterコメントが順序を追い越すregressionをparity検査が捕捉→同修正（67文書全合格に復帰）。(2) Pagesにはファイル一覧が無くページ移動できない→**各ページ冒頭に`← p.N / index / PDF p.N / p.N+1 →`のナビ**を追加<br>**最終ゴールの確定と人向けMarkdownの実装**（2026-09-01、ユーザー）: このpipelineの最終ゴールは**「PDFと、人が読むMarkdownの差がなくなること」**で、CSV抽出はその上の消費者。あわせて**「既知の取りこぼしは、人向け出力の中で取りこぼしていると見えるようにする」**を要件化。`pipeline/review/export_markdown.py`が全67文書を書き出し（15秒・非コミットの`.cache/structured-markdown/`）、`pipeline/checks/check_markdown_parity.py`が**差ゼロを機械検査して67文書全合格**——本文行と表の全セルが読み順どおりに現れ、header/footerはコメントで監査に残り、**図caption 2,943箇所すべての直後に「図は再現していない」の警告＋原本PDFページへのリンク**、大きい画像（封装図等）は個別の占位、表のissuesは表の直前に警告、`(cid:N)`化けの警告も装備（現状の発火は0——全67文書でglyph復号漏れなしを確認）。zh/enの正否は自動判定しない（**zh版の方が正しいことが多いがデータだけでは判断できない**——ユーザー。conflictは従来どおり両論で、reviewの事前確率としてのみ使う）。<br>**人向け出力のマージ層（L1）を実装**（2026-09-01、ユーザー要望「ページ単位だと表が分割される。もう一段マージした中間層から出力を」）: `pipeline/common/logical_tables.py`が断片の連鎖を**構造で判定**（変換器の継続flagに依存しない——無caption・ページ先頭・前ページ末尾が表・**縦位置の連続**・列構造互換。縦位置条件が無いとRMの背中合わせの同型無caption表を誤結合する）し、rowspan/colspan込みで結合。exporterは**開始ページに表全体を描き、続きページには可視ポインタ**（ファイルの分割単位はページのまま＝分割仕様は据え置き）。**67文書で跨ぎ表3,759個を結合**——D17で「継続推定が結ばない」と実証したH417 DS比較表（p3+p4）も結合された。parity検査も同じL1層で**67文書全合格**。抽出器の結合部品も共通化（A11のcandidate出力はbyte一致の回帰を確認）。<br>**図のasset renderer実装**（2026-09-01・D16が分離を予告した工程）: `pipeline/review/render_assets.py`——原本hash照合後、図領域を150dpi PNGに描き`assets.json`（bbox・PNG SHA-256）へ記録。**図領域は文字ではなくgraphicsの縦クラスタで決める**（図中ラベルがparagraph行として写るため。V003系統図で実測して方式決定）。**67文書3,307 asset（95MB・非コミット）を約3分で描画、図caption 2,884のうち2,837へ実画像を埋め込み（98.4%）**、残り47は可視の警告のまま（極小領域でskipされたもの。取りこぼしを隠さない）。独立raster画像470も埋め込み、二重警告は0。**未描画218件の分析から3つの修正**（2026-09-01）: (1) 「图19-2是…」「Figure 22-17 illustrates…」のような**本文の参照文をcaptionから除外**（判定は`pipeline/common/figure_captions.py`に一本化——句点を含む行・参照言い回しの後続。renderer/exporter/parityが共有）、(2) **波形図の箱がmicro-table誤認**（2×2・24×23pt等）でgraphicsから除外されていた——無caption・面積15,000pt²未満の「表」は図の部品としてクラスタへ算入、(3) ページ末尾のcaptionは**次ページ先頭のクラスタへfallback**。exporterとparity検査（caption直後は実画像＋実ファイル存在か警告のどちらか必須）は**67文書全合格**を維持。<br>**図カバレッジ100%到達**（2026-09-01）: 残り47件を分析、原因は3つ——(a) **図全体が1つの無caption表として誤検出**され「実表」扱いでgraphicsから除外（过滤器编号の示例は2セルで97,759pt²、DMA示意図は2セルで166,621pt²、Sinc3応答グラフは35セル）→**caption直下（NEAR以内）の無caption表は面積によらず図の部品**にする（本物の継続断片はページ先頭が定位置なのでcaptionの下には来ない）、(b) **折り返しで行頭に残った参照の尻尾**（「figure 21-1.」「Figure 6-1, the block diagram … watchdog.」「Figure 38-2: SWP Bus States.」）が偽captionになり本物のcaptionからクラスタを横取り→**半角ピリオドで終わる行は文章**（67版の全行で実測——該当13行は全部が参照文、ピリオドで終わる本物のcaptionは0）、(c) 「图40-15**和**图40-16显示了…」「Figure 40-3 **~** Figure 40-15)」の範囲・列挙参照→尻尾が`和`／`~`で始まる行も文章。結果: **図caption 2,871（参照文17行を除外後）の全部に実画像・「図は再現していない」警告0・asset 3,337**、67文書parity全合格を維持。新規領域はPNG目視でも確認（CAN过滤器編号・master/slave timer・PCM波形——いずれも完全な図）。<br>**CIが環境差を初検出→修正**（2026-09-01）: push後の`structured-repro.yml`が全ページの`geometry_sha256`不一致で赤——**gzipの圧縮バイト列はzlibの版で変わる**のに圧縮後をhashしていた設計ミス。converter 1.1.0で**非圧縮のgeometry JSONをhashする仕様に変更**（圧縮は保存の都合であって内容ではない）、独立ゲートは凍結尊重で`pipeline/checks/check_bundle.py`にfork、67版を再変換して全ゲート合格。**workflowは設計どおりの仕事をした**（原本変更とtool版違いは別の出口で報告することも実地で確認——mirror自動更新でX315/V407のzh版PDFが途中で新しくなったのも吸収）<br>[D16の最終報告](structured-document-workflow.ja.md)を出発点に、本番実装の前提を再調査してarchitecture decisionと本番schema案を決める。**converter・`pipeline/`の実装はこの項目に含めない**（報告の「PoCで選んだ方式を前提に実装を開始しない」に従う）。調査項目は報告の8項目——文書inventory再棚卸し、凍結baselineのcommit・CSV hash確定、難易度別fixture選定、変換engine比較、難所の標本監査、L0/L1/L2と無効化規則の設計、受入条件・移行単位の合意、人間向け表示の用途確認。<br>**方針として決めたこと（2026-09-01の検討）**:<br>・**最初の移行CSVは`operating_conditions.csv`**。既存1,588行を新経路で再現一致させてからA11の行を追加する。A11の「既存行を不変に保ったまま追加」は、報告の「1つのCSVで旧直読みと中間形式を混在させない」ルールとこの順で両立する。回帰標本は[先行PoC](structured-extraction-poc.ja.md)の4文書全件一致<br>・**bundleの保存方針は未決のまま、成立条件を調査項目にする**。方向は「再生成できる中間物は保存しない」。成立条件は (a) **再現性**——同一原本＋同一変換器＋固定した依存で同一出力になるか（byte一致が無理なら正規化一致で足りるか）、(b) **ズレ検出**——`manifest.json`（原本hash・全page hash・変換器版）**だけ**をコミットし、再生成bundleと突き合わせて「どのpageがいつからズレたか」を言えるか。この2つを実測してから保存の要否を決める。**review sidecar（人の判断）は再生成不能なので、原本SHA-256＋block IDをkeyに正本としてコミットする前提**<br>・**engine選定は決着**（2026-09-01。「監査用に縮小」→「白紙から全面比較」→「現行を本線に、限界が出たらtoolを追加」の順に同日で確定。いずれもユーザー判断）。ゼロベースの候補一次調査と予備実測を行った上で、**L0は現行pdfplumberを本線**とし、追加のトリガー（欠落・速度・表構造の3種）と追加候補を調査報告に明文化した。追加toolは監査・候補生成の補助に限り、L0の正本は差し替えない<br>・**zh/en対応付けを独立の調査項目に格上げ**。A11の18件偽conflictの根因であり、「canonical IDをsidecarに持つ」だけでは55版分の人手工数が見積れない。対応付け候補の自動生成→review承認の工程を設計し、標本で自動候補の的中率を実測する<br>**成果物**: 調査報告、代表fixtureと期待値、architecture decision、本番schema案、性能・容量見積り、移行計画。これらのreview後にbaselineを凍結し、実装（`pipeline/`）に入る<br><br>**✅ 完了（2026-09-10）**——工程(0)〜(5)が揃い、**PDFを直接読む生成器が実行経路から居なくなった**。凍結した直読み19本の内訳: **17本が新経路へ退役**（第1〜13号。`build_dma_requests`・`build_features`・`build_timers`・`build_debug_data`・`build_adc_internal`・`build_memory`・`build_flash_geometry`・`build_operating`・`extract_registers`＋`build_registers`・`extract_pins`＋`build_pins`・`extract_package_dims`・`scan_errata`・`extract_remap`・`extract_products`・`extract_ordering`）、**`build_all` は残るが原本を読まなくなった**（第13号。候補の組み立てだけ）、**`extract_images` は設計上の対象外**（pixel crop は意味データではないので原本hashを確認するasset renderer に残す＝D16の明文）。互換層（`pdfcompat`）と runner（`run_patched`・`run_frozen`）も役目を終えて削除した。<br>**完了条件（D16の5点）の充足**: schema互換＝`check_tables.column_drift`（生成器の`*COLUMNS`定数とヘッダを毎回照合）／説明できない欠落0＝**移すたびに byte 一致を実測**して[markdown-qa-log](markdown-qa-log.ja.md)に残した（`register_fields` 33,365行・`pin_functions` 28,483行を含む）／追加変更行の原文リンク＝`basis`列（版とページ）／consumer検査＝`check_tables`・`check_counts`・`check_docs`・`check_baseline`・`check_sources`・`check_viewer` の6本／再実行同一＝`--full --verify --human` の全段成功後に正本CSVの差分0。<br>**工程(2)(3)の実装状況**: L1結合（列構造一致で断片を繋ぐ）は**共通層ではなく必要な抽出器の中**にある（`operating_rows`・`extract_low_power`・`extract_pins`・`extract_adc_internal` ほか）——表ごとに「何をもって続きとみなすか」が違うので、1つに畳むと条件が緩みすぎる。L2 sidecar は`structured/<文書>/review.json`（**30文書に実体**）で、`extract_low_power`・`extract_debug_wiring`・`extract_option_bytes`・`propose_pairs` が読む。<br>**副産物**: 全再生成が **1時間強 → 約12分**（原本の解析が変換時に1回で済むため。`build_all` 単体は35分 → 6.7秒）。<br>**残りは別項へ**: 添字復元の取り残し（約240セル）・表を跨ぐzh/en照合（`CH32V203` の `g_m`）・`V_B` の添字が版で違う結果になる件は、D18ではなく抽出の品質課題として続ける。
- [x] ✅ **D19 表の登録儀式の機械化** — 表を足すときの儀式のうち`build_conflicts`のKEYSと信頼度表の行は、**忘れても足した当日のローカル検査が通ってしまう**（KEYSはbuild_conflictsを回したときにしか落ちない）——R-29の新表でKEYS漏れが翌日のupdate.yml（CI）まで気づかれなかった実例。`check_tables.conflict_keys`（正本の全表⊆KEYS・KEYS⊆正本の両向き）と、`check_docs`のROW_COUNTS被覆検査（catalog＋evidenceの全表がtable-reliabilityのどれかの行に覆われている）を追加（2026-09-02）。**入れる前に外して落ちることを確認**（KEYSから`device_id_addresses`を消す／ROW_COUNTSから`device_ids`を消す——どちらも名指しで落ちた）。<br>**2026-09-10、confidence の内訳も載せた**（`check_confidence`）。行数は `ROW_COUNTS` が見ていたが、**表ごとの confidence の内訳は `product_attributes` の3行しか見ていなかった**——信頼度表の28行のうち**5行がずれていて**、`pin_functions` は conflict 12 と書いたまま実際は 18（F-60 の6行）だった。総数（worklist の「証拠の表の conflict は N 行」）は見ているので**新しい conflict が気づかれずに入ることは無い**が、それを説明している行のほうが腐る。左端の綴りから表を引けない行は `CONFIDENCE_NAMES` に対応を書く決まりで、書き忘れも落ちる
- [x] ✅ **D8 上流ツールの版の定期取得** — `catalog/toolchains.csv`新設（2026-08-27）。MounRiverのIDE・`MRS_Toolchain_*`・ベンダのチップ対応パックの**最新版15件**を、ダウンロードページの裏にある公開JSON APIから取る（`pipeline/build/build_toolchains.py`）。`.github/workflows/toolchains.yml`が毎週月曜13:20 UTCに取り直してcommit（update.ymlと同じconcurrency群なのでpushがぶつからない）。行ごとに**配信側をHEADして掲載と突き合わせ**（サイズ一致でconfirmed）。ダウンロードURLは署名つきで要求元IPに紐付くため表には入れず、URLを返すAPIを`download_api`に持つ
- [x] ✅ **D10 カタログの写しを担当ぶんだけにする** — 各 mirror が `documents.json` に**全76文書を丸ごと**持っていた（13 mirror すべて md5 一致。担当は3〜7件）。無関係な文書の download id が1つ変わっただけで13 mirror 全部に `update (automated)` の空身のコミットが立ち（実例: `CH32V003` の `28d2fc8` は `documents.json` だけの変更）、`catalog/sources.csv` が持つ mirror の HEAD が動くので**「入力が動いた」と「再生成を忘れた」の切り分け（D6 の目的）が効かなくなっていた**。`templates/update.sh` が担当ぶんだけ書くようにした（40,862 → 2.2〜4.9 KB）。取得失敗時の写しとしての役目は変わらず（`plan()` はこの行だけを読む）、**空スライスは既存の写しを上書きしない**という歯止めも追加。全13 mirror でオフライン検証済み。⚠ **13の mirror repository への反映は別作業**（このrepoはテンプレだけ持つ）
- [x] ✅ **D12 表のヘッダと生成器の列定義を突き合わせる** — 「ツールを書き換えたのに表を作り直していない」を機械で見つける（`check_tables.column_drift`）。D10 の鮮度検査は **PDF 不要な導出物しか見られない**ので、`evidence/` のずれは射程外だった。**中身の鮮度は無理でも、列の食い違いなら CSV の1行目とソースの定数を読むだけで分かる**。`tools/build_*.py` の `*COLUMNS` を **`ast` で読む**ので、pdfplumber を要する生成器も import せずに対象にできる。50表すべてに「どの生成器のどの定数か」の対応を持ち（`COLUMN_SOURCES`。`paths.py` が場所を1箇所で決めているのと対）、対応の無い表があれば落ちる。`build_tables.py` の6表は**データ列だけを定数に持ち出所列は書き出し時に足す**設計なので、「定数がヘッダの接頭辞で余りが出所列」なら通す。**書く前の測定段階で F-54 の2件目（`timers`）を見つけた**
- [x] ✅ **D11 カタログ更新が導出物を置き去りにしないようにする** — `update.yml` は `documents.csv` だけ再生成して commit していたが、**生成READMEは各文書の版番号を引用している**ので置き去りになっていた（実例: `88f7a7a update catalogue (automated)` の直後、README は EVT v1.4 のまま documents.csv は v1.5）。D10 で入れた鮮度検査があると**日次 job が自分の変更で翌 run を赤くする**ので、同じコミットで4本回すようにした（stdlib のみ・数秒。順は依存順）。実測で緑を確認
- [x] ✅ **D9 語彙のdoctestをCIで回す** — `pipeline/common/signal_vocabulary.py` の doctest は**規則そのものの説明**だが、`__main__` でしか走らないので誰も回しておらず、F-8 で `AETR2` を語彙へ入れたあとも「未解決のはず」と主張し続けていた（2026-08-28 の監査が手で回して発見）。`check.yml` に1行足した。他の tools に doctest は無い（実測）
- [x] ✅ **D15 生成器が安全に試せること** — `check_tables.out_option`（2026-08-29）。`evidence/README` は「出力先は各ツールが `pipeline/common/paths.py` で決めます（`--out <dir>` は試験用の上書き）」と**全 tool について**書いていたが、`build_operating.py` と `build_evt_examples.py` は **argparse 自体を持たず**、`--out` を渡しても黙って無視して `evidence/` に書いていた。**文書のほうが正しく、tool が追いついていなかった**——そして「安全に試す方法が無い」ことに気付かないまま長時間の実験を回して、`index/operating_conditions.csv` を1度潰した（コミット済みの中身から復元・byte 一致を確認）。両方に `--out` を足し、**どちらもフル実行してコミット済みと byte 一致する**ことを確かめたうえで、`paths.write`／`paths.table`・`paths.index` の戻りを書き出し先として持つ生成器に `--out` があることを `ast` で毎回見るようにした（読むだけの `build_system_figures` は対象外）。**入れる前に、外して落ちることを確認**
- [x] ✅ **D14 viewer の検査** — `tools/check_viewer.js`新設（2026-08-29）。**表には `check_tables`、文書には `check_docs` があるのに、表示だけが検査の外だった。** その結果 G1（series view の Defaults が先頭型番だけを見る）は、CH32V006 の series view で SWCLK と UART が全部 `-` になるという目に見える誤りのまま残っていた。`pins.html` の `<script>` を **DOM 無しで評価して関数を取り出し**、正本の CSV を食わせて出力を見る（ブラウザも DOM 実装も要らず、CI の node で動く）。固定するのは**壊れたら分かる少数の事実**で見た目ではない——(1) Defaults が series の全型番の和になっていること、(2) 列順が `COLUMN_ORDER` どおりで TIM が既定1列、(3) 正規化名（`SWDIO`）での検索が資料の綴り（`SWIO`）に当たること、(4) 型番に無い instance が薄表示され**持っている instance は薄くならない**こと、(5) `?chip=` 未指定で選択画面になること、(6) 比較表の見出しから資料の崩れが消えていること。**入れる前に、壊して落ちることを確認**（G1 を戻すと3件落ちる）
- [x] ✅ **D13 文書の主張の検査** — `tools/check_docs.py`新設（2026-08-29）。**データが正しくても説明が古ければ、利用者が読むのは古いほう。** 監査が実例を3件挙げた——F-11 が解決して CSV も直っているのに**7つの文書と `build_link_firmware.py` の説明**がまだ古い状態を説明していて（`README.ja.md`・`evidence/README` 両言語・`docs/README.ja.md`・`table-reliability`・`worklist-archive`・`link-firmware-survey`）、`table-reliability` の pinout 行数は5行、clock 5表の合計は1行ずれていた。見るのは3つ: (1) `table-reliability` の「行数」列を表から数え直す、(2) README 両言語の family・series・型番・表の数、(3) **worklist の F 台帳で ✅ の穴を、別の文書が「未解決」と書いていないか**（節単位で見る。1行に複数の穴が並ぶので行全体を窓にすると隣の状態を拾う）。**文書側に印は足さない**——印は書き忘れるので検査にならない。どの綴りがどの数かは tool が持ち、**綴りが変わって当たらなくなったこと自体を失敗**として言う。CI に入れ、`docs/**` と `README*.md` の変更でも走るようにした
- [x] ✅ **D4 同期日時の表示** — **2026-09-06に撤去**（ユーザー指摘）。各READMEの冒頭に
  `sources.csv`のmirror commit（リンク）と日付を出していた（`synced_line`。2026-08-26導入）が、
  **生成物が変わらないのにこの行だけ更新され、差分がそれだけのcommitが増えていた**。mirrorは
  翌日には最新に揃っており、いつの原典から作ったかはgitの履歴と`catalog/sources.csv`で辿れる
  ので、行自体を無くした（12 READMEから2行ずつ削除。他の内容に差分なし）


### D7 生成のGitHub Actions化（計画のみ・2026-08-23／**2026-09-16 に方針を決めた**）

**結論: 再生成のCI化は見送る。検査のCI化だけ続ける。** 2026-09-16 に実測して決めた
（ユーザーの指摘が起点）。

| | 実測 |
|---|---|
| `.cache/structured-bundles` | **1.3 GB**・68 bundle。commit していない |
| mirror（原本PDF） | **1.9 GB**・別orgの12 repo。この repo に無い |
| `--full --verify --human`（bundle が温かい） | **約12分**（うち `human` が 650秒） |
| 冷たい `convert_all` | RM 1本600ページで約4分 × 22 bundle ＋ datasheet 46 bundle → **1時間超** |

しかも `render_assets` は `pdfplumber.open(pdf_path)` で**原本を開く**ので、bundle が
あっても mirror のクローンが要る（`check_sources` も原本のSHAを見る）。そして CI が
「差分あり」で赤くなっても**直す作業はローカル**（コードを直して再生成して commit）
——CI は信号を出すだけで何も肩代わりしない。

**取りこぼす値打ちは1つだけある**: 「commit されている正本を、いまのコードが本当に
再現するか」。`check_baseline` は正本と台帳の**自己整合**しか見ないので、コードだけが
変わって正本が古いまま、は素通りする。それを安く取るなら**毎回の再生成ではなく**、
bundle を Actions cache に置き（キーは `structured/*/manifest.json` の SHA）、
`pipeline/` か `tools/` が変わった PR でだけ `--full --verify`（`--human` 抜き）を
回す形になる。`check_sources` のために mirror を要らなくする入口が別に要る。
**優先度は低い**——得られるのは信号だけなので。

**いまは手動のみ。** 抽出の作り込みが続いている間は、生成の主導権を手元に置く。
`candidates/`は**未reviewの機械出力**という位置づけなので、CIが書き戻す形にすると
レビュー前のものが正になってしまう。**落ち着いてから**下記に移す。

#### 前提として済んでいること

| | |
|---|---|
| mirror の更新 | **すでにActions**（各mirrorの`update.yml`が毎日15:07 UTC、WCHから取り直してcommit/push） |
| 目録の更新 | **すでにActions**（`ch32-device-data/update.yml`が毎日13:07 UTC。mirrorより2時間早く回して同じ日の目録を使わせる） |
| `build_all`の冪等性 | **実測済み**。入力とコードが同じなら何度回しても差分ゼロ |
| 読んだ版の記録 | **`catalog/sources.csv`**（2026-08-23）。mirror 12本のcommitとその日付 |

手作業として残るのは**ローカルcloneの`git pull`**と**重い抽出**の2つだけ。

#### やること

**日次で起動し、datasheetかEVTが変わっていたら全生成する。**

```
1. mirror 12本を clone/pull（shallow で可。EVTとdatasheetだけあればよい）
2. catalog/sources.csv が記録する commit と、いまの mirror の HEAD を比べる
3. どれも同じなら **何もせず終わる**（生成物は最新のはず）
4. 変わっていたら全生成 → 検査 → 差分を報告
```

3が要点で、**入力が動いていないのに差分が出たら「再生成モレ」**、動いていれば
「入力が変わった」。`sources.csv`を入れたのはこの切り分けのため。

#### 全生成の中身と時間

~~実測で`build_all`が2並列16.6分~~ → **D18でPDF直読みの生成器が居なくなり、この見積りは
古い**（`build_all`は6.7秒。PDFはbundleへの変換のときだけ開く）。**2026-09-10の実測**:
`regenerate.py --full --verify --human` は**49段・35.2分**で、その内訳は
図の描画 310秒・Markdown書き出し 398秒・parity検査 435秒＝**人向けの3段で19分**、
残る46段が合計16分（`build_all` 6.7秒・`check_*` 各数秒）。**bundleは増分**なので、
この35分は「原本が動いていない」ときの数。原本が動いた文書は`convert_all`の再変換が
要る（1文書あたりの実測はまだ取っていない）。GitHub Actionsの標準runnerで収まる。

#### 決めていない点（着手時に決める）

- **成果物をどう扱うか。** 案は3つ。**2026-09-10の作業で(a)の根拠が一段強くなった**——
  資料が動いて再生成すると `conflict` が増えることがあり、**その1件が本物の版間齟齬なのか
  こちらの対応付けの失敗なのかは、データの形では区別が付かない**（今日の実例: `T_J` の
  en 105℃/zh 115℃ は原本を描画して本物と確認、一方 X035 の `V_DD 2.5V` は到達の失敗だった）。
  検査は「conflict が増えた」ことは必ず名指す（総数を `check_docs` が数え直す）が、
  **裁定はできない**ので、CIが取り込みまで進む形にはしない。
  - (a) **差分を報告して落とすだけ**（書き戻さない）。いちばん安全で、
    「再生成モレ」と「入力が変わった」の検出はこれで足りる。**推奨**
  - (b) PRを立てる。人がレビューしてmerge。(a)の次にやるならこれ
  - (c) mainに直接commit。`candidates/`が未reviewである以上、いまは採らない
- **cloneの量。** mirror 12本で**1.8GB**（うち`.git`が約半分。CH32V307単体で
  `.git` 153MB・EVT 103MB）。`--depth 1`かつ`--filter=blob:none`で削れるが、
  PDFとEVTは実体が要るので**1GB弱は落ちる**。runnerのディスクには収まるが、
  毎日1GBを落とす価値があるかは 2 の比較で早期に打ち切れるかによる。
  **比較だけなら`git ls-remote`でHEADが取れるので、変化が無い日はcloneしない**
- **起動時刻。** mirrorの更新が15:07 UTCなので、**16:00 UTC以降**。
  GitHub側の遅延が数時間出ることがあるので、前日ぶんを拾う前提にする
- **手動起動を残すか。** `workflow_dispatch`は残す（変化が無くても回したいときがある）

#### やらないこと

- **`build_all`に自動pullを入れない。** 作業中に入力が変わるのは危険で、
  「いま何を読んでいるか」が分からなくなる。同期は明示的な操作として分ける
- **CIを生成の主導権にしない。** 上記(c)を採らない理由と同じ

### D19 抽出の品質課題（D18から切り出し・2026-09-10）

D18（PDF構造化）は完了したが、**bundle を正しく読めているのに正本が惜しい**箇所が残る。
どれも「原本の読み取り」ではなく「読んだものの解釈」の問題で、D18の完了条件とは別軸。

- [x] ✅ **添字の復元が版で違う結果になる** — `CH32V007DS0` の `V_B`。**2026-09-10に直した**。
  zh のセルは2行組み（1行目に基底2つ `V +V`、2行目にその添字2つ `CC12V S`）で、
  `attach_value_subscript` が**平坦化してから**戻すために `CC12V` の宛先を決められなかった。
  行の構造が残っているうちに対応させる `pair_line_subscripts` を足した。値の欄でこの形は
  全corpusでこの1セルだけ。行数不変で `V_B` が conflict → confirmed（conflicts 192 → 191）。
- [x] ✅ **絶対最大定格表を読む** — 2026-09-10に測ったら**19行ではなかった**。
  原因も「記号が読めない」ではなく**3段階**: (1) 記号は `pair_line_subscripts(sep="_")` で
  `V_DD-V_SS` と読める（2記号を畳んだ `f_SCK/t_SCK` は `/` を含む結果を採らないことで従来どおり落ちる）、
  (2) そもそも**そのページが読まれていない**（`CH32V003DS0.zh` の `表3-1` は p14、読んだページは
  15・16・18〜20・25〜27）、(3) 決め手は**ヘッダ規則が意図的に除外している**こと——絶対最大定格表は
  `符号｜描述｜最小值｜最大值｜单位` で **`条件` 列を持たない**のに、読む条件が
  `{symbol, min, condition} ⊆ 列` になっている（コメントにも明記。**バグではなく設計判断**）。<br>
  入れるなら (a) `描述`/`Description` を `parameter` として受ける・(b) 条件列の無い**新しい表の形**を
  受ける・(c) 表題を `TABLE_CAPTION` に足す、の3点。全corpus実測で **33表・33版、表題は4綴りだけ、
  両版ある16文書はすべて 1/1 の対称**、データ行は **389**。A11（1,208行）と同じ型の企画で、
  「足した行を1件ずつ原文と照合」が受入条件。**測定だけして変更は戻した**（読まない限り発火しない
  死んだ設定になるため）。<br>
  → **2026-09-10に実装し、`operating_conditions` へ入れる案は撤退した**。読むこと自体は通った——
  続きの断片は列の対応を**x座標で組む**（条件の欄は見出しを持たず断片ごとに幅が変わるので、列数でも
  `same_edges` でも続きと見なせない）。**248行が増え、247行は別実装での読み直しと一致**（残る3行は
  `CH32V103DS0.en` の続きページで単位の欄が空になるもので、値は原文どおり）。conflict は増えなかった。<br>
  **撤退の理由は下流**——`index/parts.csv` の供給電圧が `CH32L103` で `1.8..3.6V` から
  **`-0.3..4.0V`（破壊限界）** に化けた。`build_index.operating_summary` と `build_readme` は
  `symbol == "V_DD"` の min/max を取るので、**同じ表に「推奨動作範囲」と「絶対最大定格」が混ざると
  区別できない**。列に印を持たない以上、この repository の外の consumer も区別できず、表が
  積極的に誤解を招く。<br>
  → **`evidence/absolute_maximum_ratings.csv` を別の表として新設して完了**（2026-09-10）。
  **250行・全行 confirmed**（reference 0・conflict 0——両版が完全に対称）。`typ` 列を持たない・
  条件の欄が無名という形の違いも別表と整合する。**受入は250行を1件ずつ原本と照合**——列の
  対応づけを使わない別実装（末尾3列が min/max/unit、記号と単位は空欄なら直前の行から継ぐ）で
  読み直し、**250行すべてが zh と en の両版に在る**ことを確かめた。既存の正本は1バイトも動いて
  いない（純粋な追加）。<br>
  **残した穴**: en版310行のうち**60行**は記号が物理量を名乗らないので落としている
  （`∑I_INJ(PIN)` 11・`|△V_DD_x|` 系 32・`△` が別の行に落ちた綴りの崩れ 12 ほか）——
  どれも本物の事実なので、記号に名前を付けられれば拾える。zhだけが行を持つ12行も出していない。
  **この項目は完了。**
- [x] ✅ **表を跨ぐ zh/en 照合** — `CH32V203DS0` の `g_m`。**2026-09-10に直した**。原因は照合では
  なく**読み落とし**だった——各版が HSE/LSE のどちらか1行しか読めておらず、残った1行どうしが
  突き合わされていた。ヘッダがそのページに無い続きの断片を読む規則が `carry_from`（前ページで
  見出し語に当たった場合）に限られていて、**そのページ自身が見出し語を持つと読まれない**。
  限定を外し、外しすぎ（`typ=5V`・`min=Disable` の6行）を**列の境界の一致**で抑えた
  （境界を全経路に課すと既存21行が落ちるので、新しく足した経路だけ）。
  3,140 → 3,178 行（増えた38行は confirmed 35・reference 3・conflict 0、消えた行0）、
  既存50行が改善、conflicts 191 → 190。
- [x] ✅ **縦に結合された値のセルが覆われた行で消える** — 2026-09-10に上の項目の下調べで見つけた。
  資料は「2つの条件で同じ値」を**値の欄の縦結合**で書く——`t_erase_32k` の
  `DBMODE = 0, single 32K bytes` と `DBMODE = 1, single 64K bytes` は `3`/`10 ms` を共有し、
  `V_DDA` の「ADCを使う／使わない」は `2.4`/`3.6 V` を共有する。`extracted_rows` は結合セルを
  先頭の行にだけ置くので、覆われた行が**値ゼロ**になり、正本に「単位だけの行」として出ていた。<br>
  **全corpus実測で10行・18セル・5文書の zh/en 対称**。5文書とも**原本を描画して版面が縦結合で
  あることを確かめた**（`CH32H417DS0.en` p.104 の `t_erase_32k`、`CH32V203DS0.en` p.39 と
  `CH32V103DS0.en` p.22 の `V_DDA`）。`fill_rowspans` で min/typ/max の欄だけ写す——記号と項目名は
  呼ぶ側が別の継ぎ方をしているので写さない。**正本は3,178行のまま5行が埋まり、値ゼロの行が
  4 → 0**（confidence 分布は不変）。**この項目は完了。**

- [x] ✅ **続きの断片で単位が落ちる** — 2026-09-10に絶対最大定格の受入で見つけた。表の途中で
  ページが変わると、そこから単位の欄が空になる（資料は「上の行と同じ」を空欄で書く）。
  `CH32V103DS0.en` は p.21 の `I_VDD … mA` の続きが p.22 に在り、`I_Vss`・`I_IO` の単位が
  落ちて zh（1ページに収まる）と食い違っていた。`operating_rows.read_edition` は表ごとに
  記号・単位・項目名を捨てるので、続きの断片へ持ち越さない。<br>
  **⛔ 素直に持ち越すと広すぎた**——全corpus実測で50行が増え、うち**17行は min/typ/max が
  3つとも空**（それまで単位が空で `UNIT_FOR` に落ちていた行が、継いだ単位で通ってしまう）。
  conflict も 14 → 15。**変更は戻した**。<br>
  → **同日に再突入して完了**。まず「値を1つも持たない行は出さない」を決めた。**当初はこの4行
  （`t_erase_32k`・`t_erase_sec`・`V_DDA`×2）を「事実を持たない雑音」と見ていたが、原本を
  描画したら縦結合の取りこぼしだった**——上の項目で埋めて値ゼロの行は0になり、この規則は
  「増えた行が値を持つか」の検査として働くようになった（素の持ち越しが連れてきた15行の
  値ゼロ行を全部落とす）。<br>
  もう1つ要ったのが**項目名の折り返し**——続きの断片の1行目は項目名の後半だけを持つので
  （`t_CONV` の `Total conversion time` は前ページで切れ、断片には `(including sampling time)`
  だけが載る）、置き換えずに繋ぐ。小文字か括弧で始まるものだけ（`fold_header_wrap` と同じ
  見分け方）。<br>
  **正本は 3,178 → 3,209 行**（増32・置換1）。増えた32行は**引用ページの1行に値が揃うことを
  機械確認**（32/32。confirmed 行は zh/en 両版で）。内訳は **`V_PVD` の PLS レベル17行**
  （V002 6・V003 3・V103 8。en 版だけが表をページで割っていて後半が読めていなかった。値は
  zh 版と完全一致）・`t_Iatr` 5・`t_CONV` 3・`ACC_HSI` 2・`V_IOFFSET`・`V_OH`（単位が付いた）・
  `N_END`・`C_ADC`・`T_J`。<br>
  **新しい conflict 1件は資料側**——`T_J`（結温度範囲）の「型号末位为7」が **en 105℃ / zh 115℃**。
  en 版 p.41 を描画して 105 を確認した。周囲の環境温度は両版とも 105 なので zh の 115 の方が
  もっともらしいが、資料が食い違っているので両論を basis に残す。
  絶対最大定格の表（`extract_absolute_maximum.py`）は**新しい表なので最初から持ち越している**。
  **この項目は完了。**

- [x] ✅ **下付きが `*` になっている値（806 glyph・14文書）** — `0.45*V+*0.41` は
  `LOST_SUBSCRIPT` で落としている。**2026-09-02に「PDFのToUnicodeが添字glyphを`*`に写す破損」と
  記録したが、2026-09-10に原本を描画して確かめたら誤りだった**——`CH32H417DS0.en` p.104 の
  `0.45*V*+0.41` も `CH32V205DS0.en` p.56 の `CL = 50pF, V* = 2.7-3.6V` も、**PDFの版面
  そのものが小さなアスタリスクを刷っている**（pypdfium2で該当セルを切り出して目視）。
  文字層の問題ではなく**資料側の組版の欠落**なので、engineを変えてもOCRでもfont形状解析でも
  復元できない——`DD` はどこにも無い。zh/en の件数が完全に同数（H417 224/224・V203 28/28）
  なのも、同じ組版工程が両版を作っている裏づけ。<br>
  **埋めない**（推測になる）。人向けMarkdownの警告文が「印刷されたページには本当の添字がある
  ——PDFを読め」と**嘘を言っていた**ので直した（読者が原本を見ても同じ `*` しかない）。
  記録も4箇所（`lost_subscripts.py`・`pipeline/README` 日英・parity検査）を直した。
  **この項目は完了**——直しようがないと分かったので、資料側の欠落として印を出し続ける。
- [x] ✅ **bit図のセルで同じ名前が2回混ざる（16件・4文書 → 0件）** — 旧「270件の straddling-word split」を
  2026-09-10に**測り直した**もの。古い数字は「語がセル境界を跨いで割れる」広い形の実測で、挙げてあった
  例のうち `TIMCMV|V[15:0]` は既に直っている（いま1セルに `TIMCMV[15:0]` で入る）。
  いま残っているのは**同じ名前が2回、文字単位で混ざる**形だけ:

  | 文書 | 件数 | 例（出ている綴り → 本当の名前） |
  |---|---:|---|
  | `CH32FV2x_V3xRM.en` | 8 | `TIM9TRISMT9RST` → `TIM9RST`、`CCRCCFCARILCFAIL` → `CCRCFAIL` |
  | `CH32V003RM.en` | 5 | `SPI1SRPSIT1RST` → `SPI1RST`、`TIM1TEIMN1EN` → `TIM1EN` |
  | `CH32H417RM.en` | 2 | `CMDSCEMNTDCSENTC` → `CMDSENTC` |
  | `CH32V407RM.en` | 1 | `CCRCCFCARILCFAIL` → `CCRCFAIL` |

  **判定は曖昧さが無い**——出ている綴りが「ある文字列2つの完全なシャッフル」になっていて、
  復元される名前は全部その表の `Name` 欄に載っている。全部 en 版だけで、zh 版には出ない。
  **bundle のセルは正しい**（`CH32V003RM.en` p21 は `SPI1`（行1-3・列3-4）と `RST`（行5-6・同じ列）で、
  縦に繋げば `SPI1RST`）ので、壊れているのは `apply_bitfield` の縦連結より後の層。
  bit列が狭くて名前が2〜3行に折り返す図でだけ起きる。
  → **同日に11セル直した**（16 → 5）。`fix_doubled_names` は混ざりを解く仕組みを前から持っていて、
  **候補が2つ立って決まらなかった**だけだった（記述表の `SPI1RST` と、合成した `SPI1RST1`）。
  記述表に実在する綴りを合成候補より優先するようにした。52セルが直り長くなったセルは0、
  正本CSVは無変化、parity 68/68 clean。
  → **残る5件も同日に直り、混ざりは0件になった**。`CCRCFAIL`/`CMDSENTC` は候補が2つとも
  記述表の実名（`CCRCFAIL` と `CCRCFAILC`）で決まらなかった。決め手は**長さ**——混ざった綴りは
  16字で、丁度2倍になるのは8字の方だけ。`_is_doubled` を足して最後の絞りにした。
  2手で計57セルが直り、長くなったセルは0。**この項目は完了。**

- [x] ✅ **値の欄に数ではなく語が入る行が、中文版だけ落ちる** — 2026-09-11に
  `reference` 133行の内訳を測って見つけた（「相手の版が同じ記号を持つのに片版扱いのまま」を
  数えた130件のうち、本物の取りこぼしはこの1件）。`CH32H417DS0` の `R_HSEXO_ext`
  （XO ピンの外部プルダウン抵抗）は「V_IO18 の既定出力 1.8V」の行だけ典型値が抵抗値ではなく
  **`浮空`／`Floating`（＝抵抗を付けない）**で、`reads_as_value` が CJK を通さないので
  **中文版 p.82 の行が丸ごと落ち**、英語版だけの `reference` になっていた。<br>
  英語版が通っていたのは規則ではなく**偶然**——`Floating` が8字ちょうどで「記号そのもの」の
  枝（`len <= 8`）に当たっていた。`VALUE_WORDS = {"浮空": "Floating"}` を `norm_value` に足して
  語彙で揃えた（公開する綴りは英語版のもの。`docs` 以外に CJK は出ない）。<br>
  **語彙はこの1語だけ**——全corpus実測: 値の欄に CJK を持つ行は `浮空` の1行、数を含まない値は
  他に13種あって**全て記号**（`VDD` 34・`tHCLK` 24・`VDDA` 10・`F_HCLK` 2 ほか）で、語はこの
  `Floating` だけ。両版の版面を pypdfium2 で描画して、zh p.82 と en p.94 が同じ行に
  `1200 / 浮空(Floating) / — / kΩ` を刷っていることを確かめた。<br>
  **正本は3,780行のまま1行が reference → confirmed**（`basis` に両版が並ぶ）。**この項目は完了。**

- [x] ✅ **doctest がどの検査でも走っていなかった** — 2026-09-11。正規化の規則
  （`norm_value`・`same_unit`・`reads_as_value`・`wrap_rules`・`signal_vocabulary` ほか）は
  **doctest が仕様**で、規則を直すたびに例を足してきたのに、**その半分はどの検査でも
  走っていなかった**。当時12ファイル・103例のうち、`check.yml` が6ファイル61例を名指しで
  走らせており、残る6ファイル42例（`operating_rows` 26・`build_conflicts` 6・
  `extract_absolute_maximum` 3・`crosscheck_languages` 3・`extract_low_power` 2・
  `convert_structured` 2）だけがファイルを直に叩いたときしか走らなかった
  （**「全部走っていなかった」は誤りで、2026-09-15の監査で判明。訂正**）。<br>
  `pipeline/checks/check_doctests.py` を足して checks 段に載せた。落とすのは3つ:
  例の失敗・import できない・**`>>>` を書いてあるのに例が1件も集まらない**。
  3つめは実際に踏んだ罠で、`doctest.testmod` は `inspect.getmodule(obj) is module` で
  「そのモジュールの関数か」を見るため、`module_from_spec` で作った**別インスタンス**に
  対して走らせると `sys.modules` の先に import された同名モジュールの方が返り、
  **例が0件のまま黙って通る**（最初の実装がこれで、103例のうち33例＝`operating_rows` 26 と
  `wrap_rules` 7 を取りこぼしていた）。`import_module` で sys.modules と同じ実体を使う。<br>
  **3つの枝すべて壊して落ちることを確認**（`norm_value` の期待値を1字変える／存在しない
  module を import するファイルを置く／`>>>` を語として含むだけのファイルを置く）。
  **この項目は完了。**

- [x] ✅ **境界で1字が重なる隣接セル（523件 → 本物42件 → ツール側0件）** — bit図に限って「左セルの末尾＝右セルの先頭」を
  数えると523件。**記述表の `Name` 欄を当てて選別した**（2026-09-10）——両方が実名なら隣り合う別
  フィールドの偶然の一致で、それが**477件**。残る46件のうち**6件を直した**（`fix_doubled_names` の
  `heads` ガードが `n[:1] != flat[:1]` と広すぎて、同じ行に壊れたセルが3つ並ぶと巻き添えで拒否していた。
  守りたい形は「先頭1字を落とすだけ」なので `n == flat[1:]` に絞った。`TUSARTU4RST` → `USART4RST` ほか）。
  → **42件を4類型に分けて測り、8件片付いた**（2026-09-10）。**6件は誤検出**——`STSS[30:16]` は
  記述表に `STSS[30:0]` があり、31bit を16bitずつ2図に分けた上半分で正当（選別に「範囲を外すと実名」を追加）。
  **2件は候補が2つ残って決まらなかった**もので、「丁度2倍」が効かない奇数長。**余りが少ないほう＝長いほう**を
  採るようにして解けた（`CTIMCETOIMUTECO` → `CTIMEOUTC`。隣も `DTIMEOUTC` で同じ clear ビットの並び）。
  この規則で**17セル**が直った（`CEATAENDC`・`DBCKENDC`・`PENDRESET13`・`FACT22` ほか。長くなったセル0）。<br>
  → **隣と接する1字を重複の出所として許した**（2026-09-10）。列の境界を跨いだ字形は両側のセルに入るので、
  `CSS_HSE_DIS`|`SReserSved` の `S` のように名前に無い文字でも出所が説明できる。ただし**素の緩和は9セル
  壊した**——候補が増えて `TXFIFOE` が壊れた形に戻り、SDIO_ICR の `STBITERRC` が MASK 側へ化け、
  `EXTI11`|`EXTI10`|`EXTI9` の `EXTI10` が左隣の `1` を借りて `EXTI0` へ縮んだ。歯止め3つで確定:
  **(a)** 自セルだけで候補が1つに決まるならそちらを使い、緩和は候補0のときだけ、**(b)** 借りるのは英字だけ
  （数字を借りると索引が変わる）、**(c)** 候補が描画文字の接頭辞になる形（`ADC2_ETRGINJ_RM` →
  `ADC2_ETRGINJ_R`。記述表のほうが `M` を落としていた）は認めない。**24セルが直った**（`Reserved` 13件・
  `EOP`・`BIDIOE`・`DMAEN`・`EHMOD`・`TXFIFOHEIE`・`I2C1RST`・`ETIE` ほか。全て原本の bit 図の並びと
  照合済み。長くなったセル0）。<br>
  → **字形の座標から組み直した**（2026-09-10・`rebuild_from_glyphs`）。箱は「セルの左右 × その行の帯の
  上下」——セル自身の箱は `apply_bitfield` の連結後に1行目しか覆わず、`TIM7RST` が `TIM7` に切れる。
  歯止めは**組み直した綴りが記述表の名前であること**で、これが無いと `5IACTS14`→`5IACTS1` のような
  切れ落ちが通る（組み直して違う綴りになるセル791のうち、名前になるのは30だけ＝761は落ちる）。
  **30セルが直った**（`RXFIFOEIE`/`TXFIFOEIE` 6・`Reserved` 7・`IF_RX_RESET` 3・`FLASH_ST`/`TXFIFOHEIE` 4 ほか。
  全部原本と照合）。<br>
  **残り30件**——`SR`|`Res`（**版面がそう刷っている**。字形から組み直しても `SR`）・`SWPMI`|`I2C3`
  （zh の bit 図は記述表に無い略記）・`5USARTRST`|`T4USART3URST`（組み直すと `4USARTRST` になるが語順が
  違い、記述表の名前にならないので採らない）・`AWDIE`|`EOCI`（`EOCIE` の取りこぼし）。
  **綴りでも字形でも決まらない**ところまで来た。次に効くとすれば記述表の名前を使わない別の裏づけ
  （同じレジスタの他版・EVTヘッダの綴り）。<br>
  → **その「別の裏づけ」は測ったら誤りだった**（2026-09-11）。語彙をページの外へ広げる案
  （＝他版・EVTヘッダ・文書全体の名前）を全corpusで実測すると、**86セルが壊れる**——
  `SWIER0`〜`SWIER15` が `SWIE` へ 45件・`TCIF8`〜`TCIF11` が `TCIF` へ 9件・`USART2_RM` が
  `USART2` へ・極端な例では `G1I0F` が `10` へ。字形の切れ落ちが**別のフィールドの実名**に
  当たってしまうためで、いまの「このページの記述表だけ」という歯止めは**広げてはいけない**。
  `register_fields.csv` に正解の綴りが在るか（`USART5RST`・`EOCIE` は在る）は問題ではなく、
  組み直した綴りのほうが `4USARTRST`・`EOCI` と違う形になっているので、語彙を足しても当たらない。<br>
  → **本当の歯止めの穴は1つだけだった**——**bit図が添える範囲**（`EPTYPE` の下の `[1:0]`）を
  記述表が書かないこと。`_rebuilt_name` で「範囲を外すと記述表の名前」も採るようにして
  **2セルが直った**（`CH32FV2x_V3xRM.en` p.373 の `EPTYPEEP[T1:Y0]P E` → `EPTYPE[1:0]`、
  `STAT_RXSTA[1T:0_]R X` → `STAT_RX[1:0]`。版面を描画して確認）。緩めすぎないために
  **字が同じで空白だけ違うセルは触らない**——全corpus実測18件のうち16件がそれ
  （`IACTS [31:16]` は既に正しく、版面がその空白を刷っている）。<br>
  **残るこのページの3セル**（`CTRC_TTXR`・`DTOGD_TTOXG`・`STAT_TXST[A1T:0_]T X`）は、
  字形から組み直すと `CTR_TX`・`DTOG_TX`・`STAT_TX[1:0]` と**正しく出る**のに採れなかった——
  TX側の記述が **p.376**（図は p.373）に在り、`description_names` の窓（そのページ＋次ページ
  ＋表の連鎖）の外だったから。連鎖は p.375 の**説明セルの中の入れ子表**（`EPTYPE[1:0]`/`EP_KIND` の
  小表）で切れていた。<br>
  → **同日に直した**（`_nested_in`。上の節）。入れ子表に連鎖を奪わせないようにして窓が届き、
  **3セルとも版面どおりになった**。全corpusで連鎖が伸びたのは9表だけで、正本は不変。<br>
  **残るのは別の壊れ方**——`SR`|`Res`（版面がそう刷っている）・`5USARTRST`|`T4USART3URST`
  （組み直すと `4USARTRST` で語順が違う）・`AWDIE`|`EOCI`（`EOCIE` の `E` が左セルの箱に入る）・
  `INTEN15`|`5INTEN1`・`IACTS15`|`5IACTS14`（組み直すと切れ落ちる）。**どれも語彙ではなく
  箱の切り方の問題**で、字形から組み直しても正しい綴りにならない。<br>
  **2026-09-15に仕組みまで解剖した**（`CH32X315RM.en` p.78 の PFIC `IACTS`）。名前が
  **自分の1bit欄より広く刷られていて隣へはみ出す**のが原因: c0 の箱は `64.81..93.47` で
  字形は `A@68.1 C@74.1 T@79.7 S@84.6 1@89.1 5@93.3`（先頭の `I` は箱の左外）、c1 の箱は
  `93.47..122.62` で `5@93.3 I@95.2 A@99.6 …`——**境界上の `5` が左右どちらの箱にも入る**。<br>
  **字形の間隔で名前を切り分けることはできない**——同じ名前の中の字間は 4.4〜6.0pt なのに、
  隣の名前との間は **1.9pt** で、むしろ狭い（実測）。だから「x の隙間で run に割って
  run ごと箱に入れる」案は効かない。<br>
  **`fix_doubled_names` の綴り合わせでも採れない**。`5IACTS14` から先頭の `5` を落とせば
  記述表の `IACTS14` になるが、落とす字が**数字**なので歯止め (b)（数字を借りない）に当たる。
  この歯止めは `EXTI11`|`EXTI10`|`EXTI9` の `EXTI10` が `EXTI0` に縮むのを止めるためのもので、
  外せない。<br>
  → **2026-09-15に直した**。歯止め (b) を外すこと自体は正しかった——外すと**7セルが直り**
  （`5IACTS14`→`IACTS14` ほか3・`PEND9 SET8`→`PENDSET8` 2・`PEND9 RST8`→`PENDRST8`・
  `MR2 M98`→`MR28`）、**壊れるのは `EXTI10`→`EXTI0` の2件だけ**だった（全corpus実測）。
  そしてその2件は**別の歯止めで直に守れる**。<br>
  `EXTI10` が無防備だった理由は、既存の「`flat == base + そのセルの列のbit番号`なら触らない」が
  **1bit幅のセルにしか効かない**こと——`AFIO_EXTICR` は1フィールドが2bitを占めるので
  （`EXTI10` は bit21:20）列のbit番号が引けず、記述表も `EXTI0`・`EXTIx` としか綴らない。
  **行を見れば決まる**: `EXTI15 EXTI14 … EXTI8` と公差1で並んでいる。`_indexed_run` で
  「索引が連番で揃っている行のセルは、それ自体が正しい」を足して守った。<br>
  **7セルすべて原本と照合済み**（X315 p.78 の `IACTS15 IACTS14 IACTS13 IACTS12`・
  X035 p.37 の `MR29 MR28 MR27`・V407 p.102/104 と X315 p.75 の `PEND`/`SET8`・`PEND`/`RST8` を
  版面と文字層で確認）。正本は不変・parity 68/68 clean。<br>
  → **同日にさらに2セル直した**（`_respill_index`）。`CH32H417RM.en` p.38 の RCC リセット欄は
  版面が `USART5RST｜USART4RST｜USART3RST｜USART2RST｜SPI4RST` と刷るのに、
  **各セルが左隣の索引を頭に持って**出てくる（名前が1bit欄より広く、末尾の索引の字形が
  隣へ落ちるため）。2通りで直る——**自分の索引が残っているなら頭を落とすだけ**
  （`2SPI4RST`→`SPI4RST`）、落ちているなら**右隣の頭の数字が自分の索引**なので
  それで記述表を引く（`3USARTRST` ＋ 右隣の頭 `2` → `USART2RST`）。
  全corpus実測: 前者1セル・後者1セル・候補が複数になるものは0。版面と照合済み。<br>
  **残るのは2種で、どちらも資料側**:<br>
  ① `SR`|`Res` 3件——**版面がそう刷っている**（字形から組み直しても `SR`）。<br>
  ② `AWDIE`|`EOCI`（`CH32V407RM.en` p.175 の ADC_CTLR1）——**これも資料側だった**
  （2026-09-15に版面を描画して確認）。bit図が
  `DISCNUM[2:0]｜JDISC｜DISC｜JAUT｜AWD｜SCAN｜JEOCI｜AWDIE｜EOCI｜AWDCH[4:0]` と
  **名前を切り詰めて刷っている**（記述表は `EOCIE`・`JEOCIE`・`JDISCEN` と綴る）。
  抽出は版面に忠実で、直すべきものが無い。<br>
  ③ ツール側で残るのは `5USARTRST`|`T4USART3URST`（H417 p.38 の bit19/18）だけ——
  **自分の索引が右へ落ち、かつ右隣も壊れている**ので埋める数字が取れない。
  `CH32H417RM.zh` p.35 の `1EN`/`2EN` 系5セルは別の形（名前の前半が別の行に在る縦割れ）。
  → **さらに大きい塊が見つかって直った**（同日・`_join_wrapped_rows`）。`CH32H417RM.zh` p.35 の
  RCC クロック使能欄は**名前が2段に割れたまま**だった（上段 `SWPMI｜I2C3｜DAC｜…`／
  下段 `EN｜EN｜EN｜…`）。`apply_bitfield` の縦連結は「跨るセルがある」か「**上段**が同じ
  綴りの繰り返し」でしか働かず、**下段**が繰り返しのこの形はどちらにも当たらない。
  **繋いだ綴りが記述表の名前になるか**で決めるようにした——2段のまま正しい図（TIM の
  CCMR は上段が出力名・下段が入力名）は繋いでも名前にならないので当たらない。<br>
  全corpus実測: **19表・257セル**が繋がり、名前にならない列は corpus 全体で1つだけ
  （`CH32X035RM.en` p.71 の `TIM1_RM[`。原本の側が切れている）。だから条件は「外れは1列まで」。
  18ページの差分を全部目視して、`SWPMIEN`・`RXFIFOHFIE`・`SMBALERT`・`ADD10`・`CC4DE` のように
  **どれも正しいフィールド名に繋がる**ことを確かめた。境界重なりの検出数は 39 → **17**。<br>
  → **2026-09-16、残るツール側を直した**（`_index_family`）。決め手は**行が索引の族**で
  あること——`USART5RST｜USART4RST｜USART3RST｜USART2RST` のように並ぶ行では bit 位置と
  索引の差が一定なので、**両端が読めていれば間は族が決める**。`CH32H417RM.en` p.38 の
  `RCC_HB2PRSTR` は bit20 の `USART5RST` と bit17 の `USART2RST` が正しく、間の2つが
  `5USARTRST`・`T4USART3URST` だった。<br>
  **歯止めは2枚**。(1) 直すセルが**まだ名前でない**こと（`Reserved` の行を族で埋めるのを
  止める。`INTEN14｜Reserved｜INTEN12` の bit13 がこれ）、(2) 族が言う綴りの**索引以外の
  字が、壊れたセルの中に順番どおり在る**こと（`USART4RST` の `USARTRST` は `5USARTRST` の
  中に在る。`INTEN` は `Reserved` の中に無い）。(2) を外すと doctest が落ちることを確認した。
  見るのは**族の両端の間**だけ——行全体へ広げると `FBM1514131211`（5つのラベルが1セルに
  潰れたもの）が `FBM11` に化けた。**族が言う綴りが記述表に在ることは求めない**——
  H417 p.38 の記述表は名前を2つしか持たず `USART4RST` を含まないし、`LCK11` はその文書の
  どこにも綴られていない。綴りを決めているのは**その行そのもの**で、外の語彙は引かない
  （引いても結果は同じ3セルだと実測した）。<br>
  **置く位置が要**——綴り合わせの**後**に呼ぶ。族の両端が読めていることが条件なので、
  端そのものが壊れているうちは働けない（この時点まで bit20 は `USART5URST` だった。
  先に置いて差分ゼロになり、一度踏んだ）。<br>
  **全corpus 68 文書を書き出し直して、変わったのは3セルだけ**: `5USARTRST`→`USART4RST`・
  `T4USART3URST`→`USART3RST`（H417 p.38）・`LCK1LC1K 1`→`LCK11`（`CH32FV2x_V3xRM.en` p.148
  の `GPIOx_LCKR`）。**3セルとも原本を描画して版面と照合済み**。正本 CSV は不変・
  parity 68/68 clean・doctest 178→182 例。<br>
  **残るのは資料側の2種だけ**——`SR`|`Res`（版面がそう刷っている）と `AWDIE`|`EOCI`
  （bit図が名前を切り詰めて刷っている。`CH32V407RM.en` p.175）。**ツール側は0件。**
  `INTEN15`|`5INTEN1`（X315 p.73）は**この項目の記録が誤っていた**——実際の行は
  `INTEN15｜5INTEN1｜4INTEN13I｜3INTEN12` で正しく読めているセルが1つしかなく、族が
  立たない。索引が右へ落ちる形の連鎖なので、`_respill_index` の側の課題として残る
  （検出器の数え方では1件）。

### 2026-09-15 入れ子表に連鎖を奪わせない（記述表がページを跨いで途切れる件）

D19 の最後の項目で「次に効くとすれば入れ子表をまたぐ連鎖」と書いた案を測って、入れた。

- **原因**は `document_chains` が**ページ末尾の表で無条件に `open_chain` を置き換える**こと。
  表の中の表（説明セルの中の小表）がページ末尾に来ると連鎖を奪い、**次ページの続きが
  宙に浮く**——続きの断片は見出し行を持たないので `description_names` が名称列を見つけられず、
  bit図の組み直しの正解表がそこで途切れる。`CH32FV2x_V3xRM.en` p.375 の
  `EPTYPE[1:0]`/`EP_KIND` の小表（USBD_EPRx の `EP_KIND` の説明セルの中にある）がそれで、
  TX 側の説明が載る p.376–377 が別の連鎖になっていた。
- **歯止めは箱の包含**（`_nested_in`）。連鎖を奪う位置の入れ子表は全corpusで142あるが、
  **これで実際に連鎖が伸びるのは9表**（7文書・22ページ）。人向けMarkdownの差は
  「宙に浮いていた断片が、結合表への案内（⬆ Table continued）になる」形。
- **正本は1バイトも動いていない**——`document_chains` は `extract_debug_wiring` と
  `extract_option_bytes` も使うが、伸びた9表はどれもそれらの章ではない（`check_baseline` で確認）。
- **p.373 の USBD_EPRx の bit 図が版面どおりになった**——
  `CTR_RX｜DTOG_RX｜STAT_RX[1:0]｜SETUP｜EPTYPE[1:0]｜EP_KIND｜CTR_TX｜DTOG_TX｜STAT_TX[1:0]｜EA[3:0]`。
  残っていた3セル（`CTRC_TTXR`・`DTOGD_TTOXG`・`STAT_TXST[A1T:0_]T X`）は、字形からは
  正しく組み上がるのに正解表が窓の外だったもので、窓が届いたので採れるようになった。

### 2026-09-15 単位の規則の抜けを塞いだ（3,907 → 3,939・reference 132 → 95）

落ちている行の次の塊は「単位が記号の名乗る量と合わない」170行。**半分は規則の抜け**だった。

- **中文版だけが漢字で書く単位**——`年`（`Years`）・`次`（`Times`）。`UNIT_FOR` は既に
  `^t_RET$`＝`years?`・`^N_`＝`times?` を持っていたが、`年`/`次` に当たらず**中文版の行だけ
  丸ごと落ちて**いた（`t_RET` 24行・`N_END` 25行）。`VALUE_WORDS` に足した（`浮空` と同じ型）。
- **語で書く単位は単複が揃わない**——`CH32V003DS0.en` は `year`、`CH32H417DS0.en` は
  `Years`。`same_unit` で `year`/`time` だけ末尾の `s` を落として比べる（`ms`・`us` の `s` は
  接頭辞の一部なので一律には落とさない）。これを入れないと**8件の偽 conflict**が立った。
- **電源の立ち上がり速度**（`us/V`）は `^t_VDDA?$` しか見ておらず、`t_VDD33`・`t_VDD33A`・
  `t_VHV`・`t_VCC12V` が落ちていた。`^t_V` に広げ、時間そのものの `t_V…`
  （`t_V(BL_NE)` は ns）も通す。**ただしこの4記号は正本に1行も増えていない**——
  その表（`CH32H417DS0` の `表3-3 上电和掉电条件` ほか）は読み取りの窓の外にあり、
  単位以前に到達していない（2026-09-15の監査で判明。規則の抜けは塞いだが行は増えない）。
- **ミリオーム**は抵抗の単位（`R_ONN`/`R_ONP` は 28/42 mΩ）。`[kKM]?Ω` に `m` を足した。
  **これも正本は増えない**——`R_ONN`/`R_ONP` は `CH32V006DS2.zh` にしか無く、その文書は catalog の範囲外（同上）。
- **`C`/`R` で始まるが静電容量・抵抗でない名前**——OPA の `C_MRR`（dB）・`C_MIR`（V）、
  温度センサの `R_TS`（℃）。それぞれ名指しの規則を先に置いた。
- **資料が `V` で始まる名前を付けた時間**——`V_F(RST)`/`V_NF(RST)`（「RST 输入可被滤波脉宽」＝ns。
  両版とも `VF(RST)` と刷る）。綴りは資料どおりに保ち、単位だけ許す。**これも行は増えない**
  （その表が窓の外。同上）。<br>
  **実際に行が増えたのは3つだけ**——漢字の単位（`t_RET`・`N_END`）、`C`/`R` で始まる別量
  （`C_MRR` 9・`C_MIR` 5・`R_TS` 1）、別のクロックの数で書く単位（`f_TRIG` 13・`t_LOCK` 1・`f_s` 1）。
- **別のクロックの数で書く単位**——`1/fADC`（ADC クロック何個ぶん）・`fADC`・`1/FPLL_IN`。
  資料は同じ上限を `875 kHz` と `16 1/fADC` の両方で書く。名前に `_` が入る形も許す。

**正本は 3,907 → 3,939 行**（+32・消えた行0・新しい conflict 0）。reference は 132 → 95 に
減った——中文版の行が揃って confirmed になったため。

**残る76行の棄却は正しい**: 24行は上の「2記号の分割」の相方（`t_SCK` に MHz、`f_TXC` に ns）、
20行は `F_PLL_IN` に `%`（「PLL input clock duty cycle」の行が上の行から記号を継いだもの）、
残りも同じ型。**この検査は効いている。**

### 2026-09-15 1つのセルが2つの記号を並べる行を開いた（3,780 → 3,907）

抽出が落としている行を掃いたら、最大の塊が「2記号が1行に畳まれている」169行だった
（`t_/t_r(SDA)_r(SCL)` ほか14綴り・192セル）。**原本を見ると畳まれてなどいない**——
版面は基底を `/` で、添字を空白で並べている:

    t /t              f /t              C /C
    r(SDA) r(SCL)     SCK SCK           L1 L2

平坦化すると在りもしない綴りになるだけで、**位置で対にすれば2つの記号**。値はその行が
1つ持ち、両方に掛かる（`SDA と SCL の立ち上がり時間 max 1000ns`）。`paired_symbols` で
記号ごとに行を開いた。1行ずつに割れた版（`t /` `su(HSYNC)` `t` `su(VSYNC)`）も同じ形で扱う。

**量が違う組をここで判断しないのが要点**——`f_SCK`/`t_SCK` は周波数と周期で、行の値は
どちらか片方のもの。分けたあと `keep_row` の既存の単位検査が落とす: `t_PixCLK` と
`t_MDC` は単位が `MHz` なので落ち、`f_TXC` は単位が `ns` なので落ちる（TXC の行は
「clock frequency」と書いてあるが値は 7.2/8/8.8 ns ＝周期）。**判断を増やさずに済んだ。**

**正本は 3,780 → 3,907 行**（+127・消えた行0・全て confirmed で両版一致）。内訳は
`t_r(SDA)`/`t_r(SCL)` 32ずつ・`t_f(SDA)`/`t_f(SCL)` 16ずつ・`t_su/h(HSYNC/VSYNC)` 3ずつ・
`t_w(SCKH)`/`t_w(SCKL)`・`t_r(SCK)`/`t_f(SCK)`・`f_PixCLK` 3・`f_SCK` 2・`f_MDC` 2・
`t_TXC` 2・`C_L1`/`C_L2`。conflict も reference も動いていない。

### 2026-09-15 不変量を3つ測って、1つだけ足りなかった

正本に対する「安い機械的な不変量」をさらに探して、3つ測った。**2つは既に検査が在り、
1つは向きが片方だけだった**——測ってから足すと、重複した検査を増やさずに済む。

- **レジスタの field の bit が重ならない** → **使えない**。重なりは1,471組あるが、
  ほとんどが正当——EVT ヘッダは群のマスク（`LOW` = bit31:29）と個別ビット（`LOW0`〜`LOW2`）の
  両方を定義する。名前が前置でない組に絞っても2,178組残り、その大半は
  `ECDC_IV` の `31T0`/`63T32`/`95T64` のような**128bit レジスタの語**（配列なので全部 bit0 から）。
  register 配列を模さない限り不変量にならない。
- **`memory_map` の領域名が一意** → **既に在った**（`check_tables` が
  `(family, kind, region, condition)` で見ている）。`kind` が鍵に要るのは、`FLASH` が
  linker script 由来の `link-origin` と header 由来の `memory`（0x08000000）の2行を持つから
  （**FLASH を持つ12 family すべて**。`CH32H417` は `link-origin` が条件つきで2行あり計3行）。
- **割り込み番号が一意** → **番号→名前は既に在ったが、名前→番号は見ていなかった**。
  同じ名前が2つの番号に出るのも「1つの割り込みが2行になった」印なので、既存のループに
  1つ足した。全corpus実測: どちらの向きも重複0。壊して落ちることを確認
  （`CH32V20x` の `TIM5` を同じ条件で64番にも足す → 名指しで落ちた）。<br>
  **条件（SKU 変種のマクロ）を鍵に入れるのが要点**——`CH32V20x` の vector 61 は `_D6` では
  `UART4`、`_D8` では `ETH` で、条件が違えば同じ番号が別の割り込み（番号が重複する86行は
  すべて条件を持つ）。

### 2026-09-15 自動更新が置いていく凍結台帳（F-65）を直し、機械で持つようにした

資料取り込みの走行で、**取り込みと無関係な台帳のずれ**が1件混ざっていた——
`catalog/toolchains.csv` が origin の自動commit `fdb0e20`（update tool versions）で
書き換わったのに、凍結台帳が同じcommitに入っていない。handoff が「目録の自動更新は
台帳も同じcommitに含める」と決めている型の抜けで、**次に正本を触った人のcommitが
赤くなる**（実際、取り込みが動かした15表と区別する手間が要った）。

- `toolchains.yml` に `check_baseline.py --record` の段を足し、commit に
  `pipeline/baseline/tables.csv` を含めた。`update.yml` が `catalog/documents.csv` に
  対して既にやっていたのと同じ形で、理由も同じ（常時赤い検査は読まれなくなる）。
- **同じ抜けを機械で捕まえる `check_tables.workflow_ledger` を新設**——正本の置き場
  （`catalog/`・`evidence/`・`index/`）か `-A` を `git add` する workflow は
  `check_baseline.py --record` を走らせること。**正本を commit する workflow は2つだけ**と
  掃いて確かめ（`check.yml`・`structured-repro.yml` は commit しない）、両方外して
  落ちることも確認した。決まりを文章ではなく検査で持つ。

### 2026-09-15 F-64 を閉じた——版が食い違う pin 機能を `conflict` で1行にした

同じ pad で両版が違うことを言っている組を `conflict` にまとめた（`extract_pin_tables.pair_dissent`）。
それまでは zh/en それぞれの `reference` 2行で並び、**`index/conflicts.csv` に出ず総数にも
数えられていなかった**。

- **対応付けは signal を先に**。機能の identity は名前のほうで、AF 番号はその値だから。
  route を先に見ると、zh の `LTDC_CLK(AF14)` が en の `SDRAM_A3(AF14)` と当たって
  「AF14 の機能名が変わった」という**在りもしない食い違い**になる——原本を読むと
  中文版 V1.9 は `LTDC_CLK` を AF13→AF14、`SDRAM_A3` を AF14→AF15 と**それぞれ1つ
  繰り上げた**だけで、間に何かを挿れてはいない（両版のセルの全文を突き合わせて確認）。
  名前で当たらないものだけ route で当てる。**候補が1つに決まるときだけ**対にして、
  決まらなければ片版の `reference` のまま残す。
- **出すのは原典（中文版）の読み**で、英語版の言い分は `basis` に
  `+!pin-table:en(=af-13)`／`+!pin-table:en:signal(=QSPI2_SIOX0)` で残す。
  **中文版が正しいことは版面で裏が取れる**——英語版のままだと `QSPI2_SIOX0` が
  `PB11` と `PB13` の**両方**に af-11 で載る（zh なら PB11〜PB14 が SIOX0〜3 の連番）。
  `SDRAM_CKE1`/`SDRAM_DQM2` も中文版が `PB9` と `PE6` で入れ替えている。
- **23組が対になった**（全部 `CH32H417DS0`。英語版がまだ改版されていないため）——
  AF 番号だけ違う**7組**（`PE14 LTDC_CLK` 4・`PE14 SDRAM_A3` 3）と、同じ AF 番号で
  名前だけ違う**16組**（`PB13` 4・`PB14` 4・`PB9` 3・`PC6` 3・`PE6` 2）。
  （**6/17 と書いていたのは誤りで、2026-09-15の監査で訂正**）
  `pin_functions` 28,471 → 28,448 行（conflict 12 → 35・reference 105 → 59）、
  `index/conflicts` 185 → 208 行。**同じ pad に両版の余りが残っている組は0**
  （対にできるものは全部対になった）。残る `reference` 59 行は本当に片版だけの機能。
- `build_conflicts` は手を入れていない——`field` は `basis` が名指す列名から決まる
  仕組みが既にあり、`!pin-table:en:signal(=…)` は `signal`、`!pin-table:en(=…)` は
  `ASSERTS` の `route` になる。

### 2026-09-15 区切りの無い `(AFn)` と、索引の「数字を全部繋ぐ」チャネル数

F-64 の対応付けを測る過程で、**在りもしない綴りが1つ正本に出ていた**のを見つけた。

- **`(AFn)` はそこで語が終わる**（`extract_pins.signals`）。`CH32H417DS0.zh` p.29 の `PF8` は
  `TIM11_CH3(AF13)QSPI1_SIO0(AF10)` と刷る（区切りの `/` が無い。英語版は同じ2つを改行で
  分けていて正しく読める）。分けないと `TIM11_CH3(AF13)Q` という綴りが `default` の機能として
  出て、続く `QSPI1_SIO0` が頭の `Q` を失って `SPI1_SIO0` になっていた。
  全corpus実測: `(AFn)` の直後に区切りが一切無い箇所は**この1つだけ**。
  正本は 28,473 → 28,471 行で、消えた2行はどちらも在りもしない綴り。代わりに
  `QSPI1_SIO0 af-10` と `TIM11_CH3 af-13` が **reference → confirmed**（両版が揃った）。
- **その綴りの崩れが索引まで届いていた**。`index/timers.channels` は役目の綴りから数字を
  **全部繋いで**いて（`re.sub(r"\D", "", "CH3(AF13)Q")` → `313`）、`CH32H417 TIM11` が
  **313 チャネル**と出ていた。`CH` の直後の数字だけを読むように直す。<br>
  **同じ壊れ方がもう1件あった**——`CH32V407 TIM1` が **13 チャネル**。こちらは綴りの崩れでは
  なく `TIM1_CH1_3` の `_3`（CH32V407 の remap 変種の番号）を繋いだもので、**資料は正しく、
  索引の数え方だけが誤り**だった。どちらも 4 になる。
- **`check_tables.timer_channels` を足した**。チャネル番号は **1から連番**（全corpus実測
  2026-09-15: 55 の timer×family すべて）で、`index/timers.channels` は pin に出ている
  最大値と一致する。2つの枝とも壊して落ちることを確認
  （`channels` を 9 に書き換える／`CH2` を `CH7` にして連番を崩す）。
  行が正しそうな顔をしたまま索引の数だけが化ける型を捕まえる。

### 2026-09-15 pin 表の機能列を版面どおりに読ませた（F-64 の母数を測って出てきたもの）

F-64（同じ pad・同じ signal の zh/en 差が `conflict` にならない）の母数を測ったら、
**片版だけの行 199 のうち 72 対が「相手の版にも対になる行がある」**で、その中身が
2種類に割れた。大きいほう（45対）は資料の食い違いではなく**見出しの取り違え**だった。

- **45対**: `CH32H415REU6` のアナログ系機能（`ADC_IN0`・`OPA3_OUT0`・`SWCLK`・`USBHS_DP` ほか）が
  zh では `route=default`、en では `route` 空。**両版のセルは1字も違わない**——違うのは
  機能列の見出しだけで、`CH32H417DS0` の `表2-1-3`（CH32H415）は zh が `引脚功能（2）`、
  en が `Remapping function(3)` と刷る。見出しが列の役目を決めるので、同じセルが版ごとに
  違う route になっていた。**取り込み前から在った**（今回の改版とは無関係）。<br>
  **英語版の見出しが誤り**と裁定した——同じ文書の 2-1-1・2-1-2 は同じ内容を
  `引脚功能(2)`／`Pin function(2)` の列に置き、脚注も (2) が pin function・(3) が重映射
  （zh の注3は「重映射功能下划线后的数值…」でこの列の書き方ではない）。両版の版面を
  pypdfium2 で描画して確認。`curated/pin-table-columns.json` に `function_column` を足して
  上書き（`curated/figure-captions.json` が同じ文書の英語版の誤植を既に持っているのと同じ型）。<br>
  全corpus実測: 機能列が `remap` だけの pin 表は**この1表だけ**（抽出器が読む pin 表は62。`CH32M030DS2`・`CH32V006DS2` の2表を足した64でも結論は同じ。**64表と書いていたのは読む表の数ではなく、2026-09-15の監査で訂正**）。台帳が当たらなかった
  ときは黙らず言う（`function_column=… は当たらなかった（機能列 []）`。実際に当ててみて確認）。<br>
  **正本**: `pin_functions` 28,518 → 28,473 行（90行が45行の confirmed に畳まれた）、
  `index/pinout` 25,017 → 24,972 行。人向け README から H415 の `(no route stated)` 列が消えた。
- **残る27対が F-64 の本体**（全部 `CH32H417DS0`。英語版がまだ改版されていないため）——
  同じ pad・同じ signal で AF 番号だけ違うもの7対（`PE14 LTDC_CLK af-13`/`af-14`・
  `PE14 SDRAM_A3 af-14`/`af-15`）と、同じ pad・同じ AF 番号で signal 名だけ違うもの20対
  （`PB13 QSPI2_SIOX0`/`SIOX2`・`PB9 SDRAM_DQM2`/`SDRAM_CKE1`・`PC6 SPI2_MCK`/`I2S2_MCK`・
  `PF8 QSPI1_SIO0`/`SPI1_SIO0`）。**`PE14` は行ごと1列ずれている**（zh の af-14 が en の
  af-13、zh の af-15 が en の af-14）ので、どちらの見方でも同じ1つの食い違い。
  これらは本物の資料の食い違いなので `conflict` に載せるべきだが、鍵の設計を決めるのが先
  （F-64 に記録）。

### 2026-09-15 CH32H417 中文版の改版を取り込んだ（DS V1.8→V1.9・RM V1.7→V1.8）

mirror（`ch32-riscv-ug/CH32H417` a95806a・2026-09-10）が中文版の2文書を差し替えた。
ページ数はどちらも不変（DS 130・RM 879）だが中身が動いている。**コード変更とは別のcommit**。

- **review sidecar の引き直しが要った**。`structured/CH32H417RM.zh/review.json` は原本 hash に
  縛られていて（D16「原本更新時に古い review を自動流用しない」）、converter が第1段で止まる。
  34件の判断を**スクラッチへ変換した新版の bundle と突き合わせ**、表題（表番号＋本文）で
  1対1に引き直した——**34/34 が一意に決まった**（USB 端点の3件だけは本文が同じ表題を
  2群が共有するので、表番号込みの表題で解いた）。ページは章9〜31で2つ前へずれる。
- **新版が表番号の刷り間違いを2つ正していた**——`表10-35`→`表9-35`（GPIO 相关寄存器列表）・
  `表10-36`→`表9-36`（AFIO）。`printed as …` の note は役目を終えたので落とした。
  **残る刷り間違いは1つ**で、p828 の LTDC は章43なのに `表38-1` と刷る（canonical `43-9` のまま。
  新版の版面で確認。文書中に `表 43-N` の表題は1つも無い）。en 版の表題の有無を言う note 2件は
  刷り番号と無関係なので残した。
- **正本の動き**: `pin_functions` 28,483 → 28,518 行・`index/pinout` 24,982 → 25,017 行。
  中身は3種類——(1) `CH32H415REU6 PB10` の12機能が **reference → confirmed**（中文版に
  その行が入った）、(2) 中文版だけが持つ機能の追加（`PB12 LPTIM2_CH2`・`PB8/PB9 SDRAM_CKE0/1`・
  `PE9/PE10 USART8_RTS/CTS`）、(3) **両版が食い違うようになった行**が confirmed から
  zh/en 別々の reference 2行に割れたもの（`PB13 QSPI2_SIOX0`(en)/`SIOX2`(zh)・
  `PB14 SIOX1`/`SIOX3`・`PE14 LTDC_CLK af-13`/`af-14`・`PE14 SDRAM_A3 af-14`/`af-15`）。
  英語版はまだ改版されていないので、**資料側の齟齬**として両論が残る。
  ほかは RM のページ参照のずれ（`timers`・`dma_requests`・`registers`・`register_fields`）と、
  中文版が脚注記号 `（5）` を落としたことによる `product_attributes` の表示差、
  `SDIO DCTRL` が RM 番地照合を得て reference → confirmed。
- **⚠ この食い違いは `index/conflicts.csv` に出ない**（185行のまま）。同じ pad・同じ signal で
  AF 番号だけが違う形は、`pin_functions` の行の鍵（`part_number, pad, signal, route`）が
  `route` を含むため**別の行**になり、どちらも `reference` で並ぶ。人向け README では
  `PE14 | … | LTDC_CLK | LTDC_CLK | …` と同じ signal が2つの AF 列に出る。
  **`conflict` として数えるべき形**に見える——次の課題（下の F-64）。
- **取り込みと無関係な台帳のずれを1件見つけた**: `catalog/toolchains.csv` が origin の自動commit
  `fdb0e20`（update tool versions）で書き換わったのに**凍結台帳が同じcommitに入っていない**。
  handoff が「目録の自動更新は台帳も同じcommitに含める」と決めている型の抜け。今回の
  `--record` で一緒に直したが、**自動化側の穴は残っている**（F-65）。

### 2026-09-24 エラッタ台帳の腐りを検査に載せた／H417 RM のロット注記4件

**検査の穴**: `scan_errata` は「既知 23 件中 19 件を確認・未確認 4 件」と印字していたのに、
**終了コードは NEW の件数しか見ていなかった**——`regenerate.py --verify` は緑のまま通り、
台帳の行が根拠を失っても誰も気づかない。未確認を種類で分けて、**資料を引く行の `match` が
どこにも当たらなければ落ちる**ようにした。いまの文に無いのが正しい2種類（実測の行・過去の版を
名指す行）は除外する。`x315-clock-tree-lot5` の `match` を空振りさせて落ちることを確認した。

**未確認4件の実態**: `x035-*-open-drain` の2件は実測（2026-09-22）で、資料に文が無いのが正しい。
`h41x-lot5-features`・`h41x-clock-tree-lot5` の2件は**私が一度「X315 から類推して書かれた」と
見立てたが誤りだった**——ミラーの履歴で全版を読み直すと、`CH32H417DS0` の **V1.3〜V1.8 には
両版とも実在**し（「对于批号第5位为0的产品，未提供GPHA、Ethernet、SerDes、CAN功能」・
「上图中标蓝的部分仅适用于批号第五位大于0的芯片」）、**V1.9（zh 2026-09-10・en 2026-09-21）で
WCH が両方を消した**。RM のクロックツリー図の但し書きも同じ改版で消えている。
消した理由（制約が解けたのか、そのロットを出荷しなくなったのか）は資料が言わないので、
**行は残して出所を `CH32H417DS0.PDF@V1.8 p.4` と過去の版にした**（市中にそのロットは残る）。

**H417 RM のロット注記4件を足した**（`h41x-*-lot3`。条件は「批号第五位小于3」で既存の「=0」とは別）:
I3C の IBIF がデータ無し IBI で立たない（zh p.374／en p.440）・SAI の FSPOL=0 で外付けプルアップが要る
（p.672／p.792）・QSPI のメモリマップがデータ専用で命令アクセス不可（p.677,682／p.798,804）・
GPHA の `PL[13:0]` は MODE=011b のとき 0 より大きく（p.859／p.1009）。10箇所すべて KNOWN になった。
英語版は `match` を行の折り返し（` / `）に耐える形にした。manual を引く行は `--rm` の全走査でだけ
判定する（既定の走査は DS だけを見るため）。

**残したもの**: H417 RM の `--rm` 走査の残り10件はロット依存ではない誤検出（I2S の手順の
「倒数第」「penultimate」・SAI の `slot number` が `lot number` に当たる）。うち1件、en p.722 の
SDIO `DTMODE` の注記が「**CH32F20x_D8** のロット番号下6桁」と別の製品の話をしている——
他の manual からの写し間違いと思われる資料側の記録（en 版だけ）。`--rm` 全体の NEW 235 件の
棚卸しは別件。x035 の2件の `description` の綴り（curated と HEAD の生成物が違った件）は**人の
判断待ちのまま**。

### 2026-09-25 CH32L103 の FLASH_OBR を実機で決着させた（F-77）

`register_fields` の CH32L103 `FLASH_OBR` `DATA0`/`DATA1` は、EVT header（`[17:10]`/`[25:18]`）と RM
（`[19:12]`/`[27:20]`）が食い違って `conflict` だった。ArduinoCore-CH32 側で ch32rv から data0=0x5a・
data1=0xc3 を書いて `FLASH_OBR`（0x4002201C）を読むと **0x0c35acfc**——RM の位置で 0x5a/0xc3、header の位置
では 0x6b/0x0d。**header が2ビットずれている。** 同じ手順で V203（0x030d68fc）と V003（0x030d6bdc）は
`[17:10]` で 0x5a/0xc3 になり、header と RM が一致している系列の配置と同じ（記録: wch-protocols `856ba44`）。

入れ方（ユーザーの裁定・案 A）: **証拠は資料の言い分の表なので `conflict` のまま**、`basis` に
`obr-readback:wch-linke(=19:12)` を足す（実測は `curated/register-fields-measured.json`。この file は行を
作らず、資料が既に述べている位置を決めるだけ）。**索引 `index/registers.csv` は測った位置を採る**——
F-41 で格子の値を採るのと同じ規則。資料側の問題台帳に F-77 として1行。

**残り**: CH32V205 は同じ食い違い（EVT `[17:10]` / RM `[19:12]`）でまだ測っていない。USER の範囲
（EVT `[7:2]` / RM bit7）は USER が既定の 0xFF で今回の測定では決まらない。

## E. consumerからの依頼

`ArduinoCore-CH32`が`docs/research/`で出している依頼。上流はこのrepositoryなので、
受けるかどうかもここで決める。**2026-09-01からは`ch32rv`（Rust製CH32書き込みツール）も
`docs/data-requests/`で依頼を出す**（1依頼1ファイル・self-contained。R-28〜R-30が最初の3件）。

| # | 依頼 | 状態 |
|---|---|---|
| R-19 | signal名の正規化と分割remap field | ✅ **実装済み**（2026-08-20〜21）。D-0〜D-4すべて。[extraction-survey](extraction-survey.ja.md)参照 |
| R-20 | レジスタマップ（D-1〜D-8） | 🔧 **機械的に集められる部分を実装**（2026-08-25、`tools/build_registers.py`）。`register_blocks` 676行（D-1）・`registers` 4,995行（D-3）・`register_fields` 33,365行（D-4。field 24,792のうちRM一致6,829・conflict 38）・`register_layouts` 353行（D-5。型数は調査どおりI2C 4/GPIO 6/USART 8…）。D-6は`interrupts.csv`。**RM zh版の絶対アドレス表でD-1/D-3を裏取り済み**（2026-08-26: 8,369行のうち5,110行が一致・不一致4、blocks 548 confirmed、registers 2,762 confirmed）。**D-7 も実装**（2026-08-26: `dma_requests.csv` 650行。RMのDMA章の格子をzh/en両版で照合、577 confirmed。H417はDMAMUXの番号表）。**未着手**: 構造体を持たないdefine群（M030 `UART_*`等1,591行）のmember対応。見方は`tables/README`。[register-map-survey.ja.md](register-map-survey.ja.md) |
| R-24 | クロック関連データ（C-1〜C-8） | ✅ **C-1〜C-8を実装**（2026-08-21）。`clock_configs.csv`・`clock_prescalers.csv`・`clock_sources.csv`＋`operating_conditions.csv`拡張 |
| R-24追補 | クロック表の追補（A-1〜A-4）とremapの要確認（B） | ✅ **実装済み**（2026-08-21）。`clock_symbols.csv`・`evt_variants.csv`新設、`operating_conditions.csv`に`typ`列、remapの誤帰属を修正 |
| R-24追補2 | クロック切替に要るレジスタ/ビットとflash latencyの取りこぼし（D-1〜D-4） | ✅ **実装済み**（2026-08-21）。`clock_symbols.csv`を77→429行に拡張、`clock_init.csv`新設、`clock_configs`に`flash_sck_div`列 |
| R-24追補3 | CH32V103のSTKレジスタほか（E-1〜E-5） | ✅ **全件クローズ**（2026-08-22）。E-1は探されたレジスタが存在せず`systick.csv`で回答、E-2はRMに記述なし、E-3は`memory_configs.csv`新設、E-4/E-5は`clock_symbols`の集め方を直した |
| R-25 | 表の追加依頼3件（timers・port/pin・preferred印） | ✅ **2件実装・1件は回答**（2026-08-25）。`timers.csv`新設、`pin_roles`に`port`/`pin`。preferred印は「電源投入時の状態」なら資料が既に持つ（`route`の`main`/`default`）ので列を足さず`tables/README`に区別を書いた |
| R-26 | 追加テーブル4件＋参考1件 | ✅ **全5件実装**（2026-08-25）。`flash_geometry`・`opa_cmp_registers`・`adc_internal`・`usbpd_plumbing`・`clock_enables` |
| R-27 | debug module の DATA0/DATA1 レジスタの hart 側アドレス（family別） | ✅ **実装**（2026-08-26）。`index/debug_data.csv` 12 family（2026-10-10 更新: confirmed 9・reference 3・missing 0）。`pipeline/extract/manual/extract_debug_data.py`。下の「R-27」参照 |
| R-28 | chip ID（device_id）のevidence表（ch32rv 0001・0007・0008） | ✅ 2026-10-08に公式EVTのID一覧を生成器へ追加、72→105行（101型番）。H417/M030/V205/V407/X315の全型番、V467/X305/M103も収載。実測V205RCT6/X315MCU6はconfirmed、資料のみはreference。未収載3型番は資料にIDが無いため推測しない。ch32-data clone不在時の明示的据え置きオプションも追加。**2026-10-14 に ch32-data の取り込み自体を外した**（外部サイトに依存しない。EVT＋実測のみで98行、未収載7型番）。EVT が ID を2つ書く CH32V203F6P6 は収載しない——ch32rv と合意（同日。ch32rv は1型番1IDで読むので2行は誤読される。ID の無い型番の扱いは ch32rv 側で吸収する案を検討中） |
| R-29 | debug interface種別（1線SWIO/2線RVSWD）の明示列（ch32rv 0002・優先度中） | ✅ **既存データぶんを実装**（2026-09-01。**新しいPDFは読んでいない**）。`index/debug_interfaces.csv`新設（27 series・swio 5／rvswd 11／未記載11）。`pipeline/build/build_debug_interfaces.py`が`evidence/features.csv`の**datasheet節見出しの綴り**（`1-wire`/`单线`→swio、`2-wire`/`2线`→rvswd）と`index/pinout.csv`のSWDIO/SWCLK padから作る。**見出しがwire数を言わないseriesは`debug_if`を空にして推測しない**——V005/V006/V205/M030/H41x/V407/V467/X305/X315（gap 7のうちM103以外が該当。**確定にはRM debug章かWCH-Link manualの読取りが要り、それがこの依頼の残り**。両対応系V00X/M030の切替条件も同様）。V208はzh版のみの見出し=reference。V007(+M007)は見出しが1-wireだがpin表はSWDIO+SWCLK両方を持つ（V00X両対応の示唆。見出しの綴りを`wording`に保つ）。見方は[index/README](../index/README.ja.md)。<br>**WCH-Link manual（zh 2.8/en 2.7・WCH-commonにmirror済み）の注記が未記載11 seriesを全て解決する見込み**（2026-09-01に構造化変換で実在を確認。正式な証拠行はD18の新経路で採る——調査メモとしてここに残す）: **1線/2線の両対応と明記**＝M030・V205（と203CC）・H415/416/417・V002/004/005/006/007・M007・V407/467・X305/315（zh/en両版が同じ注記。zhだけCH587_586を追加で挙げる）。対応表のpad（V003=PD1のみ・V00x=PD1+PB3・M030=PA3/PA2・H41x=PB9/PB8・X03x=PC18/PC19・他=PA13/PA14）は**`index/pinout`と全series一致**、V003はSWCLK欄が「-」で1線のみの裏付け。<br>**残りも完全解決**（2026-09-01・D18）: 新経路の抽出器`pipeline/extract/manual/extract_debug_wiring.py`が`evidence/debug_wiring.csv`を新設（26行・全confirmed・両対応15——**新経路による初の新規evidence表**）。`index/debug_interfaces`は2証拠の突き合わせで**全27 seriesが確定**（swio 3・rvswd 11・**both 13**・confirmed 27）。**資料間齟齬2件を発見**: manualはV002/V004を両対応（SWCLK=PB3）と括るが、両者のpin表にSWCLKが無くDS見出しも1-wire——見出しを採りmanualの異議をbasisに記録（下の台帳にも） |
| R-31 | flash消去後の読み出し値（wch-protocols・優先度中） | ✅ **実装**（2026-09-06）。`flash_geometry.csv`に5列——RM原文のまま4列（`erased_read_word`/`half`/`byte_even`/`byte_odd`）＋EVT IAPの判定値`blank_check_word`。系統B（V20x/V307/V407/X315/H417）は4値とも明記、系統A（L103/M030/V006/V205/X035）はRMが`字读- 0xFF`とwordしか書かないので**残り3列は空**。zhを一次・M030だけen版（`basis`に`rm-en`）。V003/V103はzh/enとも記述が無く**空欄＋note**（他repoの実測を引用）。EVT側12 familyの判定値は自分で照合（H417は`Common/hardware.c:70`）。**追加**（2026-09-06、consumerのフィードバック）: CH32V103だけRMにもEVT IAPにも根拠が無く、**DBから消去後の値を引けない唯一のfamily**だった。`blank_check_word`を実測の引用で埋め（`basis`に`measured:ch32rv(docs/data-requests/measured/erased-read-2026-09-06.md, CH32V103R8T6)`）、RM側の間接的な裏付け——`FLASH_STATR.PGERR`が「内容が`0xFFFF`でない番地に書こうとすると立つ」＝消去後オール1の前提（CH32xRM.zh p272）——を`rm-pgerr(0xFFFF)`として**機械抽出**で足した。`erased_read_*`（RM原文の列）は空のまま——「RMが言っていないことは書かない」は変えない。幅の不揃い（系統A`0xFF` vs 系統B`0xe339e339`）は原文列なので当然で、**consumerが比較に使うのは正規化済みの`blank_check_word`**——その旨を`evidence/README`に明記 |
| R-32 | main flashの消去/書き込み**手順**の分類（ch32rv 0004・優先度中） | ✅ **実装**（2026-09-06）。新表`index/flash_program_method.csv`（12 family。`flash_geometry`は粒度の表、手順は語彙も出所も違うので別表）——`program_method`/`program_commit`/`erase_method`/`ctlr_bit_names`/`undocumented_note`。RMの**番号付き手順**（zh一次）とEVT driverの突き合わせで confirmed 11・conflict 1。**ch32rvの実機5 familyと一致**（V20x/V307=PgStart、V003/X035/L103=Buffered）。conflictは**H417**——RMは起動bitも`FTPG`と書くがdriverは`CR_PG_STRT`・`register_fields`は`PG_STRT` bit21（RM側の誤記と判断、両論を`basis`に）。**依頼に無かった発見2件**: ①未文書の`0x40022034`書き込みは**M030にも在る**（他10 familyには無く、XORはV103が`0x1000`・M030が`0x100`）、②依頼が挙げた齟齬「V307に`PG_STRT`が無い」は**事実でない**（V20xと同じbit21が在る）。`ctlr_bit_names`は`register_fields`の綴りで出す（RMは`FTPG`、EVT headerは`PAGE_PG`と同じbitを別名で呼ぶため）。**修正**（2026-09-06、consumerのフィードバック）: `program_method`がbuffered系を全部`32-bit buffer writes`と書いていたが、EVT driverの`FLASH_BufLoad`のシグネチャでは**幅が3通り**——32bit（V003/V006/V205/X035/L103）・**64bit（M030）**・**128bit（V103）**。幅より小さい単位で積むと**エラー無しで内容が壊れる**（ch32rvがV103で踏んだ実害そのもの。だから標準half-word＋未文書commitへ退避していた）。列`program_buffer_load_bits`を新設し、方式の文字列もfamily別の幅に直した。RMは幅を書かないので出所は`basis`に`evt-bufload(<N>bit)`。`check_tables`に「列と方式文字列が同じ幅を言うこと」を追加。**ついでに見つけた登録漏れ**: この表の生成器が`pipeline/publish/regenerate.py`の`--full`順序に載っておらず、原本が改版されても再生成されない状態だった（列は合うので`column_drift`にも掛からない）。順序に追加（`ctlr_bit_names`が`register_fields`を要るので`build_registers`の後）し、同じ抜けを機械で捕まえる`check_tables.regeneration_coverage`を新設。**H417のconflictの採用値を反転**（2026-09-06、ユーザー判断）: RMの手順8は起動bitも`FTPG`と書くが、これは手順4で立てた有効化bitと同じで自己矛盾している。driver（`CR_PG_STRT`）・`register_fields`（`PG_STRT` bit21）・同系統のV407/X315の3つが揃うので**RM側の誤記と判断**し、列にはdriverの読み（`fast page, direct writes (PAGE_PG, then PG_STRT)`）を置いてRMの読みを`basis`に`!rm:program_method(...)`で残す形に直した。それまでは「READMEにはRMの誤りと書きながら列にはRMの値を置く」というねじれがあった。V103の`fast_program_bytes`（判断が逆でRMを採用）と同じ扱いに揃えたことになる。`confidence`は`conflict`のままなので、fail-closedのconsumerの挙動は変わらない。旧状態: 受領・未着手（2026-09-06）。
| R-30 | option bytesの書き込みレイアウトと工場出荷値（ch32rv 0003・優先度中） | 🔶 **表2枚を新設**（2026-09-02、新経路のRM章抽出`pipeline/extract/rm/extract_option_bytes.py`）: [`index/option_bytes.csv`](../index/option_bytes.csv)（98行——family×バイトの配置・補数位置・書込方式。書込方式は編程手順が名指す制御bitで分類＝V003系`half-word (OBPG)`／L103・M030系`fast page, 32-bit buffer writes (FTPG)`、RMが自動反码を明記すれば`; complement auto-computed`）＋[`index/option_byte_fields.csv`](../index/option_byte_fields.csv)（106行——bit割当とRM記載の復位値）。依頼の表1に相当。**工場出荷値（依頼の表2）はRMが述べる粒度（バイト/bitの復位値）で提供**——生16バイト列の合成は導出なのでせず、新品実測との突き合わせはch32rv側の測定と依頼書どおり照合する。**WRPRの粒度も抽出済み**（2026-09-02追記）: `option_byte_fields`の`wrpr_bit_protects`列——WRPR群の説明文から「1bitが保護する範囲」（V003=1扇区1KB・V00X/X035=2扇区1KB・V205=4扇区2KB・FV2x/V407=1扇区4KB・L103=2扇区2KB・M030/V103=4KB・H417=DBMODE条件つき8K/4K）。**発見した資料側齟齬は台帳へ**（M030 en版のOB base 0x1FFFF800コピペ、X315のWRPR粒度zh/en差等）。残り: 実測ダンプとの照合（ch32rv側の測定待ち） |
| R-33 | 契約外で読んでいる表の公開面への整備（ArduinoCore-CH32・2026-09-30受領） | ✅ **公開**（2026-09-30。[public-surface](public-surface.ja.md)）。公開面を `index/` の下だけにし、`register_blocks`・`errata`・`operating_conditions` と前の安定表・目録の鍵表を `index/` へ写した。`pins`・`pin_functions`・`register_fields`・`remap_fields`・`timers` は index の既存の表で足りる（対応表は public-surface）。**同日 `index/routes.csv` に `controller` 列を追加**（core の依頼。`remap_fields.controller` を写しただけ・afio 4,831／extend 10・他の列は不変。足すだけなので VERSION は 1 のまま）。core へは連絡済み。**core の移行で出た2件（同日）**: (1) `pinout` の `port`/`gpio` を、機能名の pad に pin 表が route 空で書く GPIO 名（`OSC_IN` の `PD0`）からも埋めた——69 pad・96行、動いたのは `port`/`gpio` だけ。同じ型番の別 lead がその GPIO を持つ12 pad（100ピン封装）は埋めない。足すだけなので VERSION 1 のまま。(2) `registers.register` の EXTICR の綴りが family で3通りなのは**ヘッダの綴りのまま**なので揃えず、`index/README` に「k 番目の語は offset で引く」と書いた。**core は 2026-10-01 に移り終えた**（lock＝5339df5＋manifest sha256＋VERSION 1、生成物 byte 同一、X035 実機 exti 46 pass）。全 consumer が移ったので `paths.STABLE_EVIDENCE` と evidence/README の「安定」印を外した。**2026-10-01 に `index/columns.csv` を新設**（463列・38表の意味・書式・空欄の意味。`check_tables.column_dictionary` が全列を覆うこと・enum の値・integer/hex の形・never empty を実データで見る）。書いていて見つかった**データ側の疑問を2026-10-01に調べた**: (1) `clock_enables.bit` の V20x `BLE_CRC` `17:6` は**生成器の誤り**（EVT の `RCC_AHBPeriph_BLE_CRC`＝`0x30040` は bit 17・16・6 を一度に立てるマクロで範囲ではない）。連続でない mask は `bit` を空にして`mask` を正とするよう直した（`registers.bits` と同じ約束。動いたのはこの1行）。(2) `registers.access` の `R0`/`RWO`/`W0` は**抽出は正しく、資料の綴り**。ただし `access` は **zh 版 RM だけ**から取っていて en 版と照合していない（行の `confirmed` は bit 位置の一致）。zh/en 両版のある12 family・約1.4万 field で照合すると `access` の食い違いは105件（`RZ`/`RC` 18・`RW`/`RO` 10・`RW1Z`/`RW1` 8・`RW1`/`W1` 8・`RW`/`WO` 7 ほか。en 側の表読みの崩れ `RW t`・`I RW0 i (` 等を含む）。9件の内訳: zh/en が食い違う3件（H417 `VIO18_SR` zh `R0`/en `RO`、H417 `RMVF` zh `W0`/en `WO`、V205 `FWAKE_FLAG` zh `RWO`/en `RW0`）、両版同じ綴りで説明と合わない3件（L103 `FWAKE_FLAG` 両版 `RWO`＝説明は「写0清零」、V006 `CMP_KEY`/`POLL_KEY` 両版 `W0`＝鍵なので書込専用）、判断できない3件（V003/V103 SPI `OVR` 両版 `RWO`、V003 `HSRXEN` 両版 `W0`）。**対応はユーザー判断待ち**。(3) `timers.condition` の `;` は1行だけ（V20x TIM5 `CH32V20x_D8;CH32V20x_D8W`）で、`columns.csv` に `list(;)` と書いてある。**2026-12-22 に `\|` に揃えた**（1.0 の前。`packages.product_count` も `part_number_count` に改名）ことになり、読む consumer も居ないので据え置く |
| R-34 | 契約外で読んでいる表の公開面への整備（ch32rv・2026-09-30受領） | ✅ **公開**（2026-09-30）。`device_ids`・`option_bytes`・`option_byte_fields` を `index/` へ写した（列はそのまま）。**ch32rv は同日移り終えた**（ch32rv ed7a703: `db-gen` は `index/` の7表だけを列名で読み、`index/VERSION`≠1 で止まり、生成物に rev と表ごとの manifest sha256 を記録。DB は source 行以外不変・db-check 一致。`xtask` に `evidence/`・`catalog/` の参照が無いことをこちらでも確認） |
| R-35 | ESIG（flash 容量 `FLACAP`・UID `UNIID1..3`）と VREFINT の有効化・校正値（ArduinoCore-CH32・2026-10-01受領、同日正式依頼） | ✅ **実装**（2026-10-01）。(1) **新表 `index/esig.csv`**（`pipeline/extract/rm/extract_esig.py`。RM の電子署名の表を zh/en で読み 12 family×4行=48行すべて confirmed。FLACAP は 16 bit・KiB、UNIID1..3 は 32 bit×3。**M030 だけ 0x1FFFF3A0 起点**）を `index/` に写した。(2) `adc_internal` に**有効化ビットの4列**（`enable_register`/`enable_field`/`enable_bit`/`enable_confidence`。TSVREFE 8 family・X315 は VREFE・X035/V003/V006 は RM に無く空・V103 は en 版の表が読めず reference）。(3) V103 の vrefint 行（datasheet が min/max だけで落ちていた）と、**資料に無い M030 の `missing` 行**。(4) 工場校正値は「どの資料にも無い」と evidence/README に明記。列・行を足すだけなので VERSION は 1 のまま。調べて分かったこと: X035 ch15 の実機の症状は既知エラッタ `x035-adc-ch-i2c-unavailable`（批号倒数第5位が0）の可能性、V003 は資料どうし一致（1.2 V・IN8）で core の実測（約0.97 V 相当）と合わない→core が測定記録を送れば basis に異論として載せる。**core の実測（2026-10-01、lock ab30015）**: FLACAP は X035F8U6=62 KiB・V003F4U6=16 KiB で型番どおり（番地・単位の裏付け）。UID は両台とも `UNIID3=0xFFFFFFFF`（X035 `UNIID1=0xc6b0abcd`/`UNIID2=0x2ec6bc49`、V003 `0xc8e6abcd`/`0x32fcbe49`）——RM は「96 bit の一意な値」と書くが、この2系列は実質 64 bit に見える。同日 core が**9台・6系列の測定記録**を送った（ch32rv 0.13.2 `read 0x1ffff7e0+0x14`・WCH-LinkE）: FLACAP は7台とも型番どおり、`UNIID3` は V003/V006/X035/L103 で全1、V203 と V307 は**別チップで同じ `0xe339e339`**（V103 は `0x2500410f` の1台だけで判断保留）。**実測のエラッタ `esig-uniid3-not-unique` にした**（固有なのは下位64 bit の `UNIID1|UNIID2`）。`esig` の行は変えない（番地・幅は正しい）。**同日 VREFINT の測定記録**（pad を HIGH/LOW に駆動した直後の変換で内部源の実在を判定、VDD は LinkE 3.3 V 給電を仮定＝**直接は未測**）: V203/V006/V307 は公称どおり、X035C8T6 は通道3/7/11/15 が未接続の振る舞い＝エラッタ `x035-adc-ch-i2c-unavailable` の症状どおり、**V003（ch8≈0.89 V 相当）と L103（ch17≈0.78 V 相当）が公称 1.2 V と合わない**。資料の条件: L103 は T_S_vrefint「建议慢速采样 20 us」で、最長 239.5 周期でも ADCCLK 14 MHz なら約17 µs で届かない（サンプル不足の疑い）、V003 は T_S_vrefint 3〜500 1/f_ADC・VDD 2.7〜5.5 V で ch8 から逆算すると VDD≈4.45 V（5 V 系給電の疑い）。VDD の実測を頼んだ。**VDD 未測なので表は変えない**。併せて見つけた取りこぼし: V003 の `sample_time`（3〜500 1/f_ADC）が `adc_internal` に入っていない（読みの規則が `建议慢速采样` を前提にしている）→ **2026-10-01 に直した**（`T … S_vrefint` で当てる。V003 500 cycles・V20x/V307 17.1 us・V407 8 us・X315 3.6 us の5行が埋まり、他は不変）。**access の zh/en 照合も同日実装**（`register_fields` に `rm_access_confidence`/`rm_access_basis`、`index/registers` に `access_confidence`/`access_basis`。一致 6,090・食い違い 26・en で読めない 757。資料側の誤植16と食い違い26は下の台帳）。**L103 の追試**（ADCCLK 4〜1 MHz でサンプル 60〜240 µs）でも ch17=971 前後で変わらず、サンプル不足ではない。資料の手掛かり: V20x/H417 の RM の `ADC_CTLR1.BUFEN` の注「TKENABLE/TSVREFE を立てると buffer は開いて閉じられない。校正は TSVREFE を立てる前に buffer を閉じて行う」（L103 の RM の BUFEN にはこの注が無いが、同じ BUFEN・PGA を持つ）。校正の順序と PGA=x1 の確認、ch18（VDD/2）での VDD の切り分けを core に頼んだ。**この注は consumer が ADC を使う前提なのに表に無い**——evidence/README の adc_internal の節に載せた（2026-10-01）。**同日 core は `analogReadMilliVolts()` を出さないと決め（core のユーザー判断）、追試は打ち切り**。V003/L103 の食い違いは VDD を仮定した値なので異論として載せない（未決着のまま。VDD 実測か ch18 の値が来たら再開） |
| R-36 | 綴りで照合してよい列の明示（ArduinoCore-CH32・2026-10-01 相談） | ✅ **実装**（2026-10-01）。`index/columns.csv` に **`spelling` 列**（`fixed` 162＝repository が決める鍵・識別子・語彙で改名は VERSION を上げる／`as-printed` 96＝資料・EVT の綴りのまま改版で変わりうる／`prose` 67＝照合しない文／空 156＝値の列）。evidence/README の「列の種類」（資料の綴り・付与識別子・目録の鍵）を全列に広げたもの。`check_tables` が語彙と「空は値の列だけ」を見る。core の相談への答え: ADC/PWM の pin は `pinout.peripheral`/`role`（`ADC1`+`IN3`、`TIM2`+`CH2`/`CH2N`）が `fixed` なので新しい正規化列は作らない。`routes.selector`・`operating_conditions.symbol`・`clock_configs.domains` の `SYSCLK=` は `fixed`、`operating_conditions.condition`・`memory_map.region`・`clock_symbols.symbol` は `as-printed`。併せて `manifest.csv` の列も `columns.csv` に入れた。**ch32rv も同日対応**: `prose` の3列（`program_method` の buffer/direct writes、`program_commit` の先頭語 STRT/PG_STRT、`option_bytes.write_unit` の OBPG/FTPG）が想定の形で読めなければ db-gen が止まる（H417 の conflict 行は除く）。固定語の列は**止まったら依頼**——案は `program_mode=direct\|buffer`・`program_commit_bit=STRT\|PG_STRT`・`write_unit_kind=half-word\|fast-page` |
| R-37 | CH32X035 の option bytes USER の bit 3〜7（ch32rv・2026-10-02 相談） | ✅ **回答のみ・データ変更なし**。`option_byte_fields` に既にある——`[4:3] RST_MODE` default `11b`（00=RST 兼用、11=PA21/PC3/PB7 を GPIO）と `[7:5] Reserved` default `xxxb`（en `xxb`、未定）。ch32rv の db-gen が `bits` の範囲の行を読み飛ばしていたため見えていなかった。実測: WeAct CH32X035F8U6 の出荷時 USER=0x1f（Reserved=000）。**1台だけなので表には載せない**——複数個体で同じなら Reserved 行の basis に実測として載せる。ch32rv は同日 db-gen を直した（範囲の行も読み、default を数に。`xxxb` のような未定と、文で書かれた default＝V006 `RST_MODE` は reset でも今の値を残す）。X035 の Reserved は資料が決めないので書き換えない方針 |
| R-38 | CH32H417 の flash の書き方: flash_program_method の conflict と、DBMODE で変わる消去単位（ch32rv 0010・2026-10-20受領） | ✅ **実装**（2026-10-21）。(1) H417 の書き込み手順は RM の手順の文（手順8「FTPG で起動」）だけが異を唱え、driver の `CR_PG_STRT` と**RM自身のレジスタ表**（bit21 `PGSTRT`＝ページ書き込みの起動、bit17 Reserved で FTER 無し）が一致——`extract_flash_program_method.rm_register_commit` が表を zh/en で読み、confirmed に（`rm-register(...)`、異議は `!rm:program_method(...)` に残る。conflicts 208→207）。(2) `flash_geometry` に `flash_mode_bit`・`page_erase_bytes_dual`・`block_erase_bytes_dual` を新設。H417 は `FLASH_CFGR0.DBMODE[28]`・8192・65536。driver の @brief（`4KB or 8KB`）の大きいほうを RM のレジスタ表の DBMODE=1 の説明（`执行扇区（8KB）擦除`・BER 64KB）と突き合わせて置く（`rm-dbmode(...)`）。既存の `page_erase_bytes`/`block_erase_bytes` は bit=0 の値のまま。列の追加だけなので `VERSION` は据え置き |
| R-39 | H417 の 400 MHz のクロック・V208 の Ethernet・V20x の RNG の食い違い（ArduinoCore-CH32RV・2026-10-21受領） | ✅ **実装**（2026-10-21、3 commit）。(1) `clock_configs`: H417 の倍率 `RCC_PLLMUL16`（`PLLMULL` と綴りが違い取りこぼしていた）・`RCC_SYSPLL_GATE`・`RCC_SYSPLL_SEL=0`（その field だけを消して値を書かない形を `=0` で残す）、`fpre` 列（V3F の分周。H417/X315）。Flash の SCK は既存の `flash_sck_div` で回答。(2) `index/features` に、節見出しの無い機能を比較表の属性（最後のトークン）だけで付ける規則——V208 の ETHERNET ほか25行。(3) **V20x に RNG は無い**（RM の RNG の章は F20x/V30x/V31x に限る）。rcc.h に残る他 family の写しで、共有 RM の表と一致して confirmed になっていた。V20x/V103 の11行を `curated/clock-enables-absent.json` の判定で落とす。V208 の Ethernet のクロックは RCC ではなく `EXTEN_CTR.EXTEN_ETH_10M_EN` で、clock_enables に無いのが正しい |
| R-40 | CH32V407/V467 のクロック設定を EVT どおり再現できる表に（ArduinoCore-CH32RV・2026-10-27受領） | ✅ **実装**（2026-10-27）。`clock_configs` の V407 の `pll` に CFGR2 の `RCC_SYSPLLSRC_PLL`・`RCC_SYSPLLDIVn`（120MHz は DIV2、他は DIV1。下線の無い綴りを取りこぼしていた）、`flash_sck_div` に FLASH_CTLR の SCKMOD（1/2/2/2/4。RM が「FLASH アクセスクロック＝HCLK/n」と書く、H417/X315 の SCK_CFG と同じ意味）、新しい `flash_writes` 列に SCKMOD を変える前後の数値の書き込み（KEYR/MODEKEYR の鍵2組と `CTLR\|=0x00008080`）。`clock_symbols` に `FLASH_CTLR_SCKMOD`・`_Div1/2/4`。CPU が HCLK で動くことはクロックツリー図（「to HB bus/core/memory/DMA」）で確認し evidence/README に明記——480MHz 設定の HCLK 240MHz は比較表の上限 200MHz を超える |
| R-41 | CH32X315/X305 のクロック設定の補完と書く順序・CPU と SysTick の時計（ArduinoCore-CH32RV・2026-10-27受領） | ✅ **実装**（2026-10-27）。`clock_configs` の `pll` に X315 の USBHS/USBSS PLL の源と基準（CFGR2）・`RCC_PLLDIV2`・`RCC_PLLGATE=0`・`RCC_PLLHS_SRC_*` を EVT の書き込み順で（H417/V407 の USBHS PLL の記号も入った）。`記号=0` を bit の重なりで判定するよう直した（H417 480M の `RCC_SYSPLL_SEL=0` は誤りだった）。CPU は CoreCLK・HCLK は FPRE の後（クロックツリー図）、SysTick は図と STK 表で食い違う、を evidence/README に。**書く順序はユーザーの判断で `clock_init` に持つことにした**——各クロック設定の関数の手順を EVT の順の転記として（103→1,649行、step は関数ごとに 0 から、`function` は `clock_configs.config` と結合）。併せて OR で組んだ値（`A \| B`）を解決するように（V205 の SystemInit に落ちていた `FLASH->ACTLR` の2手順が戻った）、`&= ~X` の value を残すビット（`~X`）に揃えた（表の約束どおり） |
| R-42 | register_blocks の周辺の漏れと幻の行・V208 の BLE（ArduinoCore-CH32RV・2026-10-27受領） | ✅ **実装**（2026-10-27）。`extract_registers.py` が device header の外も読む: 周辺ヘッダの pointer（X035/V205/H417 の PIOC）・`core_riscv.h`（全 family の PFIC・SysTick、H417 の HSEM・IPC・SysTick0/1）・番地マクロだけの header（V103 `ch32v10x_usb.h` → block `USBFS`。RM の絶対アドレス表と名前・番地で confirmed）。配列の番号は 0 始まりも照合（`HSEM_RX0`）。header にあっても無い block は `curated/register-blocks-absent.json`（V103 の F103 大容量品の写し 27 個——DAC の章は『CH32F103 に適用』・V307 ADC3）。`index/features` に BLE（`attribute_tags`）。回答のみ: V205 `LVDS` は RM・datasheet に章が無く EVT にも例・ドライバが無い（block 図の TXP/TXN/RXP/RXN・割り込み・EXTI23 だけ）。V20x `OSC` は RCC 章 Table 3-2 の HSE/LSI 発振の校正（RM は V208 適用）。CMP・TKey は features で引ける |

### R-33 契約外で読んでいる表の公開面への整備（2026-09-30 受領）

arduinocore-ch32-3c から（dev-wch-3e 経由のユーザー方針に沿った依頼）。公開面の設計はユーザーが未決なので、
ここでは**受けた内容だけ**を記録する。公開面が決まったら core が読み先を移し、`TABLE_DIRS` の写しを消し、lock の範囲を揃える。

**generate.py が契約外で読む表**（表・列・用途）

1. `evidence/pins` — `part_number, pad, kind`。part ごとの pad 一覧（port 幅・pad の種類）
2. `evidence/pin_functions` — `part_number, pad, signal, route`。UART/I2C/SPI/TIM/ADC の pad と route（`CH32_<inst>_ROUTES`・`Serial` の既定 USART・A<n>・PWM）、route 空／`alias` の行で「機能名で呼ばれる pad → port 名」（H41x の空 route、M007/M103 の `alias`）。core の3箇所で読む中心の表
3. `evidence/register_blocks` — `family, block, type, base_address`。ADC instance の base（X305/X315 の複数 ADC）
4. `evidence/register_fields` — `family, register, field, kind, bits`。`ADC_CTLR3.CLK_DIV` の有無 → `CH32_ADC_CLK_CTLR3`（X035/X033）、regcheck の `AFIO_EXTICRn.EXTIk` の `bits`（F1系 4bit×4本／X035 2bit×16本）
5. `evidence/remap_fields` — `series, selector, controller, bits`（`REG:bit;REG:bit`）。`CH32_SERIALn_REMAP_MASK/VAL`、regcheck の AFIO 照合
6. `evidence/operating_conditions` — `series, symbol, condition, typ, max, unit`。HSI/LSI の `typ`（V203 の3行の丸め）、`f_ADC` の `max` → `CH32_ADC_MAX_HZ`
7. `evidence/errata` — `id`。variant/boards が参照する errata id の存在確認
8. `evidence/clock_prescalers` — `family, field, divider, value`。HPRE の符号化（linear／2^n）、ADCPRE 行の有無（無い＝X035 → `CH32_ADC_CLK_CTLR3`）。**`clock_*` は契約内（安定印）**——core は念のため挙げている

**bench regcheck.py**: 契約外は `evidence/remap_fields`・`evidence/timers`（`family, timer, counter_width_bits`）・`evidence/register_fields`。
契約内だが path 決め打ち: `index/register_map`・`index/routes`・`evidence/clock_enables`・`index/pinout`・`catalog/families`。

**core が挙げた論点（ユーザー判断）**

- 置き場: core の `TABLE_DIRS` と regcheck の full path が2箇所にある。`pipeline/common/paths.py` 相当を consumer が使える形（Python module か manifest）で。timers を generator は index、regcheck は evidence から読んでいる（evidence 側は channels/complementary が消えた）
- lock: `vendor/ch32-device-data.lock.toml` は generator の表だけ収録（regcheck 分は未収録）。`index/manifest.csv` の sha256 1つで pin する形にしたい。fetch_tools は `commit = "..."` を regex で読む
- confidence: core も regcheck も `conflict` 行を無視（pin_functions 12・register_fields 38・pinout 12・register_map 12・timers 1・routes 1）。V103 PB4/PB5 TIM3 は evidence remap-1（conflict）対 index remap-2（RM 正）。「index を正とし conflict を除く」でよいか
- 列の書き方: `remap_fields.bits` の `REG:bit;REG:bit`、`register_fields.bits` の `hi:lo`、`families.series`／`operating_conditions.series` の `;` リスト、`pinout.pad` の装飾、`route` の6値（main/default/remap-N/af-N/alias/空）、空欄の意味。`meta/columns.csv` 等に
- family 名: `CH32V006`（V002/4/5/7/M007 を含む）・`CH32V20x` が core の `FAMILY` と ch32rv の `--chip` に出る。1.0.0 を出す前に一緒に凍結する（ch32rv 側の決定と同じ）ことの確認
- schema の版: CSV 表に machine-readable な schema／版が無い（`schemas/` は PDF 構造化のみ）

### R-34 ch32rv が契約外で読んでいる表の公開面への整備（2026-09-30 受領）

ch32rv-df から。ch32rv は `cargo xtask db-gen` で DB を作って `crates/target/generated/*.csv` に commit しているので、
公開面ができるまでは今の生成のまま（build は device-data を読まない）。公開面から読んでいるのは `index/parts`・
`evidence/flash_geometry`・`evidence/flash_program_method`（安定）・`index/debug_interfaces`（2026-09-30 に `evidence/debug_wiring` から移した。ch32rv d6ea3e3）。

**契約外で読んでいて、公開の表が無いもの**

1. `evidence/device_ids` — `part_number, device_id, id_addr, dont_care_bits`。attach で読む chip id（DMI 0x7F／id_addr、rev bits [7:4] を落とす）→ SKU・family。`target info`、`--chip` の照合、flash の family 決定、OEP probe の target 判定。masked device_id が part 間で重なると ch32rv は生成を止める
2. `evidence/option_bytes` — `family`、`offset`=0x00 の行の `address`（塊の先頭＝RDPR の番地）、`write_unit`（half-word の OBPG／fast page の FTPG）。`target option`／`target protect`。`index/register_map` の OB に番地はあるが書き方が無い
3. `evidence/option_byte_fields` — `family`、`byte`=USER の行の `bits, field, default`。`target option get/set`

**あわせて届いた食い違い報告**: V002/V004 は `index/debug_interfaces` で `swio`、`evidence/debug_wiring` で SWCLK=PB3（dual）。
これは R-29 のときに決めてある（`index/README` の `debug_interfaces.csv` 節: 見出しと pin 表が 1線なので見出しを採り、
説明書の異論は `basis` の `!WCH-LinkUserManual.PDF(...)` に残す。証拠は資料どおりに残す）。ch32rv の 1線の扱いと同じ。
覆すなら実機で PB3 の SWCLK を確かめる必要がある（未測）

### 2026-09-06 セル内下付き復元を converter へ（1.7.1）／凍結台帳のドリフト解消

- **converter 1.7.1**: 表セルの下付き復元を exporter から converter へ移した。詳細と
  踏んだ落とし穴（壊れた分割が下付きの境界という情報を持っていて、繋いだだけだと
  `operating_conditions` の `I_DD` 系1,207行が消える）は
  [markdown-qa-log](markdown-qa-log.ja.md) の該当節と `pipeline/README` 7. に。
  検証: parity 68/68 clean・assets差分なし・凍結CSV 6/6 byte一致・
  `operating_conditions`/`option_bytes`/`debug_wiring` はいずれも byte 一致に復帰。

- ✅ **凍結台帳（`pipeline/baseline/tables.csv`）のドリフト27件を解消**（2026-09-06）。
  **原因は台帳を読むコードが1本も無かったこと。** 台帳は「解凍は明示的な行為として
  台帳を書き直す」という約束（`pipeline/README`）のスナップショットだが、守り忘れても
  何も落ちないので、09-01〜09-04の6 commitで**55表のうち27表**が黙ってずれていた
  （最大の塊は`01dab2c`＝CH32X315系の資料更新13表、次が`9f7e12c`8表。どのcommitも
  台帳を触っていない）。**腐り検出器そのものが腐っていた**。

  **確かめ方はコミットメッセージではなく再現性**にした——27表それぞれについて現行の
  生成器を`--out`でスクラッチに走らせ、正本と byte 比較。**27/27 が byte 一致**
  （`build_clock`3表・`build_tables`8表・`build_pins`/`build_remap`/`build_registers`/
  `build_dma_requests`/`build_memory_map`/`build_evt_examples`/`build_eval_boards`/
  `build_link_firmware`/`build_sources`/frozen batch・新経路の`operating_conditions`・
  `build_index`の8表）。つまり**正本はどれも正しく、台帳だけが5日古かった**。確定して
  から`--record`で書き直した。

  **根の対処**: `tools/check_baseline.py` を新設し、CI（`check.yml`）と
  `regenerate.py`のchecks段に入れた。正本が動いたのに台帳が動いていなければ落ちる。
  **カバレッジも見る**——凍結後に新設した5表（`option_bytes`・`option_byte_fields`・
  `debug_wiring`・`device_ids`・`device_id_addresses`）は**台帳に載っておらず腐り検出が
  掛かっていなかった**ので、再現性を確認（5/5 byte一致）して台帳に追加。台帳は
  55表→**60表**、正本の全数と一致。確かめた後の書き直しは
  `uv run tools/check_baseline.py --record` の1コマンド——直すのが面倒だと守られないので、
  検査と一緒に用意した。

### 2026-09-06 「HTMLに近い層で見た目だけ整えていないか」の全面確認（converter 1.8.0 / 1.9.0）

exporterが掛けている文字の修復を全部数え、**bundleの実物が壊れたままのもの**を洗い出した
（内訳と判断は [markdown-qa-log](markdown-qa-log.ja.md) の該当節、実装は `pipeline/README` 8.）。

- **根へ移した4つ**: 私用領域コードポイント9,291個（65文書）・重ね描きの畳み込み143件・
  行の中の下付き/上付き805行（`2^20`が`220`＝**値が違う**）・表題の全文化27件
  （exporterと`extract_low_power`の**二重実装**を解消）。exporterとparityから
  `pua_normalize`/`_undouble`/`reattach_line_subscripts`/`caption_full`呼び出しを削除。
  ページ跨ぎ結合表へ全文キーを載せ替える特例も消えた（忘れるとparityで検出できない
  バグの型だった）。
- **検証**: 凍結tool **23出力すべて byte 一致**（batch 6・tables 8・pins 2・remap 2・
  dma 1・registers 4）、新経路CSV 4本 byte 一致、`operating_conditions` 2,796行 byte 一致、
  Markdown parity 68/68 clean、assets 差分なし、`check_baseline` 60表一致。
- **残っていた4つも1.9.0で根へ**（`strip_straddling_dupes` 4,457 /
  `strip_boundary_dupes` 2,337 / `clean_reset_column` 2,200 /
  `split_line_merges` 294＝9,288箇所）。再挑戦の条件どおり、まず**ページ単位で成立
  するか**を確かめた——4つとも1ページで完結し、`clean_reset_column`だけは
  ヘッダ行が要るので継続断片では何もしない（安全側）。**順序**も効く: 境界の二重取り
  落としは下付き復元の後（先に落とすとグリフ読み順の照合が外れて復元が黙って死ぬ）。
  `split_line_merges`は**行を消さず**、左に繋いで右に`merged_into`を付ける
  （`reading_order`とidの対応、および「版面が二つに割っていた事実」を保つ）。
  exporterとparityから`split_line_merges`呼び出しを削除、セル系3つは
  ページ跨ぎ結合表用に残す。**検証**: 凍結tool 23出力すべて byte 一致・
  新経路CSV 4本 byte 一致・parity 68/68 clean・assets 差分なし・検査5本通過。

  総括すると、exporterに残る文字の修復は**0**になった（残っているのは
  `escape_body`・`cell_html`・見出し降格・`<br>`の畳み方など**描画の判断**だけ）。

### 2026-09-06〜07 検証ラウンド1窓目（未走査8文書）／converter 1.9.1

`Workflow`で1文書1エージェント・78ページを突合。**指摘51件**（high 6・medium 13・low 24・
原本側8）、誤検出0。**根で直した3件**——(a) `reading_order`が2カラム分割を打ち消していた
（**全datasheetの1ページ目**。前回の全面見直しを生き延びていた）、(b) 列境界のグリフが
右列の行頭に二重取り（2カラム16ページ全部）、(c) `clean_reset_column`が語彙外の1〜2字を
無条件に消してQingKeの`W1`/`R0`が消滅（access列の空セル509個・30文書。白名簿の漏れが
黙った削除になる形をやめ、小文字のLatinだけ落とすようにした）。詳細と、セル格子family
として残した high 3件は [markdown-qa-log](markdown-qa-log.ja.md)。
**検証**: 凍結tool 23出力・非PDF 12出力・新経路CSV 4本すべて byte 一致、parity 68/68 clean、
検査5本通過。**残り48文書**（未走査11＋走査済み未検証37）は1窓8文書で継続。

### 2026-09-07 検証ラウンド2窓目（16文書）／converter 1.9.2

未走査11文書＋RM 5本・141ページ。**指摘62件**（high 8・medium 24・low 25・原本側5）。
**根で直した2件**——(a) 括弧付きの指数`2^(G+2)`が`2(G+2)`に潰れて**掛け算に読めていた**
（QingKe V3/V4/V5のzh/en 6箇所。ゲートが3段階とも括弧を通していなかった）、
(b) `clean_reset_column`が`…`（行が続く印）を残骸として消していた（1窓目の`W1`/`R0`と
同じ規則の別の穴）。**復元不能と判明**: WCH-Link 表四/表五の✓/✗は文字層に存在しない
（図形描画）。**検証**: 凍結tool 23出力・非PDF 12出力・新経路CSV 4本 byte 一致、
parity 68/68 clean、検査5本通過。

**最大の残存 family が確定**: pdfplumberのセル格子（2窓で7件・high 6）。
「glyphは在るのにセルに入っていない／別のセルに入っている」で、`R32_USART3_GPR`の名称や
位（bit）列が消え、`CH32V003RM.zh` p7では**フィールドが誤ったbit位置**に出る。
詳細と再挑戦の条件は [markdown-qa-log](markdown-qa-log.ja.md)。**残り32文書**。

### 2026-09-06〜07 PDF↔Markdown検証ラウンド **68/68文書 完了**（converter 1.9.4）

4窓・**634ページ**・**指摘390件**（high 46・medium 164・low 145＋原本側35）。
**根に直したのは8件**（詳細と family 別の集計は [markdown-qa-log](markdown-qa-log.ja.md)）。
うち**値が変わっていたもの**: 括弧付き指数`2^(G+2)`の潰れ、`clean_reset_column`による
`W1`/`R0`・`…`・`ac`の削除（access列の空セル509個・30文書）、2カラム未分割による
存在しない文の生成。**検証**: 凍結tool 23出力・非PDF 12出力・新経路CSV 4本 byte 一致、
parity 68/68 clean、検査5本通過。正本CSVは1バイトも動いていない。

**2つの教訓を記録した**——(a) `clean_reset_column`は「白名簿に無い短い文字列を消す」設計から
**3回**同じ事故を出したので、次は「消す」から「印を付けて残す」へ反転させる。
(b) 1.9.3で入れた事故（右カラムが語の途中で切れる）は**parity 68/68 cleanのまま**だった
——機械検査は取り違えを見つけられないという実例。

🔶 **セル格子 family（49件・high 13）に着手**。**入れ先が一意に決まる型**——「表領域の
外に落ちた最外列」——を converter 1.10.0 で取り込んだ（`recover_outer_column`）。
`位`列（`[31:15]`/`14`）や`复位值`/`Reset value`列が**Markdownのどこにも出ていなかった**
のを復元。約40表・16文書。素朴な条件では1,000表超が当たり大半が図の散乱ラベルだったので、
4条件（本物の罫線表・1列ぶんの幅・縁に接する・全行帯に中身）で49表に絞った。
検証: parity 68/68 clean・新経路CSV 4本 byte 一致・凍結batch 6/6 byte 一致。
**残した型**（入れ先が一意でない）: rowspanの誤りによる列ずれ・幽霊列・`△`の隣セル誤挿入・
**bit番号行が外れてフィールドが誤ったbit位置に出る**（V003RM.en p7。この family で最も
深刻だが`apply_bitfield`が絡む。次はここ）。詳細は [markdown-qa-log](markdown-qa-log.ja.md)。

### 2026-09-07 HIGH 46件の再突合と、そこから直した5件（converter 1.10.0〜1.10.2）

**まず再突合した**——検証4窓の high 46件を1.10.0の出力に対して再判定（33文書・46ページ）。
**18件はすでに解消**していた（読み順6・列の空3・セル内改行2・指数2・切れ端1・列ずれ2・
他2）。私が「family で最も深刻」と書いた `CH32V003RM.zh` p7 の bit 位置誤りもその中に
あり、**古い報告のまま着手すれば正しい出力を壊していた**。修正が別の指摘を巻き込んで
解消するのが18/46で起きるので、**再突合は毎ラウンド挟む工程**にする。

**直した5件**（詳細は [markdown-qa-log](markdown-qa-log.ja.md)、実装は `pipeline/README` 13〜17）:
最外列が表領域の外（約40表・16文書）・数式が走査線277枚に割れて消える（2文書）・
下付きの離脱（419件中338件）・幽霊行と幽霊列（候補18件。**1つの根が3つの症状**）・
rowspanのページ跨ぎ（3件）。
**検証**: 凍結tool 23出力・新経路CSV 4本 byte 一致（`operating_conditions` 2,796行含む）・
parity 68/68 clean・検査5本通過。正本CSVは1バイトも動いていない。

**⛔ 見送った4件**（測定結果と再挑戦条件をQAログに記録）: セル境界の大量二重取り
（4段階絞っても分離不能。797件の主体は**すでに下流で正しく出力**されている）・
見出しの昇格（サイズ4%差では分離不能、**PDFアウトラインでも救えないと確認**）・
`△`の隣セル誤挿入（組み直しでも直らないと確定）・WCH-Linkの✓✗（文字層に無い）。

**測定してから実装する**のが一貫して効いた——素朴な条件のままなら3つの型すべてで本物の
データを壊していた（最外列 1,000超→49で実装、二重取り 2,230→797で見送り、
見出し 1,115→426で見送り）。`clean_reset_column`が3回同じ事故を起こしたのは、この測定を
経ずに「語彙に無いものは消す」を入れたため。

### 2026-09-08 残り26件の再突合と、そこから直した3件（converter 1.11.0）

**再突合の結果**: 26件（21文書）を1.10.2の出力に対して再判定——`resolved` 5・
`partly_fixed` 6・`still_present` 15。判定前に機械で確認できた4件（V003DS0.en p20の
`VHSEH(1)`、V205DS0.en p64とL103DS0.zh p49の数式PNG、H417DS0.en p104の7列）は
エージェントの判定と**一致**した。

**副産物が本題になった**——`new_defect` 8件のうち**5件が前ラウンドの修復の副作用**で、
うち1件は**値の捏造**だった（`CH32M030DS2.zh` p3で`PA8`の`ADC_IN7/MCO/…`と`SPI_MOSI_3`が
引脚25 `ISP1`の行に被さった）。`extend_boundary_spans`が「境界の空セル＋直上が境界で
終わる」を箱の切断の署名として扱っていたが、**次ページの行が正当にその列だけ空**な場合と
見分けが付かない。全corpus実測: 発火11,015件のうち**1,185件が中身のある行に発火**。

**直した3件**（詳細は [markdown-qa-log](markdown-qa-log.ja.md)）:

| 直したもの | 母数 | 効果 |
|---|---:|---|
| 実データ行への吸い上げを止める | 1,185件 | 値の捏造が止まる |
| 空になった境界行をグリッドから消す | 2,283件 | 幽霊`<tr>`とrowspanのずれ（`VIL`が7→6等） |
| 一覧セルの括弧前の空白を無視 | 24セル | `ADTM3*GPTMCRC…`が1行1項目に戻る |
| グリッドから抜けた列を埋める（1.11.0） | 1表 | `WCH-LinkUserManual.zh` p4の行見出し14件 |

**検算**: タグを外した本文で旧出力と比較して**11,695ファイル中1ファイルだけ差があり、
欠けた語0・増えた語0**。その1件も改善（`ADC1`行がヘッダに吸収されていたのが分かれた）。

**手順の教訓**: parityは`.cache/structured-markdown`と照合するので、**export側を直したら
markdownを書き直してからparityを見る**。順序を守らないと自分の修復を欠陥と読む（今回
`CH32FV2x_V3xRM.en` p166で2件の誤検出が出た）。

### 2026-09-08 最外列の取り込みを緩めて408セルを回収（converter 1.12.0）

`CH32L103RM.en` p13の3つの指摘（`Bit`列が空・幽霊列・`[31:21]`の欠落）が**1つの根**
だった。`recover_outer_column`（1.10.0）が拾うべき形なのに、**縁との隙間8.4ptが閾値8.0ptを
0.4pt超えて**落ちていた。隙間は「列幅−文字幅」で決まるので閾値として筋が悪い。

3つ緩めた（測定つき。詳細は [markdown-qa-log](markdown-qa-log.ja.md)、実装は
`pipeline/README` 21〜22）:

| 緩めたもの | 増える | 質 |
|---|---:|---|
| 隙間の上限 → 縁までの全幅が1列ぶん | 41 | 全部本物。図の断片（隙間219pt）は落ちる |
| 3行以上 → 2行以上 | 64 | 全部`Bit`/`Resetvalue`/`复位值`/`位`/レジスタ名 |
| 片側でreturn → 左右の両方 | 13表 | `Bit`と`Reset value`が両方外に出ていた表 |

**合計94表・408セル**（既存49表と合わせて143表）。これらは行の中心が表bbox内なので
`reading_order`からも外れ、`CH32V003RM.en` p132では`Reset value 0xFFFF`が表の外に
`Reset`/`value`/`0xFFF`/`F`と**値を分断された本文**として落ちていた。

取り込んだ列の綴りは**視覚行の切れ目に`\n`を入れて`cell_html`へ渡す**——`Reset`/`value`は
空白で繋ぎ`0xFFF`/`F`は繋がない判定を既に持っている。語間の空白は隙間から復元（35セル、
全部`Reset value`型の見出し、閾値0.25〜0.50で結果が同じ）。

**同じ周に入れた残り2件**: 角セルの二重出力（74件・26文書。`H417DS0.en` p3で`QEU6`〜
`REU6`が2列ずれていた分）と、ページ跨ぎ結合の幽霊列（1.12.0で再測して47表→colspanが
保たれる14表だけ寄せる。`L103RM.en` p13・`V407RM.en` p402・`X315RM.en` p155は
**最外列の回収で対象外になった**＝幽霊列の指摘の一部は最外列の欠落が原因だった）。

**検算**（詳細は [markdown-qa-log](markdown-qa-log.ja.md)）: 文書単位の非空白文字で
**失われた文字387＝74件の重複除去と一致**・増えた1,634、空の`<tr>`は2,314→**29**
（残りは全て旧出力にも在った）、正規CSV 60本 byte一致、**parity 68/68 clean**。

**次周へ**: 継続断片に欠けた最外列を結合表の列境界で拾う（**174件・36文書**。
`CH32xRM.zh` p180の`R32_USART3_GPR`を含む）。出力に174セルを新規追加する変更なので、
6つの修正が乗った今回の周とは分ける。**再突合を先に挟む**——今回の修正で解消した分を
確認せずに古い報告へ着手すると正しい出力を壊す。表が**前のページへ移る**型
（`L103RM.en`のp270→p269）も先に伝える。

### ⚠ `dma_requests` が新版で割れた——`fold_boundary_spills` が届かない（2026-09-08）

CH32X315 en v1.2 の取り込みで`evidence/dma_requests.csv`が 650 → 654 行になった。
**セル値の折り返しの間にページ境界が来た**ため:

```
p119 最終行  ['USART1','','','', 'USART1_T', 'USART1_R', '', '']
p120 先頭行  ['',      '','','', 'X_0',      'X_0',      '', '']
```

`ch4 USART1_TX_0`（confirmed）が **`USART1_T` ＋ `USART1_TX_0` ＋ `X_0`（すべて
reference に降格）** に割れた。`ch5 USART1_RX_0` も同様。

`build_dma_requests`（凍結）は**同一ページ内の折り返しは繋げている**（同じp120の
`USART2_T`⏎`X_1`は正しい`USART2_TX_1`になる）。繋げないのは**ページ境界を跨いだとき
だけ**で、これは人向け経路の`fold_boundary_spills`が畳む形そのもの。凍結toolは
ページ単位の`extracted_rows`を読むので届かない（`extracted_rows`は触らない約束）。

**これは凍結tool退役の優先順位を決める材料**——`dma_requests`は「新経路の機構が既に
解ける欠陥を、凍結toolが解けないまま抱えている」最初の表になった。D18の受入条件
（凍結出力とbyte一致→切替→凍結tool削除）を次に通す候補。

台帳は**この4行を含めて再記録した**（コミットする内容と一致させる必要がある）。
黙って凍結したわけではない——ここに記録して、移行で直す。

### ✅ CH32X035DS0.zh V2.3 の取り込み——撤退したが同日に再突入して完了（2026-09-09）

V2.3 は出力電圧特性を**ポート群ごと**に分けた（`VOH（PA0-PA23）` は 30/50mA、`（PB0-PB21）` は
6/10mA、`（PC0-PC7…）` は 8/16mA。**PA が 50mA を引ける**という新しい事実）。ところがポート群が
記号セルの中にあるため `norm_symbol` が `VOH_(PA0-PA23)` を返し、凍結 `build_operating.keep_row` の
白名簿 `KEEP`（`V_` の形しか通さない）が**新しい12行を全部落とす**。その結果 en（まだ V2.2）の4行が
相手を失い、2件が reference へ、2件が **偽の conflict** になる（`2.8`/`0.3` の出所は p32 の別表
「静态输出高电平」で一般I/Oではない）。取り込むと正本に偽の食い違いが入り、新しい規格は1行も
入らない——**撤退**し、正本4表・manifest・bundle を控えから戻した（作業ツリーは HEAD と同一・検査4本通過）。

**再突入の条件**: `operating_conditions` がポート群の次元を持てるようになったら取り込む（記号から
`condition` へ移す、または列を足す）。行の組み立ては凍結 `tools/build_operating.py`（656行）の
`read_edition` の中で、新経路はそれをライブラリとして呼ぶだけなので割り込めなかった。

**その移植は同日に済んだ**（退役の第8号。`pipeline/extract/datasheet/operating_rows.py`。基礎行1,588行と
正本2,797行がともに byte 一致）。そのうえで再突入を**3つに分解して測った**:

1. **ピン群を記号から条件へ** ✅ 済み（`split_pin_group`）。`P`＋英字＋数字で始まる括弧に絞った——括弧つき
   記号は全corpus 399件・31種類で**ピン群は0件**（他は`t_SU(LSI)`等の下付き修飾）。出力は byte 不変。
2. **新しい表に到達できない** ✅ 済み（`TABLE_CAPTION`）。`read_edition` は「見出し語のページ＋続き1ページ」しか
   読まず、V2.3 で見出し語が p26→p25 に動いて表3-14（p27）が窓の外に出た。**ページ規則を緩める案は測って捨てた**:
   現行の生の行数 3,309 に対し、見出し語に表の題を足すと 3,932（+19%）だが**正本から34行が消える**
   （版で非対称に増えて zh/en の対応が崩れる。行が続く限り 5,561（+68%）・列が同じ限り 5,999（+81%）はもっと大きい）。
   採ったのは**表題でその表だけを読む**形——bundle は表ごとに表題を持つ（`bundle_pages.captioned_tables`）ので
   ページの隣接に依らない。増えるのは出力電圧の記号だけ **67行**で、消える行は無い。全corpusに出力電圧特性の表は48あり
   **31表がページ規則では届いていなかった**（`CH32V103DS0` は zh だけ届いて en が届かない非対称もこれで解消）。
3. **基礎行は en 主導** ✅ 済み（en を待たずに済む形にした）。正本2,797行で **zh のみを根拠にする行は 0** だった
   （en のみ181・両方2,616）。**ピン群を持つ zh 余りに限って** `reference` で出す経路を足した——群がある＝
   「en が一般名で言っている同じ規格の適用範囲を分けた版」なので en の英語名を借りるのが正しい。群の無い zh 余りは
   別の表の別の事実であることが多く（`CH32X035DS0.zh` p32 の `静态输出高电平`）、記号だけで英語名を借りると
   **名前を偽る**ので出さない。V2.2 時点で群を持つ zh 余りは **0行**——この経路は「ポート群で分けた資料」だけで働く。
   併せて**対応付けを二段**にし（値の一致する対を先に全部取る）、**conflict の相手を「群が揃い条件の有無も揃う」ものに絞った**。

**取り込み結果**（`--accept-sources`）: `operating_conditions` **2,864 → 2,876 行**（X035 は 98 → 110）、
`index/conflicts.csv` 197 → 198、confidence は confirmed 2,638 / ref 210 / conflict 28。**鍵ごと消えた行 0**・
データ列の **CJK 0**・値まで同じで信頼度が違う組 **0**・**偽の conflict 0**。入った12行は原文と1セルずつ照合済み
（PA と PB は sink が同じ 50/100mA で source だけ 30/50 対 6/10mA という資料どおりの非対称も保っている）。
同時に動いた既存**11行は全部 `CH32X033;CH32X035`**（更新した文書そのもの。他の文書は1行も動いていない）で、
全部原文で裁定した——一般I/Oの `V_OH`/`V_OL` 4行が confirmed → `reference` になるのは正しい
（zh V2.3 が一般I/O行をポート群ごとの行に置き換えたので en V2.2 の一般I/O行が裏を失った）、X035 `I_DD`（zh 560µA 対 en 290/480µA）は**資料の本物の食い違い**で
conflict が正しい、`V_DD Performance may be reduced` は conflict → confirmed の改善、
**`V_DD Recommended not less than 2.5V` の conflict は残る1件の誤り**で、原因は照合ではなく**到達**だった——
正しい相手は zh p.34 `表3-26 OPA运放特性`／p.35 `表3-27 CMP电压比较器特性` の `建议不低于2.5V 2/5/5.5` で
en 行と完全一致するのに、**その2ページが窓の外**（X035 で読めている zh は 9・23–27・32・33、en は 10・26–29・36・37）。
相手を失った en 行が p.32 ADC 表の `额定性能`（3.0/5/5.3）を取って偽の conflict になった。
**直し方は出力電圧と同じで、OPA/CMP の表題を `TABLE_CAPTION` に足す**（同じ穴で `V_CM`・`V_IOFFSET` 2行も
en 単独の reference）——**同日に別commitで直し、confirmed に上がった**（穴は5つあって正本は 2,876 → 3,140 行。
[markdown-qa-log](markdown-qa-log.ja.md) の「OPA/CMP の特性表が読めていなかった」）、`I_DD Standby/Stop` 4行は V2.3 の表番号振り直しで zh 側の裏が
取れなくなり confirmed → reference（同じ表の Run/Sleep 行は confirmed のまま）。
**入れなかったガード**: 「conflict は min/typ/max のどれかが一致すること」を足すと 22件中3件が reference に落ちるが、
その3件に上の X035 `I_DD`（本物）と `CH32V203DS0` の `g_m`（17 対 25.3。本物）が入る——**本物を隠すので入れない**。
台帳は動いた4表を中身を見たうえで再記録した。詳細は[markdown-qa-log](markdown-qa-log.ja.md)。

**4点とも入れた**（同日。「en 版を待つ」は選べないとのユーザー判断）。(1) ピン群を条件へ、
(2) 表を**表題で**選ぶ（`bundle_pages.captioned_tables`。ページ規則を緩める案は正本から34行を
消したので捨てた）、(3) 対応付けを二段に（先に一致・後で食い違い）、(4) 食い違いの相手を群と
条件の有無で絞り、**ピン群つきの zh 余りを reference で出す**。

現行原本（V2.2）での正本: **2,797 → 2,864 行**（増えるのは出力電圧の記号だけ67行）、
**消えた行 0**・**CJK 0**・conflict **36 → 27**、信頼度が動いたのは15行（6件 reference→confirmed、
8件 conflict→reference＝偽の食い違い、1件 conflict→confirmed）。全corpusの出力電圧特性48表のうち
**31表がページ規則では届いていなかった**のが埋まる。

V2.3 を差し込んだ実測: ポート群ごとの**12行が入り**（`PA0-PA23, I_IO = 30mA` など。PA が 50mA を
引けるという新しい事実）、en がまだ言っている一般I/Oの4行は reference、**偽の conflict は 0**。
X035 の行は 98 → 110。en 版が V2.3 になれば群が揃って confirmed に上がる。
詳細は [markdown-qa-log](markdown-qa-log.ja.md)。

### X315 en v1.2 の取り込み（2026-09-08）

`--accept-sources`で取り込み、動いた13表すべての中身を旧版と突合した。

| 表 | 変化 | 中身 |
|---|---|---|
| `pin_functions` | 1,024行 | **`table`列だけ**（`2-1`→`2-1-1` 766行・`2-2`→`2-1-2` 258行）。他の列は完全一致——**新版が表番号を訂正**し、review sidecarのcanonicalと一致した |
| `index/conflicts` | 211→**206** | **en/zhの食い違いが5件解消**（`I_DD` Stop modeのtyp=1.1/1.0・消去時間のmax・WRPR粒度）＝新版が値を直した |
| `features`・`index/features` | 1行 | 切れた題が`(Not`→`(Not applicable`（**まだ切れている**。converter 1.13.0で直す） |
| `option_bytes`系 | 17行 | `basis`のページ番号だけ（en p.361→p.360。RMが1ページ減った） |
| `operating_conditions` | 2,796→2,797 | 条件文が`high-speed`→**`high- speed`**（新版が行末でハイフン分割し、繋ぎ目に空白が入った。**未解決**） |
| `product_attributes`・`capabilities` | 7行 | `USBHS(USB 2.0)`→`USBHS(USB2.0)`で属性のslugが`usb_2_0`→`usb2_0`。**語彙に新しい綴りを追加**（H415系は空白のままなので両方必要） |
| `dma_requests`・`index/dma` | 650→654 | ⚠ 上の節 |
| `sources.csv` | 12行 | mirrorのcommit（09-01→09-06）。実際のHEADと一致を確認 |

**検証**: 凍結パリティ**6/6 byte-identical**・markdown parity **68/68 clean**・検査5本通過。

**途中で2度止まった。どちらも設計どおり**: (1) `build_capabilities`が語彙に無い属性2種で
停止（新版の綴り変化）、(2) `check_docs`が文書の行数5箇所の陳腐化を検出。

**review sidecarのガードも働いた**——原本が変わったので`convert_all`が再変換を拒否し、
8件の判断を新版と突合させた。結果、**新版がその指摘をほぼ全部訂正**していた
（`2-1-1`・`2-1-2`・`3-6-1`・`12-18`・`23-4`が印字されるようになった）。章10だけ
番号が変わった（`10-23`→`10-10`＝zhに揃った）ので両版のcanonicalを揃えた。

### 2026-09-09 最終検証（converter 1.14.0・凍結15表が bundle 入力）

`regenerate.py --verify --human` 全段成功。**原本の照合 68/68**（前後とも）・
**凍結パリティ 6/6 byte-identical を 15秒で**（従来1,819秒。PDF直読みではなく bundle を
読んでいる証拠）・**markdown parity 68/68 clean**・検査4本通過・台帳60表一致。検証は正本を
1バイトも動かしていない。

HEAD に対して動いた正本は7表——`features`（1行完成）・`dma_requests`/`index/dma`（654→650、
全 confirmed）・`operating_conditions`（46+2行の綴り）・`product_attributes`（10行の見出し）・
`index/features`・`index/manifest`——と台帳。すべて上の節で説明した意図した変化で、
`pins`(4,563)・`pin_functions`(28,483)・`registers`(4,932)・`register_fields`(33,365) 等の
残り53表は byte 一致。

### X315 更新で見えた2つの分断を直した（2026-09-09）

- **`dma_requests` のページ跨ぎ**: `USART1_T`⏎`X_0` の折り返しの間にページ境界が来て3行に
  割れていた（全部 reference）。`build_dma_requests.read_manual` に「見出し無し続き表の先頭行の
  断片を、前表の最終行の同じ列の要求と繋いで書き戻す」を入れた。発火点は**続き側**
  （`STARTS_REQUEST` でも `BARE` でもない＝断片）——`complete("USART1_T")` が True を返すので
  持ち越し側では判定できなかった。全12 RM で dry-run: 変わるのは X315.en だけ。
  正本 654→**650 行・全 confirmed**。
- **行末ハイフン**（`high- speed`・`General- purpose`）: `pipeline/common/wrap_rules.py` に規則を置き、
  `build_operating.norm_text` と `extract_products` の見出し結合から使う。左が全大文字（記号の
  マイナス `V_REF-`）・右が接続詞（保留ハイフン `low- and`）だけ残す。全corpus 112件で
  106繋ぐ／6残す、残した6件は全部正しい。`operating_conditions` 46+2行が直る。
  `product_attributes` は 8 行が直り、残った CH32V317 の 2 行は `join_wrap()`（ページ境界で切れた
  見出しを継ぐ関数）が ASCII 同士を常に空白で継いでいたのが根——`spaced()` と同じ CONNECTORS
  規則を入れて **残り 0**。同じ判断が3箇所に別々に書かれ、1箇所だけ正しかった。

詳細は [markdown-qa-log](markdown-qa-log.ja.md)。凍結の対象は**入力層**で、これらは
**正規化層**（綴りの結合）と**読み手の欠陥**（ページ跨ぎ）の修正——「凍結toolの下を直す」の
範囲を越えるが、値の解釈は変えていない。

### 2026-09-09 再突合の残り21件 → 3つの根を直した（converter 1.15.0・exporter `recover_chain_columns`）

再確認で **8件は機械的に解消**していた（H417DS0 p3・L103RM.en p13・V203/V208/V20x_30x の項目一覧・
V407RM p402・WCH-Link のラベル・X315RM.en p155）。残りから「入れ先が一意に決まる」3族を、
母数を測ってから直した。詳細は [markdown-qa-log](markdown-qa-log.ja.md) の同日の節。

- **継続断片に欠けた最外列**（exporter側 `recover_chain_columns`）: 結合表の先頭断片が持つ列の
  x範囲で、続きの断片の穴を埋める。候補190断片のうち1,313座標は既にセルがあり（1,225は converter
  が同じ文字で埋めたもの）、足すのは **18表33セル・全件目視**。`CH32xRM.zh` p180 の
  `R32_USART3_GPR` の名無し行が直る。`spell_glyphs` を `logical_tables` へ移して共有。
- **同じ列境界の1行表が縦に並ぶ図の行ラベル**（converter 1.15.0 `recover_sibling_labels`）:
  `IPRIOR63/IPRIORx/IPRIOR0`（RM全機種）・`IALLOC`・SDIO `DAT3-0`・`D7-0`・`SDI/SDO`・`Slot`。
  兄弟を行帯にして `recover_outer_column` と同じ条件。**54組・173表・22文書**、全部ラベル。
- **跨いだ字形の二重削除**（`_owned_elsewhere` → `_other_text_has_room`。converter と exporter の両方）:
  `strip_boundary_dupes` が相手側の重複を落とした後、`strip_straddling_dupes` が「相手の綴りの端に同じ
  文字がある」だけで自分側も落としていた。`IACT9`→`IACTS9`（M030RM.en p46）、`C3NE`→`CC3NE`
  （CH32xRM.zh p138）。**判定は個数**（相手に半分以上入るその文字の字形数 ≤ 相手の綴りのその文字数）。
  位置照合→視覚行の包含→個数と2回やり直し、位置照合の回帰（H417DS0.en p128 `)t\nw(NWE)`）は
  再変換の**2文書目の前後比較**で捕まえて走行を bundles 段で止めた。
- **作業中に原本が動いた**: timer の pull で `CH32X035DS0.zh` が V2.2→V2.3（電気特性章 p23–35 の
  11ページが実質改版）。`regenerate.py --hold-sources`／`convert_all.py --skip` を足して**据え置き**、
  コード変更の検証を先に回す。取り込みは別コミット。
  このリポジトリ自身の pull は作業ツリーが dirty で跳ばされている（設計どおり）。
  **取り込みは同日に完了**——一度撤退したうえで `operating_conditions` を作り直して再突入した（上の節）。
  正本は 2,864 → 2,876 行で、ポート群ごとの出力電圧12行が入った。
- **据え置きと凍結toolのゲートが衝突**（走行2）: `pdfcompat`/`render_assets` の sha 照合が据え置き文書を
  拒否し、`build_all` が X035 family を目録から落とした（`check_tables` が捕捉、正本は HEAD から復元）。
  `held_sources.py`（環境変数 `CH32_HOLD_SOURCES`）でゲートに伝えるようにした。
- **converter 1.16.0**（走行3）: 下付き連なりの下限 −0.35（9セル）・dupes 除去後の再適用（67セル）・
  1文字セル規則の幾何ガード（94セル）・`_owned_elsewhere` を位置照合 v3（中程は常に相手のもの）に。
- **凍結tool 退役 第1・2号**: `dma_requests`・`features` を新経路へ（下の節）。
- **走行3の結果**（`--full --verify --human --hold-sources`、途中で据え置きゲート2件を直して再開）: 全段成功。
  bundle は 67 版再変換、`extracted_rows`・ページ `text` の変化 **0**（凍結 tool の入力は不変）、`lines` は6行
  （下付き直後の空白）、セル文字 173 件（幾何ガードで復活 94・下付き 75・`S⏎Reserved` 消滅 2・IACT 型 2）。
  正本 CSV の変化は `catalog/sources.csv`（X315 の mirror commit 前進。PDF 同一）だけで台帳を書き直し、
  evidence/index は **全部 HEAD と byte 同一**。凍結パリティ 5/5・markdown parity 68/68 clean・検査4本通過。
  Markdown は 28 文書が変わった（`IPRIORx`/`IPRIOR0` の行ラベル・`IACTS9`・`R32_USART3_GPR` 行・`HVCP | P`・
  `FPCLK`）。
- **bit 図の左外ラベル**（`apply_bitfield`。exporter のみ・converter 版は動かない）: bit 中心の外にあり
  変換器が外から拾った（id が `-outer-`/`-label-`）セルを行ラベルの列として残す。bit 図 9,760 件のうち
  中心の外にセルがあるのは 33 件で、ラベル 24・本物のフィールド 9（H417RM.en p620・V407RM.en p224）。
  `IPRIOR63`・`IALLOC63`・`IPRIOR17`/`IPRIOR16` が 21 文書で復活し、parity 68/68・正本は不変。

**残り（次周の候補）**: 下付き復元がまだ通らない約240セル（基底の順序が合わない 120・plan なし 109）、
跨いだ**語**の分割（`WAK|KE PCE`・`0x|x000000XX`・`TIMCMV|V[15:0]`。
270件・28文書、大半は bit図。セル文字列の割り当て層で「語を丸ごと1セルへ」——`apply_bitfield` との
分担の設計から）、L103RM.zh p239 `F_PCLK`、M030DS2.zh p3 `HVCP P`、V003RM.zh p7、X035DS0.en p37
（VIOFFSET の rowspan）、Δ 2件と V003RM.en p41（撤退記録あり）。

### 凍結toolは bundle を読んでいなかった（2026-09-08 発覚・同日修正）

`features.csv` の切れた見出しが converter 1.13.0 で直らなかったことから、`run_patched.py`/
`run_frozen.py` の差し替えが**効いていなかった**ことが分かった（詳細は
[markdown-qa-log](markdown-qa-log.ja.md)）。原因は2つ——`__main__` を差し替えた瞬間に
比較基準が壊れる（ログの `(1 modules)` が印）・関数内の遅延 import が属性差し替えを迂回する。
両方直した（基準を局所に控える・`sys.modules` ごと差し替える）。

**意味が変わった検証**: 今日何度も挙げた「凍結パリティ 6/6 byte-identical」は「正本が原本PDFの
新しい読みと一致する」検査でしかなく、「新しい bundle を古い読み手に食わせても同じか」では
なかった。pdfcompat の入口ゲートも一度も動いていない。D18 工程(5) は15表について効いていなかった。

**差し替えが効いた瞬間の実測**（`--full`）: 15表のうち **12表 byte一致**（`register_fields`
33,365行を含む）・`features` 1行改善・**`pins`系3表が回帰**（LQFP100 の3部品の足が全部落ちる）。
原因は二重正規化——`fix_rotated_cells`（1.3.1）が回転見出しの向きを `extracted_rows` にも書き、
鏡文字前提の `extract_pins.read_variant` が `LQFP100` を `001PFQL` に再反転。
→ converter 1.14.0 で `extracted_rows` を pdfplumber の生に戻した（`cells` 側の修復は残す）。
対象DSで `find_pin_tables` を両バックエンド比較: **zh/en とも 110行・variants 完全一致**。

**退役の順序が効いた**——bundle 入力で1度回す工程そのものが、converter 側の隠れた前提を
検査した。一括で消していたら気付けなかった。

**第1号・第2号 完了（2026-09-09）**: `dma_requests`（`tools/build_dma_requests.py` →
`pipeline/extract/rm/extract_dma_requests.py`）と `features`（`tools/build_features.py` →
`pipeline/extract/datasheet/extract_features.py`）。移植は pdfplumber 依存を外すだけ（`pdf.pages`→
manifest、`extract_text()`→`text`、`find_tables()/extract()`→`tables[].extracted_rows`）。bundle 入力で
**byte 一致**を確認して `regenerate.py` の evidence 段へ移し、凍結 tool を削除。`run_frozen --batch`
の定番一式は 6→5。

**第3・4号 完了（同日）**: `timers`（`pipeline/extract/rm/extract_timers.py`。67行 byte 一致）と
`debug_data`（`pipeline/extract/manual/extract_debug_data.py`。12行 byte 一致）。3本目で
**ページの読み手を共通化**した（`pipeline/extract/bundle_pages.py`——`pages()`/`texts()`/`rm_bundles()`。
sha 照合つき）。既存の第1・2号もそちらへ寄せた（出力は byte 一致のまま）。凍結パリティの定番一式は
**3本**（`build_adc_internal`・`build_memory`・`build_flash_geometry`）。`timers` は legacy 段で
`evt_variants` より前に走っていたので、evidence 段へ移して同じ走行の値を読むようにした。

`build_clock_enables`・`build_usbpd_plumbing` の「`search`×2〜3」は `re.search` の誤検出で、実体は
`extract_registers.extract(pdf, …)` への委譲——**`extract_registers` の退役が先**。
→ **第9号で6本まとめて退役した**（下記）。

**第5〜7号 完了（同日）**: `adc_internal`（19行）・`memory_configs`（67行）・`flash_geometry`（12行）。
3本とも `extract_text` だけだった（`page.search` は要らなかった）。evidence 段へ移す前に**順序の依存を
全部洗い**、実際の依存1本（`flash_geometry`←`memory_configs`）だけを段の中で守った。`build_memory` が
抜けて **FULL_PATCHED_2 が空**になった。

**`run_frozen --batch` を入れ替えた**——元の6本が全部退役してパリティを見る相手が無くなったので、
残る凍結toolのうち単一プロセス・`--out` 持ちの6本（`build_pins`・`build_remap`・
`build_opa_cmp_registers`・`build_clock_enables`・`build_usbpd_plumbing`・
`build_flash_program_method`）にした。約19秒で全部 byte 一致。**これまで覆っていなかった**
`pins` 4,563行・`pin_functions` 28,483行が入る。据え置き中に単体で回すときは
`CH32_HOLD_SOURCES` が要る（`build_pins` が X035DS0.zh を読む）。
→ 第9号で4本が抜けて **`build_pins`・`build_remap` の2本**になった（退役した4表は合わせて747行で、
残る覆いは `pins` 4,563・`pin_functions` 28,483・`remap_fields` 287・`remap_routes` 4,836——行数では
ほとんど減っていない）。

**第9号 完了（同日）**: `extract_registers` 系6本（`extract_registers`（ライブラリ）・`build_registers`・
`build_clock_enables`・`build_opa_cmp_registers`・`build_usbpd_plumbing`・`build_flash_program_method`）。
生成する表は8つで **`registers` 4,932行・`register_fields` 33,365行・`register_blocks` 676行・
`index/register_layouts` 353行・`clock_enables` 429行・`opa_cmp_registers` 293行・`usbpd_plumbing` 13行・
`flash_program_method` 12行**——これまでの最大（`pins` 4,563行）より一桁大きい。
**PDFを直接読む legacy の段は `FULL_PATCHED_1` だけになった。**<br>
**まとめてやる必要があった**: `extract_registers` はライブラリで5本が呼ぶので、そこだけ移植すると
ロジックが2重に残る。`build_flash_program_method` も巻き込んだ——`ctlr_bit_names` は
`register_fields.csv` を読むので `build_registers` の後でなければ空になり（R-32）、legacy 段は
evidence 段より**先**に走るため置いたままにできなかった（`timers` で一度踏んだ形）。<br>
**足した面**: `bundle_pages.text_lines`（`page.extract_text_lines()`）と
`bundle_pages.positioned_tables`（`page.find_tables()` の `bbox[1]`＋`extract()`）。見出しと表を
紙の上下順に混ぜて読むのがこの抽出器の要なので表の上端が要る。どちらも `pdfcompat` と
**455ページで完全一致**を確認。**`page.search` は要らなかった**（前の記録は grep の誤り。同日訂正）。<br>
**検算**: ライブラリの `(fields, notes)` が **RM 22版すべてで完全一致**（field 合計 29,924）。
8つのCSVは全部**正本と byte 一致**。<br>
**走る条件は変えていない**——この5本は `--full` のときだけ（12 family の RM 全読みで約20分。
「既定は速い再生成」という約束を守る。凍結時も `--full` 専用の legacy 段に居た）。<br>
**凍結版のバグ**: `build_opa_cmp_registers.read_manual_fields` も `paths` を shadow していた
（`build_usbpd_plumbing` と同じ F-54 型。同じ関数の中で使い切っていたので露出していなかった）。
新経路では変数を作らない。

**第10号 完了（2026-09-10）**: `extract_pins`・`build_pins`（`pins` 4,563行・`pin_functions` 28,483行）。
**足した面**は `bundle_pages.tables(page)`（`page.find_tables()` の置き換え。`bbox`・`rows[].cells`・
`extract()`）——`fill_merged` が縦結合セルを「矩形が覆っている行」に配るので行ごとのセルの矩形が要る。
併せて `Row`/`Table` の**同じ定義が `pdfcompat` と2箇所にあったのを1つにした**（新経路の
`bundle_pages` に置いて互換層がそれを import する。凍結toolが全部退役すれば互換層ごと消える）。<br>
**`pdf` object ではなくページ record のリストを持ち回る**——表ごとに文書を何度も走るので
generator では読み直しになる。pdfplumber の頃の `page.close()`（148ページで約800MiB）は要らない。<br>
**`build_all` を import しない**——列の手当て（`curated/pin-table-columns.json`）を読む3行を
新経路に持った。import すると PDF 直読みの凍結tool（multiprocessing）を引き込む。<br>
**`--full` の順序を1つのリストに畳んだ**（`FULL_ORDER`。kind は patched／plain／new）——
`pin_functions.csv` を `build_remap`・`build_pin_alternate`（どちらも凍結tool）が読むので、
evidence 段（legacy の後）へ移すと前回の走行の値を読む。退役した生成器がこの並びに残るのは
**凍結toolがその出力を読むときだけ**で、読む側が退役したら evidence 段へ移せる。<br>
**検算**: `pins.csv`・`pin_functions.csv` が正本と byte 一致。<br>
**パリティ定番一式の意味が変わった**: `BATCH` は6本→2本→**1本**で、残る `build_remap` は
PDF を読まない（`candidates/*.json` と `pin_functions.csv` から作る）。`--verify` の凍結パリティは
もう bundle 入力の妥当性を見ていない。**次の退役でここは空になる**見込みで、そのときは
相手を作り直すのではなく `--verify` の意味自体を見直す（`markdown parity` と `check_baseline` が
実質の防波堤）。

**第8号 完了（同日）**: `build_operating`（656行）→ `pipeline/extract/datasheet/operating_rows.py`。
基礎行1,588行と正本`operating_conditions.csv` 2,797行がともに **byte 一致**。`bundle_pages` に
`extracted_tables`（`page.extract_tables()`の置き換え）を足した。呼ぶ側の
`operating.pdfplumber = pdfcompat` の差し替えが要らなくなり、用済みの `run_operating.py` も削除。
**これで X035 V2.3 撤退の再突入条件（行の組み立てが編集できること）は外れた**——残るのはポート群を
記号から `condition` へ移す作業で、全corpusで括弧つき記号の母数を測ってから入れる。

副産物の直し: `check_tables.CALLED_BY` の呼び元探索が `tools/` 固定だったのを名前引き
（`generator_path`）に、`out_option` の網を新経路の生成器11本へ広げた（全部すでに `--out` あり）。

**第8号 完了（同日）**: `build_operating`（656行）→ `pipeline/extract/datasheet/operating_rows.py`。
基礎行1,588行と正本`operating_conditions.csv` 2,797行がともに **byte 一致**。`bundle_pages` に
`extracted_tables`（`page.extract_tables()`の置き換え）を足した。呼ぶ側の
`operating.pdfplumber = pdfcompat` の差し替えが要らなくなり、用済みの `run_operating.py` も削除。
**これで X035 V2.3 撤退の再突入条件（行の組み立てが編集できること）は外れた**——残るのはポート群を
記号から `condition` へ移す作業で、全corpusで括弧つき記号の母数を測ってから入れる。

副産物の直し: `check_tables.CALLED_BY` の呼び元探索が `tools/` 固定だったのを名前引き
（`generator_path`）に、`out_option` の網を新経路の生成器11本へ広げた（全部すでに `--out` あり）。

次に退役させるなら `extract_registers`——`find_tables`・`extract_text_lines`・`page.search` が要るので、
`bundle_pages` にその3つを足すのが先。

### 凍結tool（PDF直読み）の退役の順序（2026-09-08 方針確認）

「そろそろ凍結toolをなくしてもいいか」への答え——**目標として正しいが一括では消せない**。
実測: 正本60表のうち**15表の生産者がまだ凍結tool（11本）**で、44表はPDFに依存しない
（EVT・配布物。凍結ではない）。新経路が既に書いているのは3表
（`operating_conditions`・`option_bytes`系・`debug_wiring`）。

**彼らが今も働いている証拠**: 2026-09-08のconverter変更（1.11.0→1.12.0）で
`run_frozen --batch`の**6/6 byte-identical**が「converterを変えても正本の読みは
動いていない」を保証した。これは凍結台帳（CSVのhash）では代替できない——台帳は
「ファイルが動いたか」しか言えず、「**新しいbundleを古い読み手に食わせても同じ答えか**」は
言えない。

**同じ日に、凍結の使い方の実例も出た**。`features.csv`の切れた見出しを直すのに
converter側（1.13.0）を選べたのは、**凍結toolの下を直せば凍結を解かずに出力が良くなる**
から。凍結解除して`build_features.py`を直す道は、同じ欠陥を2箇所で別々に扱うことになる。

**退役はD18の受入条件どおり表ごとに**（schema互換・説明できない欠落0・追加変更行の
原文リンク・consumer検査合格・再実行同一）:

1. 新経路の抽出器を書く
2. 凍結出力と**byte一致**を1度示す
3. その表の生産を切り替える
4. **その時点でその凍結toolを消す**

この順序を通ったのは`operating_conditions`だけ（1,588行を再現→A11行を追加）。
残り**14表・10本**が同じ道を通る必要がある。一括で消すと「移行でデータが変わって
いない」と言う手段が無くなる——**消すのは最後の一歩で、最初の一歩ではない**。

### R-27 debug module の DATA0/DATA1 レジスタの hart 側アドレス（2026-08-26 受領・同日実装）

**結果**: `index/debug_data.csv`（family × data0/data1。[evidence/README](../evidence/README.ja.md) の節）。値は3群——V2 系 `0xE00000F4`、V4 系 `0xE0000380`、V3 系の多く `0xE0000340`（M030・V205・V407・X315）、**ただし V3A の V103 は `0xE0000380`**。core 世代では決まらないので family 単位。EVT debug.c の define（全 debug.c で一致）× QingKe マニュアル hartinfo 表（V2/V4 は固定値、V3/V5 は「読め」）× 実測5件。**H417 は2026-10-10の両コア HARTINFO 実測で補完**（`reference`）。M030・V407 も同日の実測と EVT が一致して `confirmed`。実測は計8 family。

Arduino コア側で SDI print（DMDATA0/1 mailbox 経由の printf）を実装したところ、**書き込み先
アドレスが core 世代で違う**ことが実測で分かった。現状は V4 系の `0xE0000380` を既定にして
V003 だけビルド時に上書きしている状態なので、生成で正しくするために family（または core）別の
値を表に。

consumer の実測（WCH-LinkE 経由で RISC-V DM の `hartinfo.dataaddr` を読んだもの）:

| family | core | DATA0 / DATA1 |
|---|---|---|
| CH32V003 | QingKe V2A | `0xE00000F4` / `0xE00000F8` |
| CH32V103 | V3A | `0xE0000380` / `0xE0000384` |
| CH32V203 | V4B | `0xE0000380` / `0xE0000384` |
| CH32X035 | V4C | `0xE0000380` / `0xE0000384` |
| CH32L103 | V4C | `0xE0000380` / `0xE0000384` |

V003 の値は EVT の SDI_Printf 例（`DEBUG_DATA0_ADDRESS = 0xE00000F4`）と一致、V4 系は
SDI_Printf 例が `0xE0000380` を使っていて実測とも一致。

- **欲しいもの**: 残りの family——V00x（V002/004/005/006/007）・M 系・X033・V20x/V30x の各 die・
  X305/X315・H41x
- **出所の候補**: QingKe プロセッサマニュアル（V2/V3/V4/V5）の debug 章、各 EVT の SDI_Printf 例の
  `#define`（機械抽出できる。EVT 全ツリーの grep）、hartinfo の実測
- **列の案**（置き場所・形式は任せる。`cores.csv` があるので core 単位でもよい）:
  `family`（または `core`）, `dm_data0_addr`, `dm_data1_addr`, `confidence`, `basis`
- **方針メモ**: まず EVT の SDI_Printf 例の define を全 family で機械抽出して証拠の表にし
  （`index/debug_data.csv` 案。出所 `evt(<file>)`）、QingKe マニュアルの debug 章の記述と
  突き合わせて confirmed へ。core 世代で決まるなら `index/cores.csv` に列を足す形も検討。
  V003 の実測値と EVT define の一致は consumer 側で確認済み

R-24系・R-25・R-26の実装記録は [archive](worklist-archive.ja.md)。この過程で見つけて手を付けなかった穴は [F. 既知の穴](#f-既知の穴埋める順) に一覧にした。

## F. 既知の穴（埋める順）

R-19・R-24とその追補を実装する過程で見つかったが、依頼の範囲外として手を付けなかったもの。
**資料側の穴**（上流にデータが無い）と**ツール側の穴**（資料にはあるが取れていない）を
分けている。前者は直せないので記録が成果物、後者は直せる。

| # | 穴 | 規模 | 側 | 判断 |
|---|---|---:|---|---|
| F-1 | pin表の電源pin名が添字で分断される | 約850行 | ツール | ✅ **修理済み**（2026-08-21）。F-4も同じ修正で片付いた |
| F-2 | CH32V20xのEVT headerに`AFIO_PCFR2_`が無い | 7 function | 資料 | ✅ **実装済み**（2026-08-22）。3案目（`basis`で区別）。[記録](worklist-archive.ja.md) |
| F-3 | 中国語版の文章中のpadを拾えない | **増分0** | ツール | ✅ **修理済み**（2026-08-22）。今の資料では表は動かない。[記録](worklist-archive.ja.md) |
| F-4 | pin表のsignal名が縦書きセルで切れる | 約100行 | ツール | ✅ **ほぼ修理済み**（F-1と同一原因）。残り6行 |
| F-5 | `extract_registers`の見出しrun-on | 見出し432・field多数 | ツール | ✅ **修理済み**（2026-08-22）。[記録](worklist-archive.ja.md) |
| F-6 | CH32V30xのRM格子がI2S3のremap経路を書いていない | 32 function・4 series | ~~資料~~ ツール | ✅ **修理済み**（2026-08-28）。**F-8・F-47 と同じで、資料側ではなくツール側だった。** I2S3 は I2S モードの SPI3 で専用の remap フィールドを持たず、`SPI3_REMAP` が両方を動かす——`build_candidate` のコメント自身がそう書いていたのに、周辺名からは selector に当たらず、pad ベースで決めると PC7 の `I2S3_MCK` が pad を共有する TIM8 に化けるため**意図的に未決定**にしていた。F-47 と同じ**名前ベース**の段（`FIELD_OF_PERIPHERAL = {"I2S3": "SPI3"}` → `how=shared-field`）にすればその危険は起きない。根拠は資料そのもの: **CH32V407/V467 の RM 格子が `SPI3_REMAP` の値0/値1の下に `I2S3_CK`/`I2S3_SD`/`I2S3_WS` を SPI3 と同じ pad で名指ししている**。V30x に当てた結果はV407 の格子と完全一致（値0=PB3/PB5/PA15/PC7、値1=PC10/PC12/PA4）。`candidates` の `unresolved` は **32 → 0**、`pinout` の selector 未決定は remap-N 35行＋default 67行が埋まった |
| F-7 | CH32V30xのheaderに`DVP_REMAP`が無い | ~~2 function~~ **0**（下記） | 資料 | 記録のみ。**2026-08-28 に見直したら穴ではなかった。** V30x の pin 表は DVP を**既定機能としてしか書かない**（`pin_functions` 184行すべて `route=default`。V407/V467 は `remap-N` を90行持つ）ので、解決すべき `remap-N` の行がそもそも無い。header に DVP の field が無いことも datasheet と整合していて、3つの出所が食い違っていない。`default` 行に selector が付かないのは remap フィールドを持たない周辺の通常の姿（全体で4,128行ある。`check_tables.remap_selector_coverage` の註）。「V30x の silicon に DVP_REMAP ビットが本当は在るのか」は資料から答えられず、**表に現れる違いも無い**ので、V407 の header から借りることはしない |
| F-8 | CH32V003の`AETR`がADC 2 fieldのどちらか決まらない | 4 function・4 part | ~~資料~~ ツール | ✅ **修理済み**（2026-08-25）。`AETR`→(ADC1, RETR)、`AETR2`→(ADC1, IETR)を語彙に、`RETR`↔`ETRGREG`・`IETR`↔`ETRGINJ`の対応（`ROLE_FIELD`）でselectorを名前から決める。V003の4型番は未解決0、`remap_routes`に`ETRGREG`の経路（PD3/PC2）が入った。[記録](worklist-archive.ja.md) |
| F-9 | USBが48MHzを要求する根拠が散文 | 22行 | ツール | ✅ **実装済み**（2026-08-22）。48MHzは全familyの話ではなかった。[記録](worklist-archive.ja.md) |
| F-10 | CH32V205・CH32X315のRMから経路が0件 | V203CCT6のUSART5-8 | 資料/ツール | ✅ **原因判明**（2026-08-22）。**AFIO remapを持たない世代**だった。[記録](worklist-archive.ja.md) |
| F-11 | WCH-Link系ファームウェアの版番号が確定しない | 5件 | ~~資料~~ ツール | ✅ **解決**（2026-08-29）。**`wcfg = major*10 + minor`**（major は全個体で 2）。調査時のこの読みは最初から正しく、否定した理由（「42=2.22 だが手元の LinkE は 2.12」）は**その個体が古かっただけ**だった。WCH-LinkUtility 3.00 で強制更新した純正 LinkE が **2.22** を名乗り、`CH32V307Ver=42` と一致。`libmcuupdate.so` の逆アセンブルでも`major=2` なら `20+minor` に落ちることを確認（MRS の表示関数 `w()` は minor≥16 で壊れ、42 を「3.6」と表示する——表に載せる値としては使えない）。実機5通りで検証し、`link_firmware.csv` に `reported_version`＋`measured_version` を追加（全一致） |
| F-12 | AF番号で多重化するfamilyの選択レジスタが未収録 | 240行 | ツール | ✅ **実装済み**（2026-08-22）。`index/pin_alternate.csv`新設。[記録](worklist-archive.ja.md) |
| F-13 | pin表のslashが改行で落ちてsignalが連結する | 32種・17 part | ツール | ✅ **修理済み**（2026-08-22）。F-1の副作用。[記録](worklist-archive.ja.md) |
| F-14 | `flash_bytes`が零等待領域ではなく総容量を指すfamilyがある | 18 part | ツール | ✅ **修理済み**（V30xは2026-08-22、X305/X315は2026-08-23）。[記録](worklist-archive.ja.md) |
| F-15 | 比較表の**行グループ**（左セルが複数行にまたがる）が1行に潰れる | H41x 5 part・480行 | ツール | ✅ **修理済み**（2026-08-22）。`sram_bytes`が896KBのうち128KBだった。[記録](worklist-archive.ja.md) |
| F-16 | 脚注の**全角括弧**を剥がしていない | 38 pad・364行 | ツール | ✅ **修理済み**（2026-08-22）。pin表の行が丸ごと落ちていた。[記録](worklist-archive.ja.md) |
| F-17 | **ページ境界で切れた行**が丸ごと落ちる | V407/X035 27行 | ツール | ✅ **修理済み**（2026-08-22）。[記録](worklist-archive.ja.md) |
| F-18 | lead番号に脚注が付いたまま出る（`int`にできない） | 16行 | ツール | ✅ **修理済み**（2026-08-22）。[記録](worklist-archive.ja.md) |
| F-19 | 比較表が**ページ境界**をまたぐと継続ページを読めない | en 141行が欠落・H417 4ラベル | ツール | ✅ **修理済み**（2026-08-24）。[記録](worklist-archive.ja.md) |
| F-20 | 行グループ見出しが属性名に混ざる（`Communication interface CAN`） | 全family | ツール | ✅ **実装済み**（2026-08-24）。`group`/`label`を新設。[記録](worklist-archive.ja.md) |
| F-21 | `pin_roles`が語彙で覆えない signal 110種 | 1046行（4.4%）→**0行（100%）** | ツール | ✅ **修理済み**（2026-08-25）。最後の26種（M030の22種→`PREDRV`/`ISP1,2`/`QII1,2`/`ISINK`/`ISOURCE`/`PWR`/`SDI`、V003の`AETR`/`AETR2`/`TIETR`、V208の`ANT`→`BLE`）を原典で所属確認して語彙へ。`KNOWN_ROLE_GAPS`は空。[記録](worklist-archive.ja.md) |
| F-22 | セル内の折り返しで**空白が落ちる**（`Communicationinterfaces`） | 全family | ツール | ✅ **修理済み**（2026-08-24）。[記録](worklist-archive.ja.md) |
| F-23 | READMEの比較表の**行の並びが資料の並びでない** | 全family | ツール | ✅ **修理済み**（2026-08-24）。`order`列を新設。[記録](worklist-archive.ja.md) |
| F-24 | **lead番号のセルが縦結合された行**を落としている（同じ足に2つのpad） | 42行 → 8行 | ツール→資料 | ✅ **修理済み**（2026-08-25）。残り8行は**zh/en両版とも空欄**と確認（2026-08-26: M007K8U7 `VSS`、V203 LQFP48/QFN48X7 `VSS`、V208 QFN68 `VSS_4`、V20x TSSOP20/QFN28 `PA8`、V20x QFN68 `VDD_IO_3`、X035 TSSOP20 `PB19`、X315 WCU6 `VDD`）。資料が空欄なので表にも無い——記録のみ。片方の版だけ空欄の7セル（H417 PB10、M103 PA13/PB5、V203 PB8×2、V205 PD0×2）は他方の版から復元され`reference`行になっている（F-4の残りと同じもの）。[記録](worklist-archive.ja.md) |
| F-25 | pad名が**8文字を超えると落ちる**（`PC13-TAMPER-RTC`） | 103型番中99がPC13を持たなかった | ツール | ✅ **修理済み**（2026-08-24）。[記録](worklist-archive.ja.md) |
| F-26 | 同じpadの**封装別の行**を「ページの続き」と誤認 | CH32X035 PC3 | ツール | ✅ **修理済み**（2026-08-24）。[記録](worklist-archive.ja.md) |
| F-27 | CH32V103のTIM3 remap値が**RMと食い違う**（pin表の接尾辞が誤り） | 18行 | 資料/ツール | ✅ **修理済み**（2026-08-25）。[記録](worklist-archive.ja.md) |
| F-28 | **CH32L103のremap格子を1行も読めていない** | 0 → 195経路 | ツール | ✅ **修理済み**（2026-08-25）。[記録](worklist-archive.ja.md) |
| F-29 | pin type欄が`USB3.0`だと落ちる | H417のUSB3.0差動4 pad×4型番 | ツール | ✅ **修理済み**（2026-08-25）。[記録](worklist-archive.ja.md) |
| F-30 | 語彙が**1文字の周辺**を作る（`Q_DET1`→周辺`Q`） | 12行 | ツール | ✅ **修理済み**（2026-08-25）。[記録](worklist-archive.ja.md) |
| F-31 | **封装のlead数とpins.csvが合わない型番が10** | 26 lead | ツール/資料 | ✅ **修理済み**（2026-08-25）。pad欄の`LO1\n(PA0)`（GPIO別名の括弧）を読めるようにし、`pins`に26行・`pin_functions`に主機能26行＋**`route=alias`30行**（別名の持ち方は`tables/README`）。~~残る5型番（V203RBT6の48・LQFP100の73）は資料が`未使用`と書く足で、表に無いのが正しい~~→ **この結論は誤りだった**（2026-08-28 の監査で発覚）。資料はその行を印刷していて、落としていたのはこちら。**F-49** で修理。[記録](worklist-archive.ja.md) |
| F-32 | 添字が2組あるpad名を**基準文字→添字の順に詰めて**`VVDD_IO_1`にしている（資料は`VDD_VIO_1`） | CH32V205DS0 の 3 pad・5行 | ツール | ✅ **修理済み**（2026-08-25）。上下の行の語数が同じなら列ごとに組む（`interleave`）。`VDD_VIO_1`〜`_3`に。[記録](worklist-archive.ja.md) |
| F-33 | `documents.csv`の版番号が**WCH APIのメタデータ**で、PDF表紙より遅れることがある | CH32V20x_30xDS0（3.5 vs V3.9） | 資料 | 記録のみ（2026-08-25）。全PDFの表紙スキャンで他は一致 |
| F-34 | `remap_fields.csv`の**reset_value空欄が45行**（RMでは0と確定できる） | 45行→**7行** | ツール | ✅ **修理済み**（2026-08-25）。RMの復位値`00b`/`000b`（2進）を読めていなかった。残り7行はRMが復位値を書かないもの（EXTEN `CTR`のM030 `ISINK*_ADJ`・V20x `ETH_10M_EN`、V103 `TIM4_REMAP`/`USART2_REMAP`、X315 `PD0_1_REMAP`）。推測で0と埋めない |
| F-35 | `TIM5CH4_RM`の**valid_valuesに値1（LSI）が無い** | V20x/V30x系6行 | ツール | ✅ **修理済み**（2026-08-25）。RM説明文が列挙する値（`0：…；1：…`）をvalid_valuesの出所に足した |
| F-36 | `operating_conditions`の条件文字列に**下付き文字のずれ**（`f > 1MHz S`） | 13行 | ツール | ✅ **修理済み**（2026-08-25）。孤立した添字を手前の裸の記号へ戻す（`f_S > 1MHz`・`T_A = …`）。残り0 |
| F-37 | `interrupts.csv`の**OR結合variant条件が先頭マクロに切り詰め** | V006の2ベクタ | ツール | ✅ **修理済み**（2026-08-25）。`\|`区切り（memory_mapと同じ規約） |
| F-38 | `memory_map.csv`の**link-origin 2行が誤値**（ORIGINの算術未評価・H417の2コア別リンカ） | V407 RAM・H417 RAM | ツール | ✅ **修理済み**（2026-08-25）。多数決をやめ基準リンカ（EXAM/SRC/Ld）を式評価で読む。H417はコア別2行（condition=V3F/V5F） |
| F-39 | `clock_init.csv`の**V307分岐条件の欠落とV006のRMW手順の丸ごと欠落** | 2 family | ツール | ✅ **修理済み**（2026-08-25）。#if分岐をconditionへ、ローカル変数経由のRMWを手順として採る |
| F-40 | `pin_functions`が**封装別の既定機能をunionで潰す**（X035 PC3のRSTが全封装に付く） | 余分2行 | ツール | ✅ **修理済み**（2026-08-25）。機能を(表,封装,pad)単位に。[記録](worklist-archive.ja.md) |
| F-41 | **F-27の格子優先修正がpin_functions/pin_rolesに未反映**（build_pinsはPDF直読み） | V103 TIM3 12行 | ツール | ✅ **修理済み**（2026-08-25）。candidatesの`_value_from_grid`をbuild_pinsが適用（conflict+両論のbasis）。[記録](worklist-archive.ja.md) |
| F-42 | **2レジスタに割れたfieldの格子列見出しを低位ビットだけで読んでいた** | V407/V467のUSART1等 | ツール | ✅ **修理済み**（2026-08-25）。F-41の適用で発覚。[記録](worklist-archive.ja.md) |
| F-43 | CH32V407 RMの**I3C格子の列見出しが両列とも`I3C_RM=0`**（原典の誤植） | 2列 | 資料 | 記録のみ。pin表の`I3C_SCL_1`が正。誤植への歯止めを実装 |
| F-44 | CH32X035 EVTヘッダの**`OPA_CTLR2_CMP_LOCK`のmaskが`0x2000`（bit13=PSEL3と同じ）**。RMはbit31 | 1 define | 資料 | 記録のみ（2026-08-25）。opa_cmp_registersでconflict表示。使うとCMP3の正入力選択を壊す |
| F-45 | EVTヘッダとRMで**OPA/CMPのbit位置が食い違う**（L103 ITRIMN/ITRIMP 5bit vs 6bit、V205 HYS1_H/HYS2_H bit29/30 vs 19/29） | 4 define | 資料 | 記録のみ。opa_cmp_registersでconflict＋両論 |
| F-46 | datasheet zh/en で**温度センサのAvg_Slope最大値が違う**（V20x/V307: 4.8 vs 4.7 mV/℃） | 2 family | 資料 | 記録のみ。adc_internalでconflict＋両論 |
| F-47 | CH32V407/V467の**Ethernet LED（`LED0`/`LED1`、remap-1）のselectorが決まらない** | 8 function・4 part | ツール | ✅ **修理済み**（2026-08-25）。headerは`AFIO_PCFR1_ETHPHY_LED_REMAP`とPHYの名で綴り、語彙の(ETH, LED0)からは名前でも接頭辞でも当たらなかった。`FIELD_OF_SIGNAL`で結び、`remap_fields`に`afio-ethphy-led-remap`（V407/V467）、`remap_routes`に4経路（値0=PE8/PE9、値1=PD14/PD15）。`unresolved`は**32＝F-6だけ** |
| F-49 | 資料が「使わない」と書いた足（`NC`・`NC.`・`未使用`・`Unused`）を pad と見ておらず、**落ちるだけでなく直前の行の pad 名を継いで別の pad に化けていた** | 6行（うち1行は誤った pad 名） | ツール | ✅ **修理済み**（2026-08-28）。`extract_pins.NO_CONNECT` を pad の形の判定より先に見て、綴りを `NC`・`kind=nc` に正規化（露出パッドを `EP` と綴るのと同じ）。CH32V203RBT6 の lead 47 は `VDD_2`→`NC`、48 が復活。CH32V205VCT6・CH32V303/307/317VCT6 の lead 73 も。**封装のlead数との照合を検査に入れた**（`check_tables.pin_numbering`）——F-31 で「表に無いのが正しい」と閉じてしまったのは、この不変条件を機械が見ていなかったから |
| F-50 | candidate が**別の series・別の封装の pin 表の列**を読んでいた（1つの datasheet に同じ封装の列を持つ表が複数あり、先に当たった方を採っていた） | `remap_routes` 128行（**CH32V317 117・CH32X033 11**）＋ CH32M030C8U3 の pinout 全48 lead | ツール | ✅ **修理済み**（2026-08-28）。監査は「X033 の17行が routes に無い」という症状だけを報告したが、原因を追うと**同じ欠陥がもっと大きく出ていた**:<br>・**CH32V317** が `CH32V303/305/307引脚定义`（表3-1）を読み、V307 の `ETH_*`54 経路・`FSMC_*`34 経路が**そのまま CH32V317 の経路として**入っていた。88 経路が V307 と1つ違わず一致していたのが証拠。CH32V317 自身の表（表3-2）に `ETH_`/`FSMC_` は1つも無い（表3-4 `引脚复用和重映射功能` は RGMII を含み V307 固有対81件を持つので**V307側の表**。V317 の裏づけにはならない）<br>・**CH32X033** が `CH32X035引脚定义` を読み、series 全体の経路が別の pad 由来<br>・**CH32M030C8U3** が `QFN48X7_A` ではなく `QFN48` の番号列を読み、pinout が2 lead ずれていた（`want.startswith(got)` の前方一致が**より短い別の封装**に当たる）<br>直し方は2つ。(1) ordering 表の封装名は**完全一致を全列で先に探す**（綴り違いの前方一致はその後）。(2) 表の見出しは封装しか名乗らないので、**caption の scope** で決着させる（`build_all.choose_table`。`build_pins` が既にやっていた `extract_pins.scope_allows` と同じ梯子）。ただし **caption は同じ強さの一致どうしの決着にしか使わない**——`TSSOP20(F8)` の `(F8)` は容量グループの名前で、CH32V203F8U6 は「F8 だが QFN20」なので caption を先に見ると別の表に行く（実装中に1度踏んだ）。`COLUMN_METHODS` で規則の強さを先に順位づける<br>**気付けなかった理由**: `pin_functions`（PDF直読み）と `remap_routes`（candidate 経由）は同じ pin 表の2つの読みなのに、突き合わせる検査が無かった。`check_tables.routes_backed_by_pins` を足した（旧データで128行を検出、いま0行） |
| F-51 | CH32H417 の PF12/PF13/PE7 の remap 欄に**中文版だけ**が `UHSIF_PORT0_1`〜`_2` と書く（英語版は空欄）。RM の格子はその3 padを値0（既定）に当て、値1は PC1→`PORT3` のようにずらす | 3行 | 資料 | ✅ **解決**（2026-09-23。**資料側が直った**）。**英語版 RM の 1.7→1.8 改版**で格子が値1を PF12/PF13/PE7 に当てるようになり、`remap_routes` に `afio-uhsif-port-remap` 値1 の3行が入った（`UHSIF_PORT0`→PF12・`UHSIF_PORT1`→PF13・`UHSIF_PORT2`→PE7。**全部 confirmed**——`candidates(datasheet-pin-table+rm-remap-grid:en+zh)` で pin 表と両版の格子が揃った）。`index/pinout.csv` の selector が空の `remap-N` 行は **3 → 0**、`check_tables.KNOWN_SELECTOR_GAPS` は空になった。中文版の pin 表だけが書いていた主張を、英語版の格子が追認した形 |
| F-52 | `operating_conditions.csv` に**完全同一行の重複**（CH32V303/305/307/317 の `F_PLL_IN`） | 1行 | ツール | ✅ **修理済み**（2026-08-28）。1ページに PLL の表が変種ごとに3つあり（`F_PLL_OUT` が 144／75／100MHz）、`F_PLL_IN` は2つの表が同じ 3〜25MHz を書く。この表はどの表から来たかを持たないので同一行になっていた。値・確度・根拠まで同じ行は1行にする |
| F-53 | pin 表の**見出し行がページ境界で割れている**と、その塊を丸ごと読み落とす（見出しは2行——列の語と縦書きの封装名——で、どちらのページも単独では layout を言えない） | CH32X305RCT6 の lead 1〜25（英語版のみ）＝ `pins` 26行・`pin_functions` 89行が `reference` どまり | ツール | ✅ **修理済み**（2026-08-28）。当初は「データは欠けていないので見送り」と判断したが、試作して差分を測ったら**期待した回復だけ**だったので採用した。`find_pin_tables` を**塊を先に集め、layout が決まってから読む**形にする（読む順は変えないので、ページ境界で切れた行 `continues` と封装別の行 `variant_row` の判定はそのまま）。<br>実測: 行数は 4,563／28,483 で不変、lead の増減0、pad の綴りの変化0、**確度は上がるだけ**（pins 26行・pin_functions 89行が `reference`→`confirmed`、降格0）。回復したのは全て CH32X305RCT6 で、`pins` の `reference` は **33 → 7** になり、残る7行は F-4 の残り（H417 PB10・M103 PB5/PA13・V203 PB8×2・V205 PD0×2）と完全一致した——**`pins` の未確定が記録済みの資料側の穴だけになった** |
| F-54 | **2026-08-26 の「導出列外し」が CSV に反映されていなかった** （`evidence/remap_routes.csv` の `peripheral`/`role`、`evidence/timers.csv` の `channels`/`complementary`） | 2表・4列 | 運用 | ✅ **解消**（2026-08-28〜29）。どちらも生成器の定数からは外れていたのに CSV を作り直しておらず、**ツールと生成物が数日ずれたまま**どの検査にも掛からずにいた。`remap_routes` は F-50 の再生成で、`timers` は `column_drift` を書く途中の測定で発覚して再生成した。語彙で導出した読みは索引が持つ（[data-layout](data-layout.ja.md) の「証拠に語彙導出列は不可」）——`index/routes.csv` と `index/timers.csv` が `pinout` から独立に導出する。**consumer には列が減る変更**なので単独の差分として見えるようにここに記録する。同じことが起きないよう **D12** を入れた |
| F-55 | `表3-4 引脚复用和重映射功能`（V30x datasheet）を**どの抽出も読んでいない** | — | ツール | ✅ **調べて穴でないと確認**（2026-08-28）。読む価値が無い。pad × 周辺群の相互参照表で、(GPIO名, signal) 414対のうち **410対が既に `pin_functions` にある**——表3-1 の既定/重映射列の言い換えだった。最初に「217対が無い」と見えたのは切り出しが粗かったせいで、内訳は remap 接尾辞つきの綴り（`TIM2_CH1_2` は `signal=TIM2_CH1`＋`route=remap-2`）202対と、複合 pad 名（`PA0` ↔ `PA0-WKUP`・`PC14` ↔ `PC14-OSC32_IN`）。残る4対も穴ではない: **誤植2件**（`ADC_1N1`←`ADC_IN1` の `I`→`1`、`ETH_RMII_RXDO`←`ETH_RMII_RXD0` の `0`→`O`。台帳へ）と、`PD0`→`OSC_IN`・`PD1`→`OSC_OUT` の2件（小さい封装で lead を共有する事実を、封装の文脈を持たないこの表が「多重化機能」として書いたもの。`pins` の共有 lead が既に持っている） |
| F-56 | pad 欄の**折り返しの2行目を落とす表があり、片方の版だけ不完全な綴りになる**（`PC14-`） | 1 pad・1型番（`pins.csv` 唯一の conflict） | ツール | ✅ **修理済み**（2026-08-28）。**資料が食い違っていたのではない**——同じ中文版が 表3-1-1 では `PC14-\nOSC32_IN(2)` と両方取れるのに、表3-1-4（LQFP64M）では `PC14-` だけになっていた。英語版だけが完全な綴りを持つので `conflict` が立ち、確度が `reference` に落ちていた。**同じ版の別の表の綴り**を根拠に補う（`extract_pins.complete_truncated_pads`。`datasheet_names` が signal に対してやっているのと同じ考え方）。`^P[A-H]\\d{1,2}-$` で判定するので `VREF-` のような本物の `-` 終わりには当たらない（全 datasheet で実測）。**`pins.csv` の conflict が 1 → 0** になった |
| F-57 | 比較表の zh/en が**同じ値を違う綴りで書くと対にならず、同じ属性が2行になる** | 1組（CH32H416RDU6 の SRAM 共有領域。zh `512KB` / en `512K`） | ツール | ✅ **解決**（2026-08-29）。`crosscheck_languages.canonical_value` に容量単位の同一視を入れた（`SIZE_UNIT`。`512KB` ≡ `512K`。`512kbytes` のように語が続くものは触らない。doctest つき）。**直したのは1組ではなかった**——CH32H416RDU6 の SRAM は **zh 3行と en 3行が丸ごと対にならず、同じ3つの事実が6行の `reference` として並んでいた**。`512KB`/`512K` の不一致で LCS の対応付けが外れ、前後の HS ITCM/DTCM 行まで道連れになっていた（`PUNCTUATION` の註が予告していた壊れ方そのもの）。**3行の `confirmed` になった**。全 family を再生成して差分を確認: 変わったのは `product_attributes`（1,721→1,714行）と `products`（CH32V003 の4行だけ）で、**値は1つも変わっていない**（変わったのは確度と出所、そして資料の並び順を写す `order`）。`product_attributes` の `reference` は **12 → 2**、`conflict` は 25 のまま |
| F-58 | 比較表の **GPIO 数の英語見出しが同義語表に無く**、中文版だけが昇格する | 4型番（CH32V003）＋同じ見出しを持つ family | ツール | ✅ **解決**（2026-08-29）。`build_tables.CANONICAL["gpio_count"]` に英語版の綴り `generalpurposeio` を足した。中文版の `通用IO` だけが列に昇格して英語版の `General- purpose I/O` が属性に残る、という非対称が消えた。結果、CH32V003 の4型番で `gpio_count` の出所が `products:zh(+pin-table)` → **両版**になり、CH32V003J4M6 は `reference` → `confirmed`（pin 表と合わない `?pin-table` の記録はそのまま残る）。`General-purpose timer` などに誤爆しないことを確認済み。**比較表の見た目は変わらなかった**——G5 の `RESTATES` が表示側で既に重複行を畳んでいたため。その歯止めは再発用に残してある |
| F-59 | CH32V407 の **en 版 RM が DMA 表の題を `Figure 11-2 DMA1 peripheral mapping table…`／`Figure 11-3 DMA2 …` と誤植**し、`build_dma_requests` が両表を既定の DMA1 と読む | V407 の DMA2 38 要求（en では DMA1、zh では DMA2 になって対にならず reference 76 行） | 資料→ツール | ✅ **解決**（2026-09-04、en 版 RM が mirror に追加された日）。`CAPTION` に `图|Figure` を足した。図の題は既存の `CAPTION_TABLE`（「映射表」/「mapping table」）で弾くので図は表にならない。全 RM bundle を走査して `Figure … mapping table` は V407 en の 2 件だけ——他 family の出力は byte 不変。V407 は 73 行が zh+en の confirmed に戻る。誤植そのものは台帳に記録 |
| F-60 | CH32V407/V467 の **`FSMC_NADV` の remap 格子の読みが zh 版と en 版で割れる**。表10-40 は zh/en とも「`FSMCEN=0` も `=1` も PB7」だが、en 版は表がページ跨ぎで見出し無しの断片（p126、先頭行が `NADV PB7 PB7`）になり、`build_all` の格子読みが zh を `remap 1→PB7`、en を `remap 0→PB7` と読む | `remap_routes` 2 行（`afio-fsmc-remap,1,FSMC_NADV,PB7` V407/V467）が落ち、`pin_functions` の PB7/FSMC_NADV 6 型番が confirmed→**conflict**（`!rm-remap-grid(=remap-0)`） | ツール | ✅ **修理済み**（2026-09-10）。原因は**見出しを読めない表が前の格子を終わらせていなかった**こと。`extract_remap` は `read_header` が失敗した表を黙って飛ばすので `pending`（直前の格子の列→field 対応）が生き残り、**その表の続き断片が前の格子の field に付く**。V407 の表10-40（FSMC）は列見出しが `FSMCEN=0` で `*_RM=値` の形ではないため読めず、次ページの見出し無しの断片25行が直前の `ADC2_ETRGREG_RM`（ADC のトリガ選択）に付いていた——`A16 PD11` から `FSMC_NADV PB7` まで ADC の経路として出ていた。**表題を持つ表は前の格子を終わらせる**（続きの断片は表題を持たない）ようにし、`is_header_row` でも終わらせる。全corpus実測で**偽の経路82件が消え、増えた経路は0**（V407.en 52・V407.zh 28・FV2x.en 2）。結果: `remap_routes` 4,836 → **4,838**（落ちていた `afio-fsmc-remap,1,FSMC_NADV,PB7` のV407/V467 が戻った）、`pin_functions` の6行が conflict → **confirmed**、`index/pinout` の同じ6行が**偽の `remap-0` から `remap-1` へ**（索引は格子を採る側なので、公開している経路が間違っていた）。conflict 総数 191 → 185 |
| F-61 | **選択ビットが `*_RM` でない remap 格子を読み飛ばしている**。列見出しが `FSMCEN=0`/`DVPEN=1` のような**周辺の有効化ビット**や、`SDIOEN=1&ETHMACEN=1` のような**論理積**で、`COLUMN_HEADER`（`*_RM\d?=値`）に当たらない | **全corpus実測（2026-09-15）で16表。2026-09-16 に測り直して14表・17 signal・110行** | ツール | ✅ **解決**（2026-09-16。案 C）。以下は経過。<br>**(1) 修理した**: `read_header` が「1列でも読めないと表ごと捨てる」のを**読めない列だけ `None` にする**に変えた。CH32V407 の DVP/SDIO は3列中2列が普通の `*_RM` で、`extract_remap` の経路が 374 → 424（zh/en 対称・消失0、版面の表10-42/10-43 と全件照合）。併せて `1DVP_RM` という在りもしない field を直した（`DVPEN=1DVP_RM=0` の `1` を巻き込む正規表現の誤り）。<br>**(2) 読んでも何も増えない**: `CH32V407RM` の FSMC 格子（`FSMCEN=0 默认映射｜FSMCEN=1 重映射`、zh 18行）は**18行とも2列が同じ pad**——「FSMC の pad は動かない」と書いているだけで、経路の情報を持たない。`复用功能｜默认映射` の1列だけの表（6行）も既定の pin 配置そのもの。<br>**(3) 残るのは6行で、これは schema の概念が要る**: `CH32FV2x_V3xRM` の4表で列が実際に違うのは`FSMC_NADV PB7→PD2`・`DVP_D5 PB6→PB3`・`SD0 PC8→PB14`・`SD1 PC9→PB15`・`I2S3_MCK PC7→PA8`・`I2S3_SD PB5→PA9` の6行だけ。**条件が入れ子**（`SDIOEN=1` が `SDIOEN=1&ETHMACEN=1` を含む）なので、`(値→pad)` の平らな対応では同じビット並びに2つの pad が付く——「より限定的な条件が勝つ」という優先順位の概念が要る。`remap_fields` の selector は AFIO の書き込める field を前提にしていて、RCC の有効化ビットを selector にすると consumer が `GPIO_PinRemapConfig` で書こうとする。**新しい概念を足すかは consumer と決めること**。なお `SD0`/`SD1` の2行はpad セルが `PB1`+`4` に割れてもいる（その表の列境界の問題）。<br>**(4) 2026-09-16、ユーザーが案 C（新しい表）を選んだので解決した。** `evidence/pin_conditions.csv`（110行・6 series・confirmed 96／reference 14）と `pipeline/extract/rm/extract_pin_conditions.py` を新設。1行が `(series, signal, condition, pad)` で、`condition` は資料の綴りの連言（`SDIOEN=1&ETHMACEN=1`）。**項が全部成り立つ行が効き、項の多い行が勝つ**——入れ子はこれで解ける。selector には置かないので consumer が `GPIO_PinRemapConfig` で書こうとすることもない。<br>**測り直したら (3) の「6行」は足りなかった**: 対象は2文書14表で、pad が条件で動く signal は `CH32FV2x_V3xRM` に8つ（`FSMC_NADV`・`DVP_D5`・`SDIO_D0`・`SDIO_D1`・`SPI3_NSS`・`SPI3_MOSI`・`I2S3_MCK`・`I2S3_SD`）、`CH32V407RM` に9つ（`FSMC_D4`・`FSMC_NADV`・`DVP_D2`・`DVP_D3`・`DVP_D5`・`DVP_D10`・`SDIO_D0`・`SDIO_D1`・`SDIO_D6`・`SDIO_D7`）あった。(2) の「V407 の FSMC 格子は18行とも2列が同じ pad」も**続き断片を見ていなかった**——`D4` は `PE7`→`PC4` と動く。<br>**列割りが壊れる表はセル文字列ではなく字形の位置で読む**（見出し列の x 範囲 × 行の帯）。`CH32FV2x_V3xRM.zh` の表10-44 は `PB14` がセルの中の在りもしない縦罫で `P`／`PB1`／`4` に割れ、表10-46 の `PA8` は3列目に落ち、表10-42 の見出しは `&RB_UC_RS` で切れていた——字形から読むと全部揃う。<br>**読めない表は1つ残る**: `CH32FV2x_V3xRM.zh` の表10-45（SPI3）は罫線が中央1列しか囲っておらず行ラベルも2列目も表の外。SPI3 の4行は英語版だけの `reference`。<br>**pin 表が裏付ける行だけ出す**（RM は family 単位なので、そのままでは SDIO も DVP も無い CH32V203/V208 に同じことを言う）。裏付けは signal ごとに全部か無か——片方の pad だけ在るときに在るほうだけ出すと選択肢が1つの表になる（`CH32V467` の `FSMC_D4` で実際に出た）。落ちたのは 42 行。<br>検査は `check_tables.pin_conditions_sane`（条件の形・同じビットの重複・`(series, signal, condition)` の一意・**1 signal に条件2つ以上**・pin 表の裏付け）。3通りに壊して落ちることを確認した。<br>**datasheet の注記（`curated/errata.csv` の `v30x-*-default-map` 6件）が同じことを散文で言っていて内容は一致する**が、出所としてはまだ結んでいない。注記を読む経路を足せば裏が2重になり、格子が書いていない**批号の範囲**も機械可読になる（次の仕事） |
| F-62 | **`CH32H417DS0` の英語版が I2C の容性負荷を `400,` と刷っている**（`C_b` の Standard I2C の最大値。中文版は `400`）。値の末尾のコンマは値の一部ではないので落とす（全corpus実測でこの1セルだけ）——落とさないと `reads_as_value` に掛かって行ごと消え、H417 の Standard I2C の容性負荷が失われる | 1セル | 資料 | ⬜ **記録のみ**（2026-09-10。版面を描画して誤植と確認。抽出側は末尾のコンマを落として読む） |
| F-63 | **`CH32V006DS0` の英語版が `V_PVDhyst` を `5 / 20 / 6 mV` と刷っている**（typ が max より大きい）。中文版は `60` で、兄弟の `CH32V002` も `5/20/60` なので**英語版が 0 を落とした誤植** | 1行（すでに `conflict` で両論を持つ） | 資料 | ⬜ **記録のみ**（2026-09-11。版面を描画して確認。`check_tables.ordered_values` の`KNOWN_UNORDERED_VALUES` に名前で固定した） |
| F-64 | **同じ pad・同じ signal で AF 番号だけが食い違う zh/en の差が `conflict` にならない**。`pin_functions` の鍵が `route`（＝`af-N`）を含むため、`PE14 LTDC_CLK af-13`(en) と `af-14`(zh) は**別の行**になり、どちらも `reference` で並んでいた | 23組（`CH32H417DS0` のみ。英語版がまだ改版されていないため） | ツール | ✅ **2026-09-15に修理**（`extract_pin_tables.pair_dissent`）。**signal を先に合わせ、名前で当たらないものだけ route で当てる**——機能の identity は名前のほうで、AF 番号はその値だから。route を先に見ると zh の `LTDC_CLK(AF14)` が en の `SDRAM_A3(AF14)` と当たって在りもしない食い違いになる（中文版 V1.9 は `LTDC_CLK` を AF13→AF14、`SDRAM_A3` を AF14→AF15 と**それぞれ1つ繰り上げた**だけ。両版のセルを読んで確認）。出すのは原典（中文版）の読みで、英語版の言い分は `basis` に `+!pin-table:en(=af-13)`／`+!pin-table:en:signal(=QSPI2_SIOX0)` で残す。**中文版が正しいことは版面で裏が取れる**——英語版のままだと `QSPI2_SIOX0` が `PB11` と `PB13` の**両方**に af-11 で載る（zh なら PB11〜PB14 が SIOX0〜3 の連番）。`index/conflicts` 185 → 208 行 |
| F-65 | **目録の自動更新が凍結台帳を同じcommitに入れていない経路がある**。`catalog/toolchains.csv` が origin の自動commit `fdb0e20`（update tool versions）で書き換わり、台帳が置いていかれた。**次に正本を触った人のcommitが赤くなる**（実際に 2026-09-15 の資料取り込みで混ざり、取り込みが動かした表と区別する手間が要った） | 1表 | ツール | ✅ **2026-09-15に修理**。`toolchains.yml` に `check_baseline.py --record` を足し、commit に `pipeline/baseline/tables.csv` を含めた（`update.yml` が `catalog/documents.csv` に対して既にやっていたのと同じ形）。**同じ抜けを機械で捕まえる `check_tables.workflow_ledger` を新設**——正本の置き場（か `-A`）を `git add` する workflow は `check_baseline.py --record` を走らせること。正本を commit する workflow は2つだけと掃いて確かめ、両方外して落ちることも確認 |
| F-66 | **`remap_routes` の `basis` が、実際に効いた出所を言っていない**。`build_remap` は経路の `basis` を **`value == 0` かどうかだけ**で決めていて、既定値の行は`candidates(datasheet-pin-table-default:en)`、それ以外は一律`candidates(datasheet-pin-table+rm-remap-grid:en)` を名乗っていた | `CH32X035RM`・`CH32V205RM`・`CH32X315RM` は zh/en とも remap 格子から**0経路**なのに、CH32X035 の234行のうち186行が `rm-remap-grid` を名乗っていた（2026-09-15実測） | ツール | ✅ **2026-09-15に修理**。経路ごとの出所を `build_candidate.route_sources` が記録し（`selection.sources`）、`build_remap` がそれで `basis` を組む。**格子の行ラベルが裸のときは pin の signal の末尾として引く**——`SDIO_RM` の格子は `CK`・`SD0` と書き、pin 表は `SDIO_CK`（全corpus実測: 格子経路1,637のうち207が裸）。同じ pad・同じ値のときだけ見るので取り違えない。<br>**行は1つも動かず `basis` だけが1,611行**——`rm-remap-grid` を**外した**のが578行（格子が言っていない。X035 の186行を含む）、**足した**のが1,033行（既定値の欄を格子も書いていた。`SDIO_RM=0` の列など）。格子を名乗る series から**X035（186行）と X033（66行）が消えた**——V205 はそもそも経路0行、X315・X305 は1行だけで元から格子を名乗っていなかった（**5つ挙げていたのは誤りで、2026-09-15の監査で訂正**） |
| F-67 | **`remap_fields.csv` の `basis` が固定文字列で、格子を持たない family でも `rm-remap-grid` を名乗る**。F-66 で経路表は直したが、フィールド表の `FIELD_BASIS`/`MANUAL_BASIS` は `build_remap.py` の定数のままだった | 287行中**22行**（CH32X035 10・CH32X033 10・CH32X315 1・CH32X305 1。2026-09-15の監査） | ツール | ✅ **同日に修理**。候補側で**格子と説明文を分けて数え**（`grid_values_of`／`described_values_of`。混ぜた集合を「RM remap格子」と呼んでいたのが根）、selector ごとの出所を `sources` に載せて `build_remap` がそれで組む。格子を持たない series で格子を名乗る行は **22 → 0**。行は1つも動いていない |
| F-68 | **`remap_routes` の `basis` が、格子が言っているのに言っていないことにする**（F-66 の直しが狭すぎた）。格子は `SD0`・`B[0]`・`PORT9` と書き、datasheet の pin 表は `SDIO_D0`・`LTDC_B0`・`UHSIF_PORT9` と書くので、(signal, pad) が結び付かない | **336行**（2026-09-15の監査）: `SDIO_D0` と `SD0` 32・`LTDC_G4` と `G[4]` 96・UHSIF の PORT22以降 26・`ETH_MII_RXD0` と `ETH_RXD0` 38・pad の綴り（`PC14-OSC32_IN` と `PC14`）86・`T2CH1ETR` と `TIM2_CH1`＋`TIM2_ETR` 58 | ツール | ✅ **解決**（2026-09-15 に大半、2026-09-16 に残り。ADC は F-73 待ち）。**あいまい照合ではなく語彙**で直した——末尾一致でも `canonical_signal` でも揃わないので、`extract_remap.qualify_grid_signal` に **field ごとの周辺名**を書いた（`DVP_RM`→`DVP`、`SDMMC_RM`→`SDMMC`、`UHSIF_PORT_RM`→**`UHSIF`**、`LTDC_RM`→`LTDC`＋括弧を落とす、`SDIO_RM`→`SDIO`＋`SDn`を`Dn`に）。5件とも pin 表の綴りと突き合わせて確かめた（`SDMMC_SDCK` は pin 表もそう綴る）。裸の行ラベルは **0件**になり、`remap_routes` の **128行**が格子を名乗るようになった（行は1つも動いていない）。<br>**残るのは3種**——`ETH_RXD0` と `ETH_MII_RXD0`/`ETH_RMII_RXD0`（MII と RMII のどちらを指すのかを原文で決める必要がある）・pad の綴り（`PC14-OSC32_IN` は封装名つきで、比較の正規化を pad 側に足す話）・`T2CH1ETR`（1つの pin 機能が格子の2行に対応する）。いずれも「同じものか」を原文で裁定してからでないと入れられない。<br>**2026-09-16、残りを裁定して 193 行を直した**（`remap_routes` の行は1つも動かず、`basis` だけが増えた。失った出所は0。`rm-remap-grid` 193・`rm-field-description` 169）。<br>**pad の綴り 82行**: pin 表は pad に別の機能を継ぎ足して刷り（`PA0-WKUP`・`PC13-TAMPER-RTC`・`PC14-OSC32_IN`・`PC15-OSC32_OUT`）、格子は港とピン番号だけを書く。全corpus実測: `-` を含む pad は6綴りで5つがこの形、残る `VREF-` は `-` が名前の一部（港+番号で始まらないので当たらない）。`signal_vocabulary.port_pin`。<br>**合成名 67行**: `TIM2_CH1_ETR`／`T2CH1ETR` は格子の `TIM2_CH1` と `TIM2_ETR` の2行に当たる。原文の裏: `CH32V003RM` 表7-9 は両者を**4列とも同じ pad** に置き（PD4/PC5/PC1/PC1）、pin 表は同じ pad に `T2CH1ETR` を1つ置く。`signal_vocabulary.combined_parts`。<br>**`LPT_INn` ↔ `LPTIM_CHn` 6行**: `CH32L103RM` 表10-15 は `LPT_IN1`=PB12(値0)/PB5(値1)・`LPT_IN2`=PB13/PB7、pin 表は `LPTIM_CH1`=PB12(default)/PB5(remap-1)・`LPTIM_CH2`=PB13/PB7 で**完全に一致**。同じ表の `LPT_ETR`/`LPT_OUT` は pin 表も同じ綴りなので寄せる必要が無い。`signal_vocabulary.ROLE_ALIAS`。<br>**ETH の接口名 38行**: 格子は `ETH_RXD0`、pin 表は `ETH_MII_RXD0`／`ETH_RMII_RXD0`。`CH32FV2x_V3xRM` 表10-41 の `ETH_RXD0` は `ETH_RM=0`→PC4・`=1`→PD9 で、pin 表はその PC4 に MII と RMII の default を、PD9 に両方の remap-1 を置く——**一緒に動く**。**RGMII は外した**（同じ PC4 に `ETH_RGMII_TXD1` が居るが `remap-1` の行を持たず、`ETH_RM` で動く裏が資料に無い）。`signal_vocabulary.interface_stripped`。<br>**残るのは ADC のトリガ 28行だけで、それは F-73（資料の食い違い）待ち**。当たらないまま残る 25 行は**当たらないのが正しい**——ETH の RGMII 15行（役割名が違う）と `SPI3_MOSI`↔格子の `SPI3_NSS` 3行（別の signal）、`ADC_IN4`/`A4` 7行（入力チャネルでトリガではない） |
| F-69 | **RM の「レジスタ説明文」を `basis` が名乗れない**。`build_candidate` は説明文由来の経路を `_source == "description"` と印を付けているのに、`route_sources` は格子しか見なかった | **362行**（CH32X035 166・CH32X033 71・CH32V407 60・CH32V467 59・L103/M103 6。2026-09-15の監査） | ツール | ✅ **同日に修理**。`rm-field-description` を語彙に足し、経路と field の両方で名乗る。`remap_routes` の3,429行が説明文を根拠に挙げるようになり、**CH32X035 の166行**は格子ではなく `R32_AFIO_PCFR1` の説明文を指すようになった。行は1つも動いていない |
| F-70 | **`CH32L103`/`CH32M103` の CAN 重映射の格子が `USART1_RM` として取り込まれている**。表10-22 の列見出しが値だけ（`00｜10｜11`）なので `read_bare_header` が行ラベル `TX`/`RX` から周辺名を引き、`signal_vocabulary.split('TX')` が既定で `USART1` を返す | 偽の `USART1_RM` grid 経路6件（2026-09-15の監査） | ツール | ✅ **同日に修理**。**表題が名乗るならそれを周辺名にする**（`caption_peripheral`）。全corpus実測: 値だけの見出しの格子は22表で、表題と行ラベルが食い違うのは**この1表だけ**。`canonical_field` が `CAN1_RM` と `CAN_RM` を同じに畳むので selector は変わらない。併せて中文版の格子経路が 195 → 211 に増えた（表題から周辺が決まり、行ラベルでは決まらなかった表が読めた） |
| F-71 | **ページ境界で割れた rowspan セルの続きが、既に出した行へ戻らない**。`CH32X035DS0.en` V2.3 で版面のページ割りが変わって2か所で出た——(1) 表3-5 の `T_S_vrefint` の項目名が p.26 で切れ、続きの `reading the internal reference voltage` だけを載せた断片が p.27 にある。`operating_rows.read_edition` は続きを `param` に繋ぐが、**p.26 の行はもう出した後**なので `ADC sampling time when` のまま出る。(2) 表3-7 （Sleep の消費電流）が p.27/28 をまたぎ、条件の rowspan セル `Runs on the high-speed internal RC oscillator (HSI). Uses HB prescaler to reduce the frequency.` が割れた。`extract_low_power.fold_page_continuations` は繋ごうとするが `_continues` が「上が `.` で終わっていれば別物」で止まる（同一ページ内で新しい条件行を誤って繋がないための歯止め） | operating_conditions 43行（条件30・項目名12・重複解消1。実測は X035 だけでなく V20x_30x・V103・V407・H417・L103・M007/V007・V002・V004・V203・V205・V208 にも及んだ） | ツール | ✅ **同日に修理**。`_continues` は綴りの見分けなので、**続きなのに続きに見えない**形は取れない（上が `.` で終わり下が大文字で始まる）。ページ境界に限って綴りに拠らない2つの根拠を足した（`fold_page_continuations`）——(1) **値を1つも持たない行は行ではない**ので、非空セルは上のセルの尻尾しかありえない（`Supply current in`＋`STOP mode 2(2)`、`只开启`＋`LSI`）、(2) **まだ閉じていない rowspan のセルはページをまたぐ**——項目名の列が続きだと分かった行では、上のセルが2行以上に跨っている条件列も続き（`F = 8MHz HCLK` のような行ごとの条件は跨っていないので当たらない）。併せて `operating_rows` が、断片の1行目で項目名を繋いだときに**前のページで既に出した行へ書き戻す**ようにした。全corpus実測: `_continues` の拒否は62回あって**間違っていたのは4件だけ**（残りは `F = 48MHz HCLK`／`F = 24MHz HCLK` のような本物の別行）。`CH32V003` の40行は `Uses **A**HB prescaler` と綴りが違うだけで欠けていない。直った43行は**全部が欠けの補完**で、値の取り違えは無い |
| F-72 | **`curated/errata.csv` の `v30x-*-default-map` 6件が `CH32V317` を名指していない**。datasheet の表題は `CH32V303/305/307/317数据手册` で、注記はseries を限定せず批号だけで区切っている。`CH32V317` の pin 表は `SDIO_D0`（PC8/PB14）と `DVP_D5`（PB6/PB3）の両方の pad を載せているので、少なくともこの2件は V317 にも効くはず。ただし同じ文書由来の `v30x-vio-min-1v2` は V317 を**含んで**いるので、除外が意図的かもしれない | — | 資料 | ✅ **変更不要**（2026-09-16 に原文で裁定）。**除外は正しい**——datasheet は V317 に**別の pin 表と別の注記**を与えていて、そちらには批号の句が無い。表3-1（`CH32V303/305/307引脚定义`。zh p.24-34／en 〜p.41）の注7〜12 は批号の条件つき、**表3-2（`CH32V317引脚定义`。zh p.35-43／en p.42-50）の注8・注9 は条件なし**（`当寄存器RCC_HBPCENR的bit[14]ETHMACEN=1与bit[10]SDIOEN=1时、SDIO_D0和SDIO_D1默认映射自动改到PB14和PB15。` だけ。zh/en とも）。表3-4（zh p.45-49／en 〜p.55）の注が批号つきなのは、その表が前置きで**「下表中的引脚功能描述针对的是所有功能，不涉及具体型号产品」**と断っている型番非依存の表だから。型番ごとの表が V317 について条件なしと書いている以上、`v30x-*-default-map` の `condition` を V317 に付けると**資料が課していない制限を足す**ことになる。<br>V317 の注記が SDIO_D0/D1 と DVP_D5 の2件だけなのも表3-2 と整合する——FSMC_NADV は表3-2 に無く、I2S3_SD/I2S3_MCK/SPI3_MOSI は変更先の pad（PA9/PA8/PA15）を表3-2 が載せていない。<br>`pin_conditions` の V317 3行が `errata` 空なのは「ロットの条件は記録されていない」という意味で、これが正しい読み。`CH32V407`/`CH32V467` の4行ずつも同じ——`CH32V407DS0` の注記には批号の条件がそもそも無い |
| F-73 | **`CH32M030` の `ADC_ETR` の既定 pad を RM と datasheet が逆に書く**。RM 表6-15（`CH32M030RM.zh` p.55／`.en` p.62）は `ADC_ETRGIN_RM=0 默认映射`→`ADC外部触发转换与PB6相连`、`=1 重映射`→`…与PA14相连`。datasheet の pin 表（`CH32M030DS0.zh` p.20／`.en` p.25-26）は PA14 に `ADC_ETR`（接尾辞なし＝既定）、PB6 に `ADC_ETR_1`（`_1`＝AFIO の値1）を書く。**zh/en とも各資料の中では一致**しているので版の食い違いではなく**資料どうしの食い違い**。`ADC_ETRGIN_RM` は1ビットなので「どちらかが既定」しか有り得ず、両立しない | 1 signal・2経路。併せて ADC のトリガ格子 28 行が `basis` に `rm-remap-grid` を名乗れない（F-68 の残り） | 資料 | ✅ **解決**（2026-09-16。ユーザーが案 B を選んだ）。**`remap_routes` に `conflict` を導入した**——他の証拠表と同じ作法で、片方に寄せず両論を残す。値は pin 表を保ち、格子の言い分を `basis` に `!rm-remap-grid(value=0)` と書く（`build_remap.route_basis`）。`build_conflicts.ASSERTS` に `remap_routes: value` を登録したので `index/conflicts.csv` が `alternative` に格子の値を持つ（207 → 208 行）。<br>併せて文章の行ラベルを繋いだ（F-68 の残り）——**どちらのトリガかは field が言っている**ので文を読まずに決める（`extract_remap.GRID_PROSE_SIGNAL`。`ADC1_ETRGREG`→`ADC1_RETR`・`ADC1_ETRGINJ`→`ADC1_IETR`・`ADC1_ETRGIN`→`ADC1_ETR`）。27 行が格子を名乗り、1 行が `conflict` になった。同じ pad に居る `ADC_IN4` は入力チャネルなので当たらない。<br>**訂正の歯止めを2つ足した**（`build_candidate`）: 格子の値を採る訂正は、(1) pin 表が同じ (signal, 値) を別の pad に与えているとき、(2) **格子が pin 表の言う値を別の pad に置いているとき**——どちらも「pad ごとの誤り」ではなく**対応そのものの食い違い**の印——には効かない。(2) は封装に依らないのが要点で、`CH32M030G8R7` は PA14 を封装していないので (1) では見えない。実測: 訂正は 13 → 12 になり、残った 12 は全部 `CH32V103` の TIM3（pin 表が `remap-1` と書くのに格子が値1を使わない＝0/2/3 だけ、という従来からの正しい訂正）。異論は 5 SKU 全部に付いた。<br>検査 `check_tables.remap_conflicts`: `conflict` は異を唱えた出所と値を `basis` に書いていること・印と確度が両方向で揃うこと・**異論の値が採った値と違うこと**。3通りに壊して落ちることを確認した |
| F-74 | **`condition`・`parameter` の添字が基底から離れたまま残る**。版面は記号の右下に小さく添字を刷るので、セルの文字列にすると読み順が「基底 → … → 添字」になる（`F = 16MHz HCLK`・`Input V /2, DDA C = 50pF`。式として読めない）| operating_conditions 1,461 行（2026-09-16 の実測。**離れたまま残る行 0・下線なしの綴り 0** になった）| ツール | ✅ **解決**（2026-09-16）。3段。(1) **綴りで戻せる形**を戻す（値の後ろ・`=` の手前・その間に脚注が挟まる形・`=` と値の間）。(2) **記述の欄を converter の綴りから読む**——`text_split`（版面が割ったまま）ではなく `text`（converter の下付き結合）。`extract_low_power` は `join_fragments` が格子を2つ返して記述の列だけ入れ替え、`operating_rows` は `fill_rowspans` の中で同じことをする。**役割が決まった列だけ**に限るのが要点——限定しないと `I⏎DD` が `IDD` になって `KEEP` に落ち **128 行が消えた**（一度踏んだ）。記号・値・単位は `text_split` のまま。(3) **綴りを揃える**——converter の結合は下線を持たない（`VDDA`）が、この表は下線形が正（実測 1,759 対 67）。<br>**歯止めはどの段も同じ**: `<記号>_<添字>` がこの表のどこかで実際に使われている綴りのときだけ動かす。行数 3,940 → 3,939 で、減った1行は**同じ事実が2通りに壊れていた重複の解消**。値・記号・単位・確度は不変。<br>**`F_V5F` 84箇所・`F_V3F` 76箇所（計100行）は動かさない**——CH32H417 の2つのコアの名前で、綴りがこの壊れた形にしか出てこない |
| F-75 | **`remap_fields`/`remap_routes` の `basis` が版の印を `:en` で決め打ちしていた**。`build_candidate` は application manual の zh と en を**両方読んでプールする**（全11 RM が両版ある）のに、末尾の印は常に `en` だった——中文版しか言っていない経路も `en` を名乗る | 実測: 説明文由来の経路は zh のみ 503・en のみ 465、格子由来は en のみ 29（2026-09-16）| ツール | ✅ **同日に修理**。索引を `(signal, pad) → {値: 版の集合}` に替え、`route_sources` が `editions=True` で「出所 → その出所が言っている版」を返せるようにした。`basis` は述べた版を書き、manual が述べていない行には印を付けない（`candidates(datasheet-pin-table-default)`）。`remap_fields` からも同じ理由で `:en` が消えた |
| F-76 | **`CH32V006K8U6`（-40..85℃ の QFN32）を datasheet が名指していない**。実機・WCH の EVT・probe-rs の3つが名前を知っているのに、`index/products.csv` の出所である**比較表と订购信息だけが書いていない** | 1 型番。**全corpus（34文書・両版）で `CH32V006K8U` の綴りは `K8U7` だけ**（`CH32V006DS0` の zh/en に5回ずつ）で `K8U6` は 0 件——抽出の取りこぼしではない | 資料 | ✅ **解決**（2026-09-16。ユーザーが「実機があるので追加して」と裁定）。**資料側の穴は残るが、目録は出荷されている製品に追いついた。**<br>**出所は4つあった。** (1) **WCH の EVT の project**——`wui_demo.wvproj` と `.template` の `MCU=CH32V006K8U6`。EVT 全体で `CH32V00[567]` の完全な型番はこれ1つで、`K8U7` は EVT に出てこない。(2) **EVT の device header のコメント**（`evt_variants` が拾っていた）。(3) **実機**——`CH32V006K8U6-EVT-R0` が chip_id `0x00600620`（[7:4] を伏せて `0x00600600`）・flash 63488・uid `f799abcd5fc7bc61`。(4) **probe-rs 0.32.0** のターゲット一覧。回路図 `EVT/PUB/SCHPCB/CH32V006K8U-R0` は温度接尾辞を落とす綴りなので両グレードを指す。<br>**入れ方**: `build_tables.evt_only_rows` が EVT の project が名乗る**完全な**型番を拾い、**末尾の温度グレードの桁だけが違う兄弟が正本に在るときだけ**行を作る。他の列はその兄弟から来る（`rule:pn-temp-grade-sibling`）。**実測で裏づけた規則**——末尾1桁だけ違う組は6つあり、**両方の桁がグレード（6/7）の5組は他の列が完全に一致**する。残る `CH32M030C8U3`/`C8U7` は `3` がグレードではなく封装の変種で封装が実際に違うので、両方の桁がグレードであることを条件にした。歯止めが効いていることは同じ走行で確かめられる——`CH32V307RVT6` は10以上の `.template` が名乗るが資料のどこにも無く兄弟も無いので、報告して捨てている。<br>**行**: `CH32V006K8U6,CH32V006,CH32V006,QFN32,63488,8192,31,-40..85C`。確度は`part_number` confirmed（`evt:project`＋`silicon:wch-linke`）・`package` confirmed（兄弟＋`rule:pn-letter` の検査）・`flash_bytes` confirmed（兄弟＋実測）・`series`/`sram_bytes`/`gpio_count`/`temperature` reference。実測は `curated/parts-measured.json`（R-27 の `debug-data-measured.json` と同じ流儀）。**この file だけでは行を作らない**——WCH の資料が名乗っていることが先。<br>**pin も付いた**（`extract_pin_tables.resolve` に段を1つ足した）。引脚定义の表は`CH32V006引脚定义（除CH32V006F4U6以外）` と **series 全体**を表題にしていて、QFN32 の列がたまたま 105℃ グレードの綴りで見出しを持っているだけ（グレードを落とした `CH32V006E8R` の列は既に両グレードが読んでいる）。**見出しの型番の封装がこの型番と同じ列が丁度1つで、表題が除外していない**ときだけ採る。pins +33・pin_functions +291 で、**どちらも `CH32V006K8U7` と1バイト違わず、既存の行は1つも動いていない**。<br>**ピン配置図は主張しない**——図の見出しは `CH32V006K8U7` としか刷られていないので `figures.csv` に行は無く、`figures_sane` の被覆はデータシートの表が載せる型番だけを見るようにした。<br>**動いた数**: products 103→104・pins 4,563→4,596・pin_functions 28,448→28,739・`index/pinout` 24,947→25,207・`index/parts` 103→104・`part_number_count` 26→27・series CH32V006 7→8・packages QFN32 8→9。**ほかに2つ自動で埋まった**——`device_ids` はch32-data の伏字 yaml（`CH32V006x8x6`）が展開して 71→72 になり、その値 **`0x00600600` は実機の実測と一致**した（第三者DBと実機が独立に一致）。`eval_boards` の `CH32V006K8U-R0` は両グレードを指すようになり、`evt_variants` は 56→57 |
| R-25 | consumerからの表の追加依頼3件（2026-08-25受領） | — | 依頼 | ✅ 2件実装・1件は回答（`route`の`main`/`default`を文書化）。[記録](worklist-archive.ja.md) |
| R-26 | consumerからの追加テーブル依頼4件＋参考1件（2026-08-25受領） | — | 依頼 | ✅ **全5件実装**（2026-08-25）。[記録](worklist-archive.ja.md) |

### F-11 WCH-Link系ファームウェアの版番号 ✅ 解決（2026-08-29）

**`wchlink.wcfg` の数は `major*10 + minor`**（major はこれまで観測した全個体で 2）。
`CH549Ver_RV=32`→2.12、`CH32V307Ver=42`→**2.22**。

調査時に立てた `major*10+minor` という読みは**最初から正しかった**。当時これを
否定したのは「42 は 2.22 になるが手元の LinkE は 2.12」という理由だったが、
**その LinkE が古かっただけ**だった。最新版で強制更新した個体は 2.22 を名乗る。

#### 裏づけ1: WCH のライブラリ

`libmcuupdate.so` の `McuCompiler_GetDeviceVersion` は、応答
`82 0d 04 <major> <minor> <type> <mode>` から数を作る:

```
eax = major<<4 + minor ; cmp eax,0x2f ; jg 枝B
枝A:  major*10 + minor          （10進）
枝B:  major*16 + minor - 12     （16進-12）
```

**major=2 では2つの式が一致する**（枝A=20+minor、枝B=32+minor-12=20+minor）ので、
実質 `20+minor`。2.22 → 54>0x2f なので枝B → `54-12=42` = `CH32V307Ver`。

**MounRiver Studio の表示関数は当てにならない。** `extension.js` の
`w(e)`（`12+e` を16進2桁にして上下の桁を major/minor と読む）は
**minor が16以上だと壊れ**、42 を「3.6」と表示する。比較の両辺が同じ関数を通るので
WCH の UI 上は破綻しないが、表に載せる値としては使えない。

#### 裏づけ2: 実機5通り（`tools/read_link_version.py`）

`81 0d 01 01` を投げるだけでターゲットには触らない。RV は EP 0x01/0x81、
DAP は 0x02/0x83 で**問い合わせも応答も同じ形**。

| 個体 | type | モード | 応答 | 版 | wcfg |
|---|---|---|---|---|---|
| `434A124C5596` | 1（CH549） | RV | `82 0d 04 02 0c 01 00` | 2.12 | `CH549Ver_RV=32` ✓ |
| `F90E8F067DFD` | 18（LinkE #1） | RV | `82 0d 04 02 0c 12 00` | 2.12 | 古い個体 |
| `FC928F068181` | 18（LinkE #2） | DAP | `82 0d 04 02 0c 12 01` | 2.12 | 古い個体 |
| `FC928F068181` | 18（**同一個体**） | RV | `82 0d 04 02 0c 12 00` | 2.12 | モードで変わらない |
| `0A388F068F0B` | 18（LinkE #3） | RV | `82 0d 04 02 **16** 12 00` | **2.22** | `CH32V307Ver=42` ✓ |

#3 が決め手。**WCH-LinkUtility 3.00（6月付のファーム同梱）で強制更新した純正 LinkE**が
2.22 を名乗った。`CH32V307Ver` を LinkE に結びつける MRS の読み替え
（`"CH32V305Ver"===n&&(n="CH32V307Ver")`）は**正しかった**。

`evidence/link_firmware.csv` に `reported_version`（wcfg からの復号）と
`measured_version`（実測）を持たせ、両者が食い違えば `conflict` にする。いまは全一致。
**これで「あなたのは古い」が言える。**

#### 更新の落とし穴（WCH-LinkUtility）

**繋いだだけでは更新ダイアログが出ない**（ある程度新しいと黙って通る）。
`Synchronize Current WCH-Link Firmware` を選んで強制更新する必要がある。
そして **複数の LinkE を挿していると、選択中のものではなく一覧の一番上が更新される**。
この調査で 2.12 のままだった2個体はこれに当たっていた可能性が高く、
「`CH32V307Ver=42` は LinkE のものではないのでは」と一度誤った結論に傾いた原因でもある。
**更新する個体だけを挿し、`tools/read_link_version.py` で上がったことを確かめる**こと。

#### 分かったついで

- 応答6バイト目は device 型（1=CH549 / 18=LinkE。`minichlink` の分岐とも `extension.js` の `g()` とも一致）
- 応答7バイト目はモード（RV=00 / DAP=01）。`libmcuupdate.so` が `uCurLinkMode` に入れる
- **モードを変えても版もシリアルも変わらない**（同一個体で確認）。変わるのは PID（`8010`↔`8012`）と EP だけ
- CH549 だけが RV/ARM で別ファームを持ち、wcfg も `_RV`/`_ARM` に分かれる

### F-6〜F-8 資料側で決まらないもの（記録のみ）

- ~~**CH32V30xの`I2S3_*` remap-1**~~ → **F-6 は修理済み**（2026-08-28。資料側ではなくツール側だった。
  V407/V467 の格子が同じ `SPI3_REMAP` の下に I2S3 を名指ししているので、周辺の対応
  （I2S3 = I2S モードの SPI3）を語彙に入れて決めた）
- **CH32V30xの`DVP_*`**。CH32V407にはある`DVP_REMAP`がV30xのheaderに無い
- ~~**CH32V003の`AETR`**~~ → **F-8 は修理済み**（2026-08-25。資料側ではなくツール側だった。
  [記録](worklist-archive.ja.md)）

**「資料側」と書いた3件のうち2件がツール側だった**（F-8・F-6）。残る F-7 も同じ疑いで
見直したが、あちらは**穴ではなかった**——V30x の pin 表は DVP を既定機能としてしか書かず、
解決すべき `remap-N` の行が無い。header に field が無いことも datasheet と整合している（F-7 の行）。

**教訓**: 「資料が書いていない」と記録する前に、**同じ事実を別の族の資料が書いていないか**を
見る価値がある。F-6 は V407/V467 の格子が同じフィールドの下に I2S3 を名指ししていたので決まった。

#### 未解決の数は2つあり、**単位が違う**

「未解決は32件だけ」と書いていたのが `index` に対する主張として読めてしまい、
2026-08-28 の監査で「index には52行ある」と指摘された。数え方を分けて書く。

| どこ | 何を数えるか | いま | 何が入るか |
|---|---|---:|---|
| `.cache/candidates/_report.json` の `unresolved` | candidate 1件ごとの function 数（102件の合計） | **0** | F-6 の32が 2026-08-28 に解消して空になった。F-8 の4と F-47 の8も既に解消 |
| `index/pinout.csv` の `remap-N` 行で `selector` が空 | 104型番へ展開したあとの**行数** | **0** | F-51（CH32H417 の `UHSIF_PORT0`〜`2`）が 2026-09-23 に資料側で解けて空になった |

**candidate を通らない事実があるので、前者は後者の部分集合ではありません。** F-51
（CH32H417 の `UHSIF_PORT*_1`）は datasheet の**中文版だけ**が書いた経路で、
candidate は RM 格子と英語版の pin 表から作るので `_report.json` には現れず、
`pin_functions`（両版を別々に読んで突き合わせる）と `index` にだけ出ます。

index 側の数は `KNOWN_SELECTOR_GAPS`（`tools/check_tables.py`）が `(series, signal)`
ごとに持ち、増減どちらでも検査が落ちます。**監査の指摘の本体はこれが無かったこと**で、
数が合わないこと自体ではありませんでした。

`--family`だけで回すと`_report.json`が上書きされてこの数が見えなくなる問題は
2026-08-24に直しました（触ったSKUだけ差し替える。D6の項）。

## G. 表示（viewer と生成 README）

2026-08-29 の外部レビュー（表示面）を台帳にしたもの。**データではなく「選ぶための見せ方」の問題**で、
指摘は全件をコードとデータで確認した（下の「確認したこと」欄が実測）。
G1〜G3 は表示が事実と違うので穴に近い扱い、G4 以降は導線と可読性。

| # | 項目 | 確認したこと | 状態 |
|---|---|---|---|
| G1 | pins.html の series view の Defaults が**先頭型番だけ**を見ている | `defaultsLine` が `r.part_number !== partNames[0]` で弾く。型番ごとに default set が違う series は **21/27**。CH32V006 の先頭品 `D8U7` は default 27行で **USART1 の TX/RX が1本も出ない**（他6品は47行で PD5/PD6）。**同じ穴を `build_readme.py` は塞いである**——`debug_defaults` のコメントが「**1型番だけ見ない**。CH32V006 の先頭品では USART1 が remap にしか出ない」と名指ししていて、viewer 側に反映されていなかった | ✅ **修理済み**（2026-08-29）。`build_readme.debug_defaults` と同じ読み方に揃えた——選択中の**全型番の和**を出し、全品には無い pad に `*` と `<abbr title>` を付け、AF 方式の family は `-` ではなく *none by default* と言う（`-` だと「その機能が無い」に読める）。CH32V006 の series view は「SWCLK/UART がすべて `-`」から `SWCLK = PB3*`・`UART TX = PD5* (USART1); PA7* (USART2)` になり、README の Debug/serial defaults 表と一致する |
| G2 | pin 表が**その型番の周辺一覧ではない**ことが viewer に出ない | pin 表は同じ pinout を共有する silicon の機能の和（datasheet が「所有功能，不涉及具体型号产品」と断っている。`check_counts.py` の前提）。CH32V303CBT6 は `index/capabilities.csv` で `usart` `count=3` だが pin 表には UART8 まで並ぶ。生成 README 13本と pins.html に断り書き **0件** | ✅ **実装**（2026-08-29）。product view に断り書きを出し、生成 README の `## Pin definitions` にも `> [!NOTE]` で同じことを書いた。**型番ごとの薄表示は G12** |
| G3 | org トップの feature 表の `*` が**tag 名に付いていて series に付いていない** | `mark = "\*" if tag in loose else ""` を **tag 名のセル**（`**{tag}**{mark}`）に置いており、文言は「Series marked \*」。55タグ中 **23** に `*` が付き、うち **7タグ（CLOCK・CMP・I2C・OPA・POWER・RTC・USART）は part 確認済みと datasheet 単位が混在**していて、tag 単位の印はその区別を潰す（(tag, series) 637組のうち datasheet 精度は 384組） | ✅ **修理済み**（2026-08-29）。`loose` を (tag, series) にして series 名のほうに `\*` を付けた。文言も「A series marked \* …」に直した。印は 384 個（datasheet 精度の (tag, series) 組数と一致）。例: I2C の行で `CH32X033\*, CH32X035\*` だけが印になり、他11 family は型番単位で裏付け済みだと読める |
| G4 | org トップに **viewer への導線が無く**、主用途の「型番を探す」が後ろ | `_profile.md` に `pins.html` **0件**（family README には8件ある）。節順は mirrors → Find your part → Find by feature → …。型番例は素のテキスト | ✅ **実装**（2026-08-29）。節順を Find your part → Find by feature → **Pin-function viewer**（新設）→ Device documentation mirrors に変え、型番例を viewer への直リンクにした（4つ目以降は `… all N` で series view へ） |
| G5 | 資料由来の**崩れた見出しが表示まで届く**／GPIO 行が重複 | `CH32V003.md` に `General- purpose I/O`・`Advanced- control timer`・`General- purpose timer`、`CH32V307.md` に `Communication interfaces Ethernet`。しかも `General- purpose I/O` は固定行の **GPIO** と値が同一（14/18/18/6） | ✅ **実装**（2026-08-29）。表示側だけを直した（証拠は資料の綴りのまま）。`tidy_label()` が折り返しで割れたハイフンを畳み（`General- purpose I/O` → `General-purpose I/O`）、群の名前自体が分類語でしかない `Communication interface(s)` は葉が普通の英単語1つでも剥がす（`Communication interfaces Ethernet` → `Ethernet`）。GPIO の重複行は **値が全型番で一致するときだけ**落とす（`RESTATES`）——根本原因は F-58。`pins.html` の `leafOf`/`comparisonHTML` にも同じ規則を入れた |
| G6 | 大きい family の README が**選ぶための表になっていない** | `CH32V307.md` は1,064行で、pin map が 178〜996行＝**818行（77%）**。比較表4つ。V307 の比較表は29行あって**差があるのは3行だけ**（GPIO・DVP・FSMC）。Pin definitions の見出しは既に型番リンクだが、Product comparison は素のテキスト | ✅ **実装**（2026-08-29）。(1) 冒頭に**見出しの一覧から作る**ジャンプ行（Choose a part・Pin viewer・Pin maps・Errata・Examples・Documents・Address map。その README に無い節は出さない）、(2) 比較表は**差のある行だけ先に出し**全仕様は `<details>`、(3) 比較表の型番見出しを viewer への直リンクに、(4) `Pinouts`→`Packages & pinout drawings`／`Pin definitions`→`Pin maps & alternate functions`、(5) series が複数ある family は pin map 本体を `<details>` に。**畳まれていない行数**は CH32V307 が 1,064 → **226**、全 family が 260 行以下になった |
| G7 | feature 55種が**選定に効く項目と共通項目を同列**に並べる | **13タグが27 series 全部に付く**（CLOCK・DMA・EXTI・GPIO・I2C・LDO・LOW-POWER・MEMORY・PFIC・POWER・SDI・SPI・TIM） | ✅ **実装**（2026-08-29）。8分類（Connectivity・Analog・Motor and power drive・Display, audio and camera・Memory and storage・Timers・Security・System）に分け、**全 series が持つ15機能は `<details>` に畳んで `every series` と1語で書く**。分類内は覆う series の少ない順（選定に効く順）——**2026-11-04 に、分類の定義に書いた順（種類の近いもの・親子を隣に）へ変えた**。数の順では UART と USART、USB の親子が離れ、行の位置も毎回変わるため。分類に無いタグが現れたら生成が落ちる。**この過程で欠陥を1つ直した**——`USB` は `curated/feature-tags.json` で `parent` が自分自身なので `if r["parent"]: continue` に落ち、**表から丸ごと消えていた**。子タグを親にも足す（註が言うとおりの挙動）ようにして `USB`／`USB / USBHS` の両方が引けるようにした。分類は表示側に持つ（索引に事実を足さない規則） |
| G8 | pins.html の操作性 | 列順は `ADC/DAC → TIM1..n → USART → …→ SWD → SYS`（USART が全 TIM の右、SWD/SYS が最右）。検索は pad と**生の綴りだけ**で正規化済み `peripheral`/`role` に当たらない。URL に `q=` 無し・Clear 無し・confidence 表示無し・remap 信号から selector 表への移動無し。`?chip=` 未指定は `series[0]` = **CH32H415** を勝手に開く。型番選択は103項目の native select | ✅ **実装**（2026-08-29。G9 のあとに実施——正規化検索と confidence 表示が `index/pinout.csv` を前提にするため）。(1) 列順を **SWD → SYS → USART → I2C → SPI/I2S → CAN → USB/PD → ETH → TIM → ADC/DAC → 特殊**に（**当てる順と出す順を分けた**。`GROUPS` は正規表現の当たり順で、表示順は `COLUMN_ORDER`）、(2) TIM は既定で1列・`split TIM` で instance 別、(3) 検索文字列を `q=` で URL に保存、(4) `Clear filters` ボタン、(5) 検索が**正規化済みの `peripheral`/`role` にも当たる**（CH32V003 は `SWIO` と綴るが `SWDIO` で引ける）、(6) `confidence` を `~`（単一出所136行）・`!`（両版が食い違う12行）で、selector を決められない remap 値を `?`（3行）で表示、(7) remap セルが `#sel-<selector>` へのリンクになり Remap selectors 表の該当行が光る、(8) `?chip=` 未指定で **CH32H415 を勝手に開かず**、series と型番の一覧を出す、(9) 型番選択を `<input list>` の combobox に（`V307` と打てば4件に絞れる） |
| G9 | viewer が**同じ事実を2通り読み込む** | 6ファイル計 **6.22MB**。`evidence/pin_functions`(2.66MB)＋`evidence/pins`(0.42MB) と `index/pinout`(3.13MB) の**両方**を読む（matrix は前者、Defaults は後者）。`index/pinout.csv` は pin・pad・signal・route・peripheral・role を持つので1本で足り、**約3.1MB 減と検索の正規化が同時に片付く**。ただし完全な等価ではない——pin_functions だけに314行（`PC13-TAMPER-RTC` の GPIO 名など）、pinout だけに319行（`XI`/`XO`/`SSRXA` など pad 名＝機能）がある | ✅ **実装**（2026-08-29）。読み込みを `catalog/products`・`index/pinout`・`evidence/product_attributes`・`evidence/remap_fields` の4本にし、`evidence/pin_functions`(2.66MB) と `evidence/pins`(0.42MB) をやめた。**6.22MB → 3.45MB（-44%）**。`(pad, pin)` の集合が **103型番すべてで両者一致**することを確認してから外した（`evidence/pins` は lead 番号にしか使っていなかった）。副産物として、matrix の行が正規化済みの `peripheral`/`role` と `confidence`・`selector` を持つようになり、G8 の (5)(6)(7) が素直に書けた |
| G10 | `Flash` と `Code FLASH (bytes)`、`Clock` と `CPU main frequency` が重複に見える | Flash は**本物の重複表示**（`**Flash** 256K` は零等待領域、`Code FLASH (bytes) 480K` は総容量。F-14）。**Clock のほうは既に解決済み**——CH32V003 の Series 表は 48 MHz（電気的最大の 50MHz ではない。A4）で、V003 に `cpu_main_frequency` 行は無い。誤りではなく明確化 | ✅ **実装**（2026-08-29）。**両方が出るときだけ**名前で区別する——比較表が `Code FLASH` を持つ family では固定行を `Flash (zero-wait)`、属性行を `Code FLASH, total (bytes)` にする（持たない family は `Flash` のまま。零等待と総容量が分かれるのはその family だけなので）。Series 表の列は `Clock` → `Main clock` に改め、**F_MAIN を持たない5 series**（CH32X033・X035・H415・H416・H417）の値に `\*` と脚注を付けた——22 series は datasheet の系統主頻、5 series は電気的特性表の上限で、「定格ではなく限界」と書き分けた |
| G11 | 表示専用 JSON キャッシュ（`generated/viewer/<series>.json`） | G9 で 3.1MB 減るので、まずそれを測ってから決める | ✅ **測って、作らないと決めた**（2026-08-29）。G9 後の viewer のペイロードは **raw 3.46MB / gzip 218KB**（G9 前は 6.22MB / 362KB）。GitHub Pages は gzip で配るので転送は 218KB、残るコストは client 側の CSV 解析で **`index/pinout.csv` 24,982行が約 250ms**（desktop 級の V8 で実測）。series 別 JSON を置けば解析は 1/12 になるが、**正本の複製を持つことになり**（`index/README` の「型番ごとに切ったコピーは持たない」）、生成物・CI の鮮度検査・manifest・腐りの経路が増える。**その対価に見合わない**と判断。再検討の目安は「pinout が倍になる」か「解析が 1s を超える」 |
| G13 | **折り返しただけの見出しを「群」と読んで、比較表の行名が切れる** | `CH32X035.md` の Type-C の行が `DRP`（英語版 V2.2）→ `Sink DRP`（V2.3）。資料の見出しは `Type-C` / `Source` / `Sink DRP` と3段に**折り返しているだけ**で群は無いのに、`extract_products.read_row_layout` が「最後の段が見出し・その上は群」と決めるので `group = "Type-C Source"` になり、`build_readme.leaf_of` が `NAMES_ITSELF`（`DRP` が当たる）で剥がしてしまう。**版面の折り返し位置が変わると表示名が変わる**のが印で、2026-09-16 の `CH32X035DS0.en` V2.3 受入で動いた。証拠（`product_attributes.label`）は`Type-C Source Sink DRP` と正しく、崩れるのは表示だけ | ✅ **同日に修理**。**根で直した**——型番が行の表では属性は**列**で、見出しの段は1つのセルの折り返しでしかないので、`read_row_layout` は群を名乗らないことにした。全corpus実測: この並びで出る「群」は50種あって**全部が折り返しの上半分**（`看 门`／`看 门 狗`、`Code`／`Code FLASH`、`Serial`／`Serial port`）で、本物は1つも無い。`Communication interface CAN` のような本物の群は `read_column_layout` 側で、あちらの段は**別々のラベル列**なので無傷（剥がれる見出し77種はそのまま）。証拠は `group` 列が149行で空になっただけで**他の列は1文字も動かない**。表示は `Sink DRP` → `Type-C Source Sink DRP` |
| G12 | `index/capabilities.csv` を使って**その型番に無い instance を薄表示**（G2 の完全版） | `usart` は 101/103 型番、`i2c` 91、`timer-general` 100 で素の整数の `count` が引ける（`spi` 72・`can` 48・`adc` 25 は資料が数を書かない型番があるので「主張なし」を持てること）。**G9 のあとに実装する**——matrix が `index/pinout.csv` の正規化済み `peripheral` を読むようになれば、綴りから instance を割り出す処理が要らなくなる | ✅ **実装**（2026-08-29）。product view で `index/capabilities.csv` を読み、**その型番の比較表が数えていない instance を薄表示**（消さない。tooltip で理由を出す）。規則は保守側に倒した——(1) pin 表の instance 番号と比較表の数が対応する周辺だけ（USART・SPI・I2C・CAN・I2S。`check_counts.py` が突き合わせているのと同じ集合）、(2) 比較表が**素の整数**を書いているときだけ、(3) **pin 表の instance 数が比較表の数より多いときだけ**、小さい番号から数のぶんを残して残りを薄くする。(3) が要るのは V30x の I2S が **2 と 3 しか無い**（I2S1 が存在しない）ためで、「番号 > 数なら無い」と読むと正しい I2S3 を消してしまう。**番号が1から始まらないのに落とす例は 0 件**であることを確認済み。実測 43 instance / 28 (型番, 周辺) 組。例: CH32V303CBT6 は USART4〜8・SPI3・CAN2 が薄くなる（レビューが挙げた例そのもの）。追加ペイロードは gzip 10KB |

**決めたこと**（着手前の判断。レビューと違えたものは理由つき）:

- **G1 は「全型番の和＋package 差の印」を採る**（レビューは「Defaults を出さない」を推奨）。理由は
  `build_readme.py` に**和を取る実装がすでにあり**（`debug_defaults` と `usart_choice`）、
  そちらに揃えれば二重実装が1つの読み方に寄るため。出さない案だと README と viewer で
  「同じ問いへの答え」が食い違ったままになる
- **G7 の分類は表示側（`build_readme.py`）に持つ**。分類は device の事実ではなく見せ方なので、
  索引に入れると「索引に事実を足さない」規則（[data-layout](data-layout.ja.md)）の境界が濁る。
  consumer から要求が出たら `index/features.csv` に列を足す
- **13 mirror への反映は別作業**。このリポジトリが持つのは `generated/readme/` までで、
  push は D10 と同じ扱い

## 次の作業（優先順）

**方針: 完全新規より過去の穴を埋めるほうが先**（2026-08-25 確認）。上から順に。

### 1. 穴を埋める

~~**ツール側で直せる穴は2026-08-25に全部埋めた**~~（F-8・F-21・F-31・F-32・F-47）
→ **2026-08-28 の監査でツール側の穴が3つ出た**（F-49 NC の足・F-50 X033 が別 series の
pin 表・F-52 完全同一行）。**いずれも「気付く手段が無かった」たぐい**で、直したのと同時に
検査を足した（`pin_numbering`・`KNOWN_SELECTOR_GAPS`・doctest の CI 化）。

**教訓**: F-31 は封装の lead 数を人が一度数えて閉じ、その数え方を機械に移していなかった。
「一度確かめた」と「これからも確かめる」は別のことで、[table-reliability](table-reliability.ja.md)
の「検査」欄に書いてあることは**機械が本当にやっているか**を疑う値がある。

残っているのは資料が決めないものと実機が要るものだけ:

| 項目 | 状態 | できること |
|---|---|---|
| ~~F-24 残り8行~~ | **閉じた**（2026-08-26）。8セルとも zh/en 両版で空欄＝資料側 | — |
| F-4 残り（片方の言語版だけの`reference`行） | 結合セルの版面が版で違い、片方の`fill_merged`だけ埋まる7セル（H417/M103/V203/V205）。値は他方の版で取れている | 実害なし。記録のみ |
| F-6/F-7、資料側の記録 | 原典に無い | 台帳（下）に記録。WCHへ報告する材料 |
| `remap_fields`のreset_value空欄7行 | RMが復位値を書かない | 推測で埋めない（仕様） |

### 2. 過去情報の整理（決着）

- **JSON schema草案（`schemas/`・`devices/`8 sample・`tools/validate.py`・`docs/schema-notes.ja.md`・
  `.github/workflows/validate.yml`）は2026-08-25に削除した。** `tables/`が正本。記録はgitの履歴
- **R-20（レジスタマップ）**は機械収集ぶんを実装した（2026-08-25。E表参照）。残りの手作業ぶん（D-7・RMの絶対アドレス表）は consumer側の要否を見て
- **`tables/` は 2026-08-26 に `catalog/`・`evidence/`・`index/` へ分けた**（[data-layout.ja.md](data-layout.ja.md)）。表の置き場所は `pipeline/common/paths.py` が1箇所で決める

### 3. 新規

2026-08-26に D4（同期日時）・B5（機能から探す）・B6（評価ボード）・B4（節構成）を済ませた。2026-08-27 に D8（上流ツールの版の定期取得）も。
R-20 の機械収集ぶん（4表＋RMアドレス表での裏取り）も同日。残り:

| 順 | 項目 | 状態 |
|---|---|---|
| 0 | ~~**データの区分・形式・置き場所のやり直し**~~ | ✅ **実施**（2026-08-26）→ [data-layout.ja.md](data-layout.ja.md)。`tables/`→`catalog/`（目録7）・`evidence/`（証拠32）・`index/`（索引10表）。`pin_roles`→`index/pinout.csv`、`feature_tags`→`index/features.csv`、証拠の訂正（F-41）を索引側へ、`register_fields.define`・`dma_requests.request`原綴り・`remap_routes`/`timers`の導出列外し、`candidates/`→`.cache/`。**残り: consumer（ArduinoCore-CH32）の lock 付け替え（別 repository）**。確認の記録は [worklist-archive](worklist-archive.ja.md)「表の役割の確認」 |
| 1 | ~~**R-20 D-7** DMA channel→周辺の対応~~ | ✅ `dma_requests.csv`（2026-08-26）。表の形は5通りあったが1つの読み方で全12 family |
| 2 | ~~**R-27** debug module の DATA0/DATA1 アドレス~~ | ✅ `index/debug_data.csv`（2026-08-26、2026-10-10追補）。H417 は両コア実測で補完済み |
| 3 | **R-20** 構造体を持たないdefine群の`member`対応 | **1,591 → 843 行**（2026-08-28〜29。680行を解決）。原因は3種類だった:<br>・**banner が型を名乗らない**だけで構造体には居る 343行 → ✅ **解決**。header の banner は `CMP_CTLR` とだけ書き、型は define 側にしかない（`OPA_CMP_CTLR_PSEL_0` の `OPA_`）。register 名そのものをメンバーに持つ構造体が1つに決まるときだけ採る（`member_named`。衝突0件）<br>・**名前では引けないが RM の絶対番地なら引ける** 337行 → ✅ **解決**。CH32H417/V205 の FMC/FSMC は **BCR と BTR が1つの配列に交互**に入っていて（`FMC_Bank1.BTCR[8]`）、RM の `FMC_BCR1`/`FMC_BTR1` はどのメンバー名とも一致しない。V006/X035 の `OPA_KEY` は header が `OPAKEY` と綴る。**RM の各章冒頭の絶対アドレス表**（12 family 全部にある）が番地を書いているので、block の base を引いて offset にすれば実体が決まる（`member_at_address`。0x40025400→`BTCR[0]`、0x40025404→`BTCR[1]` と RM の番地で検算済み）。**スキーマ変更も出所の変更も要らなかった**——アドレス表はもともと base+offset の裏取りに読んであり、それを名前の代わりの鍵に使うだけ<br>・**置き場所がそもそも無い** 843行 → ⬜ 残り。うち62行は RM が番地を書くのに **header に構造体が無い**（V20x の `DVP_*` 0x50050000。F-7 と同じ事実）。残る849行は header にも RM のアドレス表にも無く、`member` は header の概念なので**埋めようがない**。bit 位置と define 名は事実なので offset 無しで載せている |
| 4 | ~~**D17** PDF構造化の本番移行・事前調査~~ | ✅ **完了**（2026-09-01）。後続はD18 |
| 5 | **D18** PDF構造化の本実装 | 🔧 **進行中**（2026-09-01〜02）。ingest（converter 1.2.0）・L1結合（3,770表）・人向けMarkdown（差ゼロ検査67文書合格・図caption 100%・添字破損の警告）・一括再生成entry point（`--full`で全CSVをbundle入力で再生成）済み。**凍結PDF tool 19本すべて新経路で従来以上、工程(5)の一括切替も成立**（`--full`初回実行で全正本byte一致・生成手順もbundle入力形へ）。L2 sidecarの実行部（rejected除外＋record CLI）も実装済み——**D16完了条件5点が全部立った**。新経路の新規evidence: debug_wiring・option_bytes/option_byte_fields（R-30）・device_id_addresses/device_ids（R-28受入済）。<br>**converter 1.6.0（人向けMarkdownの忠実度・2026-09-02）**: 2カラム分離・太字/斜体・PUA記号の正規化・図captionの誤検出抑止・ページ境界セルの折り込み・**下付き/上付きの本文行統合**（`V`+`DD`→`VDD`、単語スペース保持。下流のoperating_conditions説明文も`V`→`VDDK`と改善）・**レジスタbit図の組み直し**（番号行→ヘッダ・16等幅・折り返し復旧・TIMの2段保持・罫線無し単一フィールドの合成。bit番号x中心で列マップ＝抽出の列数差に非依存。全67本parity 0、RMカバレッジ94-98%）・**表セル中央寄せ＋長文左寄せ**。検証中に2バグ修正（bit図の誤チェーン→mergedセルbbox欠落でexport中断／隣接セルのbit中心二重主張→グリッド衝突）。**QA監査ツール** `pipeline/review/audit_pages.py`（残る「変な箇所」をスコア化・viewerリンク付き）。残り: L2の実運用（conflict裁定の記録蓄積）・zh/en対応付けreviewの工程化・**QA巡回での100%詰め**（表セル/図中の下付き孤立304・byte境界bit図187・table_issue 1068の目視。bundleセル変更はcanonical byte一致に触れるので要慎重） |
| 6 | **D7** GitHub Actions化 | 抽出の作り込みが落ち着いてから（計画は上記） |
| 7 | C1〜C3 画像 | **C1・C2 は 2026-09-16 に閉じた**（C1 は実測で切れ0・名前の食い違い0、C2 は `evidence/figures.csv` でページ直リンク）。残るのは C3——採否の判断 |

### 4. 2026-08-29 の監査からの残り

外部レビューが挙げた項目の処置。**取り入れたもの2件は上の A10・D13**（型番×能力の縦持ち索引と、
文書の主張の検査）。残りはここに置いて、着手の順と理由を決めてから動く。

| 項目 | 判断 | いま言えること |
|---|---|---|
| **電気特性・低消費電力**（絶対最大定格・動作/待機/スリープ電流・Flash 書換回数と保持期間・各低消費モードのウェイクアップ時間・GPIO 駆動能力と入力閾値・ADC 精度） | ✅ **実装**（2026-08-29） | **抽出器を書く仕事ではなく語彙を広げる仕事だった。** `build_operating.py` は**すでに電気的特性表と絶対最大定格表を歩いていて**、`KEEP` 正規表現で落としているだけだった。**304 → 1,588行**（記号187種・全27 series・confirmed 1,379 / ref 179 / conflict 30）。内訳は 電圧・しきい値 489／時間 393／クロック 195／電流 148／抵抗 70／容量 66／温度 34／ADC 誤差 32／Flash 寿命 21。監査が名指しした項目はほぼ入った——`N_END`（書換 300K回）・`t_RET`（保持 20年）・`I_DDA`・`t_SU(HSI/LSI/HSE)`・`t_STAB`・`V_IH`/`V_IL`/`V_OL`/`V_hys`/`I_lkg`・`t_s`/`t_CONV`/`f_S`/`R_ADC`/`C_ADC`・`ED`/`EL`/`EO`/`ET`・`t_prog_page`/`t_erase_*`・`T_J`。<br>**やり方**: (1) `KEEP` を記号の一覧ではなく**頭字＝物理量**にし、単位で弾く（`UNIT_FOR` を拡張。`T_S_*`・`t_RET`・`N_END` は具体規則を先に置く先勝ち）、(2) 値の判定を `reads_as_value` に書き直して**式**（`0.22*(VDD-2.7)+1.55`）と記号（`VREF-`）と `∞` を採る、(3) 値の欄の**添字修復**`attach_value_subscript`（`V-0.4DD` → `VDD-0.4`）、(4) 見出し行（`Symbol`）と2記号が畳まれた行を落とす。<br>**検証**: 既存 304 行は**1行も欠けず確度も根拠も不変**（純粋な追加）。probe が落とした87通りの値を全部新しい規則に通して45採用・42却下を1件ずつ確認。単位と物理量の不一致 0。データ列の CJK 0。`index/parts.csv` と生成 README は**無変化**（クロック・電圧の読み方に影響なし）。<br>**残り**: (a) ~~消費電流とウェイクアップ時間~~——A11 として切り出し、**2026-09-01に受入済み**、(b) **添字が `*` に化けた式**（19通り。推測になるので埋めない）、(c) conflict 30 のうち**8件は綴りの差**（`mS`/`ms`・`0.8VDD`/`0.8*VDD`・`VI/O`/`VIO`）で、単位の大小を無視する正規化は `MΩ`/`mΩ` を潰すため入れていない |
| **機械可読な列定義**（`meta/columns.csv`。型・単位・主キー・空欄の意味） | ⬜ 保留。**要求は本物だが置き場所が違う** | 空欄の意味が混ざっている（該当しない／資料にない／未解決／variant 依存／0個／索引では意図的に省略）という指摘はそのとおり。ただし51表・約500列の台帳を人が別ファイルに書くと、**それ自体が次に腐るもの**になる。`check_tables.column_drift` がすでに「ヘッダ＝生成器の `*COLUMNS` 定数」を毎回見ているので、足すなら**定数の隣に型と空欄理由を書き、そこから生成する**形にしたい。着手前に consumer がどの列で困っているかを聞く |
| **出所・矛盾の縦持ち索引**（`claim_id, subject, predicate, value, source, ...`） | 🔧 **安い部分を実装**（2026-08-29）→ `index/conflicts.csv` | `basis` が1セル内の DSL なので横断で引けない、というのは事実。まず `confidence=conflict` の行だけを集める索引を作った（**証拠の表の conflict は 261 行**（2026-12-31 に中文版だけの改版（H417DS0 V2.0・H417RM V1.9・V007DS0 V1.9）と EVT の改版で 33 行増えた。2026-12-22 に M030 の `V_IOFFSET` が英語版の改版で解けた。2026-12-10 に memory_configs の V407/V467 の12行を実測で外した。2026-10-01 に access の食い違い26を足した。2026-11-04 に device_ids の V103C8T6 を足した。2026-11-17 に V103 の pin_functions の remap 12 行（TIM3。F-41）を外した——CH32V103DS0 の接尾辞は値ではないので食い違いではない（`REMAP_SUFFIX_NOT_VALUE`）。2026-11-19 の en 版 RM 4冊の改版で zh に追いつき 14 行が解け、adc_triggers の V205 の値6（en 版が EXTI11 だけ）が1行増えた。同日 opa_cmp_selects の H417 の OPA2/OPA3 の MODE（zh と en で逆）4 行を足した。2026-11-17 に adc_triggers の 5 行（V103・V205 の値6）、exti_lines の 5 行（RM の variant の書き分けを読んで V20x の線20 が解けた）、RM の `R32_` 付きの register 名を照合できるようにして見えた register_fields の bit 位置の食い違い 33 行を足した。2026-11-10 の zh 版 RM 4冊の改版で access の食い違い+9・option byte の綴り+3）。memory_configs 67・register_fields 64・operating_conditions **20**（A11受入とX315 zh改版で2026-09-01に30→40、そのあと出力電圧特性表の照合をピン群で守って 2026-09-09 に 28）・product_attributes 25・pin_functions 18（2026-09-04 に V407 の en 版 RM が加わり、FSMC_NADV の格子読みが zh/en で割れて 12→18。F-60）・clock_symbols 5・opa_cmp_registers 5・registers 4・option_byte_fields 3（R-30の新表。8→4は2026-09-02の裁定）・adc_internal 2・flash_geometry 1・flash_program_method 1・timers 1。この数は `check_docs.py` と `check_tables.py` が数え直す）。`basis` から `!<出所>` と `(=<値>)`（新経路の `(address=…)`・`(field=…)` 形も）を取り出すので、**114行は「表が採った値」と「相手が言う値」が横に並ぶ**（例: CH32V407 `RCC_CFGR2.UTMI1ON` は EVT が bit31・RM が bit30）。残る76行は、食い違いを散文で記録している表（memory_configs・timers の68行）と、**相手が「値を書かない」型**（新しいX315 zh版がFlash時間のmaxを載せない等）。**分かったこと**: `product_attributes` の25行は仕様の差と**言い回しの差**（`Typical: 72MHz` / `Typ. 72MHz`）が混ざっていて、conflict の印が「本当の食い違い」と同義ではない表がある。claim 表まで広げるかは、この索引が使われるかを見てから |
| **版間差分のデータ化** | ⬜ 保留 | git 履歴はあり、`catalog/sources.csv` が読んだミラーの commit を持つので材料は揃っている。**D7（生成の Actions 化）と一緒にやるのが自然**——差分を出す主体が定期実行だから |
| **ブート・書込み・保護設定の意味索引**（option byte・BOOT 条件・読み出し保護・IAP・debug 無効化・reset source） | ⬜ 保留。**consumer が現れてから** | register field は `index/registers.csv` に揃っているので、足りないのは目的別の語彙だけ。ただし**いま作ると語彙を推測で決めることになる**（どの粒度で引きたいかは使う側が決める） |
| **パッケージ実装情報**（辺ごとの lead 数・番号方向・exposed pad 寸法・推奨ランド・courtyard） | ⬜ 保留 | PCB や部品ライブラリの生成まで見るなら要るが、consumer からの依頼が無い。画像 C1〜C3 と同じ扱い |

**見つけたこと（監査の指摘ではないが、A10 の過程で分かったもの）**:

- **比較表の `-` は証拠に残っていない。** `build_tables.attribute_rows` が空欄・`-`・`—` のセルを
  落とすので、`product_attributes` にも `index/capabilities.csv` にも現れない。結果として
  「行が無い＝持っていない」と読めるのは **family の中だけ**（family をまたぐと「その family の
  比較表にその行が無い」と区別が付かない）。証拠に `-` の行を持たせれば区別できるが、
  全表の行数が動くので別作業。いまは `index/README` に読み方として書いてある
- **F-57**（zh/en が同じ値を違う綴りで書くと対にならない）はこの過程で見つけた

## 資料側の問題台帳（原典の誤り・記録のみ）

ツールでは直せない、**原典（datasheet / RM / EVT / WCHのAPI）側の問題**を1か所に集めた。
表の中では `conflict`＋両論の `basis`、または脚注として現れる。WCHへ報告する材料でもある。
「どちらが正しいか」の判断根拠も添える。

| # | 資料 | 何が | こちらの扱い |
|---|---|---|---|
| F-6 | CH32V30x RM | I2S3のremap経路（`SPI3_REMAP`）を格子が書かない | ~~32 functionが`unresolved`のまま~~ → **2026-08-28 に解消**。V407/V467 の格子が同じフィールドの下に I2S3 を名指ししているので、周辺の対応（I2S3=SPI3）を語彙に入れて決めた。台帳に残すのは**同じ周辺を族によって書いたり書かなかったりする**という資料側の事実の記録として |
| F-7 | CH32V30x EVT header | `DVP_REMAP`の定義が無い（V407にはある） | 2 function unresolved |
| F-8 | CH32V003 RM **en版** | `AFIO_PCFR1` bit17（`ADC_ETRGINJ_RM`）の説明が規則転換の文（PC2）を誤って繰り返す。zh版と表7-13は正しい（PD1/PA2） | zh版で決める（F-8はツール側で解消可能） |
| F-33 | WCH 検索API | `CH32V20x_30xDS0.PDF`の版がAPI 3.5 / 表紙V3.9（メタデータがファイルより遅れる） | `documents.csv`は上書きしない。他75文書は一致 |
| F-48 | WCH 検索API | `CH32V003EVT.ZIP` が id 409（版2.1）から id 412（版**1.0**）へ差し替わり、**掲載の版番号が下がった**（旧idは404）。`scope` も `CH32V003` から4型番の列挙になり、DS/RMと同じ体裁に揃った | **中身は同一**（2026-08-28に新idからDLして比較。686ファイルのsha256が全一致、ミラーのEVTは2026-05-09から不変）。EVT自身は版を名乗らない（`CH32V00x_List_EN.txt` は 2025.01、内部の最新ファイル日付は2025-03-11）ので、版番号はWCHの掲載メタデータでしかない。カタログは掲載の写しなので新id・新版をそのまま持つ |
| F-43 | CH32V407 RM | I3C格子の列見出しが両列とも`I3C_RM=0`（誤植） | pin表の`I3C_SCL_1`が正。`build_candidate`に「同じ値に別padが居たら訂正しない」歯止め |
| F-44 | CH32X035 EVT header | `OPA_CTLR2_CMP_LOCK`のmaskが`0x2000`（bit13＝`PSEL3`と衝突）。RMはbit31 | `opa_cmp_registers`でconflict。使うとCMP3の正入力選択を壊す |
| F-45 | CH32L103 / CH32V205 EVT header | `ITRIMN`/`ITRIMP`が5bit（RMは6bit）、`HYS1_H`/`HYS2_H`がbit29/30（RMは19/29） | conflict＋両論 |
| F-46 | CH32V20x / V30x datasheet | 温度センサ`Avg_Slope`の最大値がzh 4.8 / en 4.7 mV/℃ | `adc_internal`でconflict＋両論 |
| F-77 | CH32L103 EVT header | `FLASH_OBR_DATA0`/`DATA1` を `[17:10]`/`[25:18]` に置く（RM は `[19:12]`/`[27:20]`）。**実機で RM が正しい**と決着（2026-09-25。data0=0x5a・data1=0xc3 を書いて OBR=0x0c35acfc）。V203・V003 は同じ手順で `[17:10]` 配置 | `register_fields` は conflict のまま実測を basis に足し、索引が RM の位置を採る。**CH32V205 も同じ食い違い**（未測定） |
| F-76 | CH32V006 datasheet | `CH32V006K8U6`（-40..85℃ の QFN32）を名指していない。**WCH 自身の EVT**（`wui_demo.wvproj` の `MCU=CH32V006K8U6`）・実機・probe-rs 0.32.0 は知っている。62K/8K の品だけ「上流に6グレード・DS0に7グレード」という系統的なずれで、`CH32V007K8U6` は documented | 2026-09-16 に**目録へ入れた**（`evt:project`＋`silicon:wch-linke`＋兄弟の規則。F-76）。資料側の欠落そのものは残るので、WCHへ報告する材料 |
| E-3 | CH32V30x RM en版 / EVT header | `RAM_CODE_MOD`をen版は`[9:8]`（2bit）、zh版は`[9:7]`（3bit）。5通りの組合せに3bit要るのでzh版が正。`ch32v30x.h`/`ch32v4x7.h`の`FLASH_OBR_RAM_CODE_MOD`も2bit | `memory_configs`は全行conflict＋両論 |
| E-3 | CH32X315 EVT `Link.ld` | コメントが`CH32V4x7RM.PDF Table 32-3`を指して576K/136Kを挙げるが、X315のheaderにその構成は無い | 読まない（`build_memory`のnotes） |
| R-26-1 | CH32V103 EVT driver | `FLASH_ProgramPage_Fast`の`@brief`が256Bと書く。RMは128B、消去側と番地条件も128 | `flash_geometry`でconflict、RMを採る |
| R-25-1 | CH32V307 RM | TIM5=32bitの注が`CH32V20x_D8`/`D8W`を名指すが、V307はそのvariantを持たない | `timers`でconflict |
| R-24 | CH32V205 datasheet | ADCクロック上限がzh 96MHz / en 64MHz | `operating_conditions`でconflict |
| A6 | CH32H417 datasheet | 1.4.26節の見出しがzh/enで別の機能 | `features`は両方をそのまま転記 |
| 比較表 | CH32H417 datasheet | `CH32H417WEU6`のOPA数がzh=1 / en=2 | `product_attributes`でconflict |
| 2026-08-17 | CH32V407 EVT `ch32v4x7_gpio.c` | `GPIO_PinRemapConfig()`のUSART1上位bitがclear=PCFR2 bit26、set=`(GPIO_Remap & 0x2) << 26`＝bit27で1つずれる。headerとRMはbit26 | `extract_remap_fields`が観測値の一意性検査で自動検出し、この1 fieldの値は採らない |
| 2026-08-17 | CH32M030 RM | Table 6-15の`ADC_ETRGIN_RM`のpad対応が、datasheet Table 2-1・RMのregister説明/reset・EVT実装の3根拠と逆 | `0=PA14`、`1=PB6`（3根拠側）を採る。`extract_remap`が照合時に矛盾を提示 |
| 2026-08-17 | CH32V003 RM | `ADC_ETRGINJ_RM`のregister説明がregular trigger（PD3/PC2）の文を誤って繰り返す | datasheet Table 2-2とRM Table 7-13が一致する`0=PD1`、`1=PA2`を採る |
| F-51 | CH32H417 datasheet zh | pin表2-1-1 の PF12/PF13/PE7 の重映射欄に `UHSIF_PORT0_1`／`_1`／`_2`。**英語版の同じ欄は空**で、RM の格子はその3 pad を `UHSIF_PORT_REMAP=0`（既定）に当て、値1は PC1→`PORT3`・PC2→`PORT4`・PC3→`PORT5` とずらして書く | `pin_functions` に `reference`／`pin-table:zh` として残す（既定側は両版一致で `confirmed`）。格子に裏づけが無いので `pinout` の `selector` は空。`KNOWN_SELECTOR_GAPS` に3行として記録<br>**2026-09-23 に資料側が直った**——英語版 RM の 1.7→1.8 で格子が値1を PF12/PF13/PE7 に当てるようになり、中文版の pin 表の主張が裏づけられた（F-51 解決）。記録として残す |
| R-29 | WCH-LinkUserManual vs CH32V002/V004 DS | manualの両対応注記はV00x群を一括で括る（SWCLK=PB3）が、V002/V004のpin表にSWCLKが無く、見出しも1-wire | `debug_interfaces`は見出し（1線）を採り、manualの異議を`!WCH-LinkUserManual.PDF(swclk=PB3,dual=yes)`としてbasisに記録 |
| R-30 | CH32M030 RM **en版** | option bytes章の「User option bytes information structure」表の番地が**0x1FFFF800**（他familyからのコピペ疑い）。zh版は0x1FFFF300で、EVTヘッダ`ch32m030.h`のOB baseも0x1ffff300 | `option_bytes`はzh＋EVTの**2根拠一致でconfirmed**（2026-09-02裁定・ユーザー委任）、enの異議は`!CH32M030RM.PDF:en(address=…)`でbasisに残す。同章のWRPR群名もenは`WRPR0 - WRPR3`とコピペ（M030のWRPRは2バイト。zhは`WRPR0–WRPR1`）——両論をreference 2行で保持 |
| R-30 | RM option bytes章の版間齟齬（識別子・復位値・WRPR粒度） | 文書ごとにzh/enで綴りが逆転（V003: zh `IWDG_SW`/en `IWDGSW`、V205はその逆——OBR読み出し側は第三の綴り`WDG_SW`）。X315はzh `USBHSDLEN`/en `USBFSDLEN`（**FSとHSの違い**）。X035の復位値はzh `xxxb`/en `xxb`。FV2x/V3x enはSRAM分割fieldを無名のまま（zhは`RAM_CODE_MOD`と命名）第3列に復位値`xx1b`を置く。**X315のWRPR粒度**はzh「1扇区（4K字节/扇区）」/en「DBMODE=1: 8K・DBMODE=0: 4K」（enはH417と同文。EVTにDBMODEの痕跡なし） | **第三の証拠がある3種は2026-09-02に裁定済み**（ユーザー委任）: X315のbit名=`USBHSDLEN`（EVT `ch32x3x5_flash.h`が支持）・FV2xのfield名=`RAM_CODE_MOD`（OBR読み出し側が支持）・X035の復位値=`xxxb`（`rule:bit-width`——[7:5]は3bit）——いずれもconfirmed＋enの異議をbasisに保持。**証拠の無い4件はconflictのまま**（IWDG綴り2・M030のRST_MODE表記・X315のWRPR粒度＝実測かWCH確認待ち） |
| F-31 | CH32M103 datasheet en | pin説明でHO*を「N型」（p31）と「P型」（p32）の両方で書く | 表には影響なし（記録のみ） |
| F-21 | CH32M030 EVT header | `ISP_CTLR_ISP2_QDET1_*`と綴る（RMは`QDET2`） | 語彙には使わない（記録のみ） |
| F-21 | CH32V003 datasheet | pin表2-1のPD4が`TIETR_2`（同じ行が表2-3では`T1ETR_2`。`I`と`1`） | 語彙で`T1ETR`へ寄せる。層1の綴りは残す |
| F-55 | CH32V20x_30x RM/DS 表3-4 | `ADC_1N1`（`I`→`1`）と `ETH_RMII_RXDO`（`0`→`O`）。同じ pad を表3-1 は `ADC_IN1`・`ETH_RMII_RXD0` と正しく綴る | 表3-4 は読まないので表に影響なし（記録のみ）。**`I`↔`1`・`0`↔`O` の誤植が繰り返し出る**ことの記録でもある |
| F-59 | CH32V407 RM **en 版** | DMA の周辺映射表の題が `Figure 11-2 DMA1 peripheral mapping table for each channel`・`Figure 11-3 DMA2 …`（zh 版は `表11-2`/`表11-3`。図の `Figure 11-2 DMA2 request mapping` と番号も重複） | `build_dma_requests` が `Figure` も表の題として受ける（「mapping table」を含むものだけ）。値は zh/en 一致で confirmed |
| R-20 | CH32V407 RM / CH32H417 RM（DMA章） | V407 表11-2 の `I3C_TC` 行の周辺名が `13C`（`I`→`1`）、H417 表10-2 の要求84が `I3X_RX`（`I3C_RX`） | `dma_requests`は綴りを保ち note に「as printed」。`peripheral`は正しい方 |
| R-20 | CH32H417 RM vs EVT header（`registers`の conflict 4） | CAN2 の `FMCFGR`/`FSCFGR`/`FAFIFOR`/`FWR` の番地が RM のアドレス表では EVT の構造体より +4（CAN1 は一致） | conflict＋両論。**実機未確認** |
| R-20 | EVT header vs RM（`register_fields`の conflict 38） | bit位置がEVTとRMで**入れ替わっている**もの: M030 `ADC_STATR` `MULT_CMP1`(EVT bit9/RM bit7)⇄`MULT_CMP3`(bit7/bit9)、V407 `RCC_CFGR2` `UTMI1ON`(bit31/bit30)⇄`UTMI2ON`(bit30/bit31)。**幅が違う**: V003/V006 `GPIO_LCKR.LCKK` EVT bit8/RM bit16、L103 `CAN_BTIMR.TS2` 3bit/4bit・`SJW` 2bit/4bit、V103 `FLASH_ACTLR.LATENCY` 2bit/3bit・`ADC_CTLR1.DUALMOD` 4bit/6bit、V20x/V307 `RCC_CFGR0.USBPRE` 1bit/2bit、X035 `ADC_CTLR3.CLK_DIV` 4bit/9bit・TIM `CCR3/4` 16/32bit、V003 `ADC_RDATAR.DATA` 32/16bit。`FLASH_OBR.USER`（8 family）はRM側が行を別の切り方で書くため | 全部 conflict＋両論。**実機未確認**。どちらが正しいかは決めていない |
| R-33 | 全 RM（中文版中心） | **access 欄に RM 自身が定義しない語を刷る field が16**（`W1` 7: L103 `LPTIM_ICR` の7 flag／`W0` 4: H417 `RMVF`・V003 `HSRXEN`・V006 `CMP_KEY`/`POLL_KEY`／`RWO` 4: L103・V205 `FWAKE_FLAG`、V003・V103 SPI `OVR`／`R0` 1: H417 `VIO18_SR`）。RM 冒頭の定義は `RO`/`RZ`/`WO`/`WA`/`WZ`/`RW`/`RWA`/`RW1`/`RW0`/`RW1Z` だけ。多くは `0` と `O` の取り違え——L103 `FWAKE_FLAG` は `RWO` と刷りながら説明は「写0清零」（＝`RW0`）、V006 の鍵レジスタは `W0` だが鍵なので書き込み専用（＝`WO`）。H417 `VIO18_SR`（zh `R0`/en `RO`）・`RMVF`（zh `W0`/en `WO`）・V205 `FWAKE_FLAG`（zh `RWO`/en `RW0`）は**英語版が定義どおり**で中文版だけの誤植 | 綴りは資料のまま（証拠は訂正しない）。`check_tables.KNOWN_ACCESS_MISPRINTS` が名前と数で固定（2026-10-01） |
| R-33 | RM の zh/en | **access が両版で食い違う field が26**（`rm_access_confidence=conflict`）。例: H417/V407 `RCC_BDCTLR.LSEON`/`LSEBYP` zh `RW`/en `RO`（LSE の起動は書けるはずで en 側の誤りらしい）、H417 `LPTIM_ICR` の7 flag zh `RW1`/en `W1`（en は定義に無い語）、V407/X315 `FLASH_CTLR.PG_STRT` zh `RW0`/en `WO`、X315 `FLASH_ADDR.FAR` zh `WO`/en `RW`、X315 `SPI_STATR.OVR` zh `RO`/en `RW0` | 片方に寄せず zh を `rm_access`、en を `rm_access_basis` の `!…:en(=X)` に。`index/conflicts.csv` に `field=rm_access` で並ぶ（2026-10-01） |

いずれも**実機では未確認**。「正しい側」はもう一方の資料が複数一致することで決めている。

## 2026-10-10 実測受入と V407 資料更新

consumer の根拠は `ch32rv/docs/data-requests/measured/` と
`ch32rv/target/hil-{m030,v407,h417}-2026-10-10/`。
コア選択の追加根拠は `ch32rv/docs/data-requests/0009-h417-core-selection.ja.md` と
同 `measured/ch32h417-core-select-2026-10-10.json`、独立2セッションの USB capture。
書き込み・消去等の機能対応を、この識別・読取実測から認定しない。

- **M030G8R7 の容量差は未解決**（2026-12-09 の消して書く実測で、物理 64 KiB と分かって閉じた。下の「2026-12-09 実測受入」）。ユーザーが刻印 G8R7 を確認。
  FLACAP `0x1ffff3a0` は繰り返し `0x0010`（RM §18.2.1 の単位では16 KiB）を返すが、
  資料・DB は64 KiB。保存済み64 KiB dumpの16 KiBブロック0/1は異なり、
  第1ブロック以降にも非消去データがある。単純な16 KiB周期の繰り返しではないが、
  読取成功だけで物理64 KiBの確認済みとはしない。DBの容量は変更しない。
- **V407WEU6 の FLACAP と設定は食い違う**。FLACAP・ChipInfo は576 KiB、
  USER=`0xBF` の bit6 は0。取得前後の OBR は `0x03fffefe` / `0x03fffefc` で、
  RM両言語の RAM_CODE_MOD（bit8）は0、EVTヘッダの同名定数（`0x0200`、bit9）は1。
  RMとUSERでは512 KiB CODE / 200 KiB RAMだが、EVT定数で読むと判定が逆転する。
  `FLASH_OBR_RAM_CODE_MOD` の既存 evidence は EVT のみの reference。
  bit位置の資料差とFLACAPの意味を解決するまで、576 KiB CODE / 136 KiB RAMを
  現在の実機設定として認定しない。総Flash992 KiB、ゼロウェイト領域、SRAM分割を区別する。
- **H417QEU6 の両コアで DATA 番地の根拠が揃った**。2セッションとも
  hartsel `1→0→1→0` の readback、mhartid=0/1、marchid/mimpidを確認し、
  両コアの HARTINFO は `0x00212340`（dataaccess=1、datasize=2、dataaddr=`0x340`）。
  DATA0/DATA1 は `0xE0000340` / `0xE0000344`。結果JSONとUSB列を照合済み。
  選択したコアの resume/reset/step は未試験。プロトコル収載は別 repository で扱う。
- **CH32V407DS0.zh V1.2→V1.3 の取り込み**。原本SHAは
  `14a0cdebae2a…` → `0c4244ab9359…`、英語版はV1.2。
  CH32V407KEU6（QFN32、480 KiB Flash、200 KiB SRAM）と対応ピン・周辺機能表を追加。
  WEU6 の512/200・576/136 KiBの分割条件は新版でも継続。
  キャッシュ未配置のため全bundleを復元してから全再生成・検査を行った。
  2026-10-14 に `regenerate.py --full --verify --human --hold-sources`（当時は ch32-data clone 不在のため
  `build_device_ids.py --reuse-ch32-data`）で再実行し、正本・索引・README とも差分ゼロを確認。
  同日時点で英語版 V1.3（KEU6 収載）と CH32V407 EVT `d6db105` が mirror に入っており、未取り込み。
- **CH32V407DS0.en V1.2→V1.3 と CH32V407 EVT `30f7da3`→`d6db105` の取り込み**（2026-10-14、
  `regenerate.py --full --verify --human --accept-sources`）。英語版が中文版に追い付き、KEU6 の
  reference 行（pins 33・pin_functions 225・product_attributes 27・figures 1）が全部 confirmed に。
  operating_conditions は英語版の文言の改訂（`Power-on time`→`Sample time` ほか）と、
  `I_DDA` の単位の食い違い（en uA / zh mA）が en の mA への訂正で解けて conflict 19→18、
  `V_hys`（FT I/O）が1行増えた。**1行だけ後退**: `t_SU(DATA_NOE)` が英語版の版面で `SU` が
  別断片に割れて `t_SU_(DATA_NOE)` と綴られ、中文版と対にならず confirmed→reference
  （V205 の `t_SU_(NWAITV_CLKH)` と同じ形）。**同日に別commitで直した**——`operating_rows.norm_symbol` が添字のあとの `_(` を `(` に畳む（`DuCy_(HSE)` のように添字の無い記号は触らない）。V407 の行が confirmed に戻り、V205 の崩れた2行（英語版 p.72 の重複）は既存の confirmed 行に畳まれて 3,928→3,926 行。値は不変。
- **CH32V407DS0.zh 1.3→1.4・CH32V407RM.zh 1.2→1.3 と CH32V407 EVT の取り込み**（2026-10-27、
  `--accept-sources`。英語版はどちらも据え置き）。RM: ページ送りのほか、リセット値の改訂3件
  （`EXTEN_CTR` 0x440→0x240・`PSRAM.LATENCY` 0x050505→0x000505・`RCC.RSTSCKR` 0x0C000000→0x08000000）、
  `CAN_ERRSR_LEC`・`PWR_CSR_PVDO` が RM で裏づき confirmed に、`SPI_HSCR_HSRXEN`/`HSRXEN2` は RM と
  突き合わなくなり reference に（アクセスの zh/en 食い違い1件が消えて conflicts 207→206）。RAM_CODE_MOD の
  説明に「CH32V407KEU6 は 0 を推奨」の注記が入り、その型番名を memory_configs が適用先と取って zh/en が
  対にならなかったので、**限定の言い回しが無い文の型番名は適用先にしない**よう直した（別commit）。
  DS: 中文版だけがピン表の remap 欄に `TIM1_CH3N`（PE12、RM 表10-15 の TIM1_RM=11 が裏づける）と
  `FSMC_NADV`（PD2、RM 表10-41 の「条件つきで既定が PD2 へ移る」を remap 欄に置いたもの）を足した——
  candidate は英語版の pin 表を読むので経路が付かず、`KNOWN_SELECTOR_GAPS` に名前つきで記録。
  PSRAM のロット条件が書き換わった（中文版 V1.4: 末尾から4桁目が M＝200MHz〔標準〕、T＝300MHz。英語版は
  旧来の「5桁目≠0 で 200MHz 超」）ので errata に `v467-psram-lot-mt` を足した
- **CH32V407DS0.en 1.3→1.4・CH32V407RM.en 1.2→1.3 の取り込み**（2026-10-30、`--accept-sources`。
  目録の自動更新 50d7305）。中文版に英語版が追い付いた改版で、**値の後退は無い**。
  conflicts 206→200: `EL`（積分非直線性）が typ ±4 で揃い、RCC の `LSEBYP`・`LSEON`・`DVPRST`・`RMVF` の
  access は英語版の RO/WO が RW に直って中文版と一致。register_fields は DAC・FLASH_OBR の field が RM 両版で
  裏づき confirmed 12,887→12,903。DS: 10/27 に中文版だけが足した `TIM1_CH3N`（PE12）・`FSMC_NADV`（PD2）を
  英語版も書き、`remap_routes` 4,841→4,845 で `KNOWN_SELECTOR_GAPS` が空になった（`FSMC_NADV` の PD2 は
  RM 格子が裏づけないので reference のまま。理由は `tools/check_tables.py` の注記）。英語版が節見出しの
  誤記 `SIDO Controller` を `SDIO Controller` に直したので、`SIDO` タグを語彙から外し `sdiocontroller` を
  `SDIO` に当てた（features 721→719。V407/V467 の SDIO は比較表だけの根拠から節見出しの根拠に）。
  errata: 英語版 1.4 も PSRAM のロット条件（M＝200MHz／T＝300MHz）を書いたので `v467-psram-lot-mt` は
  両版の根拠になり、旧条件の `v467-psram-lot` は英語版の根拠も `@V1.3` に固定。英語版の版面が動いたので
  V407 の errata のページを今の版に合わせた（中文版の LDO18・90uA の2行は 10/27 の zh 1.4 取り込みで
  p.48→p.59 になっていたのを直し忘れていた）

## 2026-12-09 実測受入（flash の終わりと読む速さ）

ArduinoCore-CH32RV の [core] セッションから受領した。根拠は同 repository の `TODO.ja.md`、commit `39a1d848`（実際に消して
書ける終わり）と `2f36428a`（読む速さ）。この2つは受領時点で origin に未 push。
測り方: スケッチから消して書き、プローブで読み直す。終わりの先は、例外・断り・先頭の写しのどれになるかを見た。
読む速さは、16 KiB を8回読んだときの、1語あたりのクロック（既定のクロック）。

- **M030G8R7 は物理で 64 KiB**——2026-10-10 の「容量差は未解決」を閉じる。64 KiB の終わりまで消して書けた。
  0x0800FF00 に書いた値は 0x08003F00 に現れず、16 KiB ごとの折り返しは無い。64 KiB から先は `0x00000003` と読める。
  FLACAP の `0x0010`（16 KiB）は、この石の容量を表していない。DB の 64 KiB はそのまま。
- **V407WEU6 の総 flash は 992 KiB**（988 KiB の位置 0x080F7000 まで書けて読み直しも一致、992 KiB で例外）。
  `parts.code_flash_total_bytes` の 1,015,808 と合う。**zero-wait の終わりは 512 KiB**（512K までは1語 3.5 クロック、
  その先は 19.4 クロック、200 MHz）。FLACAP は 576 KiB で合わない。この石の OBR は bit8=0・bit9=1（2026-10-10）。
  RM の位置（bit8）で読むと 512 KiB CODE になり、測った境目と合う。EVT の位置（bit9）で読むと 576 KiB CODE で、合わない。
  `memory_configs` の V407 の conflict（RM `[8:8]` と EVT `[9:9]`）は、RM 側を支える実測になる。
  **2026-12-10 にデータへ反映した**（根拠が push されたので）。V407/V467 の12行を confirmed にし、EVT の位置は `!evt(...)` で残した。
  実測は新しい `curated/flash-measured.json` の `zero_wait`。判定は `extract_memory.settle_by_zero_wait`（片方の位置だけが測った値と合うときだけ）。conflicts は12行減った。
- **X315MCU6 の総 flash は 480 KiB**（476 KiB まで読み書きでき、480 KiB から先はプローブで読めない）。
  比較表の Flash 192K は zero-wait の大きさで（192K までは 4.0 クロック、その先は 35.6 クロック、240 MHz）、
  `code_flash_total_bytes` の 491,520 と合う。FLACAP は `0xE339` で、意味のある値として読めない。
- **V307VCT6 の総 flash は 480 KiB**（476 KiB まで書けて、480 KiB で例外）。zero-wait は 256 KiB
  （3.4 → 18.2 クロック）。FLACAP は 288 KiB で、zero-wait とも総量とも合わない。USER は `0xBF`（256K/64K の分け方）。
  **V203C8** は zero-wait 64 KiB（3.4 → 34.2 クロック、144 MHz）、総量 224 KiB。どちらも表の値と合う。
- **V006K8U6・X035C8T6 は 62 KiB で終わる**。62〜64 KiB は、消すのも書くのも `WRPRTERR` で断られる。
  `flash_bytes` の 63,488 と合う。
- **V103R8T6（64K）・H417QEU6（960K）は、容量の先を読むと先頭（0x08000000）の写しが見える**。
- 残りの系列（V003 16K・V205RC 256K・L103C8 64K）も表の容量で終わった。
- **測った12台と、消す・書く・読み直すが通った最後の単位**（[core] の追記、2026-12-09）: CH32V003F4P6（15K）・CH32V006K8U6（61K）・CH32V103R8T6（63K）・CH32V203C8T6（220K）・CH32V205RCT6（252K）・CH32V307VCT6（476K）・CH32V407WEU6（988K）・CH32X035C8T6（61K）・CH32X315MCU6（476K）・CH32L103C8T6（63K）・CH32H417QEU6（952K、8K 単位）・CH32M030G8R7（63K）。**2026-12-10 に反映した**: 書き込みの記録は `curated/device-ids-measured.json` の `flash_verified` から新しい `curated/flash-measured.json` の `programmed` に移した。device_ids の12行の note が「flash programming verified」になる（ID を測っていない6行にも付く。ID の確度は reference のまま）。flash_program_method の12 family すべての basis に `measured:arduinocore-ch32rv(...)` が入った。
- まとめ: zero-wait の境目はリンクの大きさ（比較表の Flash）と同じだった。ESIG の FLACAP は、V307（288K）・
  V407（576K）・M030（16K）・X315（読めない）の4系列で、容量とも境目とも合わない。

## 2026-12-29 WCH-LinkE のファーム 2.24（MounRiver の部品パック）

`link_firmware` に LinkE の 2.24（wcfg 44、組 v45）の2ファイルを足した（86→88行）。出所は MounRiver の
`WCH_windows_20261223112609.zip`（部品パック 55）。ほかの8ファイルは v40 の組と同じ。

- WCH のサイトの WCH-LinkUtility の ZIP は 12-29 の時点でまだ 2.23。`current` は「この ZIP が今配っているか」なので
  2.24 は `no`。最新かどうかは `reported_version` で見る（列の説明に書いた）
- 2.24 で何が変わったかと、実機での動作は確かめていない
- 続けて 2.21（wcfg 41、組 v42）の2ファイルも足した（88→90行）。出所は部品パック 54
  （`WCH_windows_20261211153412.zip`）。`first_released` の 2026-12-11 はこのパックの日付で、ファイルの日付は 2026-04-28。
  もっと前のパックが配っていたはずだが、取り込んでいない
- `wchlink.wcfg`（4-10）が .bin（4-28）より古いので、版はバイナリでも確かめた。ほかの版と前後の命令が同じ場所の定数が、
  2.21 のファイルで 21、2.24 のファイルで 24

## 2026-12-26 CH32V307 の Standby の RAM 保持（[core] の報告）

`errata` に `v307-standby-ram-bits-read-zero` を足した（33→34行）。CH32V307VCT6（chip ID `0x30700528`）1個の実測で、
`PWR_CTLR` の bit 20:16 が書いても 0 のまま、Standby の後の 8 KB は4回とも消えた。RM（2.3.4・2.4.1）・データシート・
EVT（`PWR_EnterSTANDBYMode_RAM`）には、ロットやリビジョンの条件が無い。

- 1個だけの結果なので、`condition` を測った chip ID に絞った。ほかのリビジョンや V303・V305・V317 の結果が来たら広げる
- ⬜ **残り: CH32V20x の `PWR_CTLR` bit 20:16 が `registers`／`register_fields` に無い**。RM は V20x にも適用と書き、
  V203C8T6 の bit 16 は実測でも働くが、`ch32v20x.h` に define が無い（`ch32v30x.h` にはある）。どちらの表も define から
  作るので、RM にだけあるビットは載らない。ほかの family に同じ抜けがどれだけあるかは数えていない

## 2026-12-26 CH32V203F8U6 の I2C と USB（[core] の指摘）

`F8U6` に `F8P6` の値が入っていた。比較表は `F8x6` の見出しを2列にまたがらせ、I2C・USBD・USBHD・封装の行だけを
左（TSSOP20＝F8P6）と右（QFN20＝F8U6）に割る。`extract_products` は見出しのある列だけを読み、右を黙って捨てていた。

- 正しい値: F8U6 は USBD 1・USBHD 無し・I2C 無し（中文版 p.4・英語版 p.7。画像でも確認）。pin 表の `USBDM`/`USBDP` と合う
- `extract_products.split_columns` が見出しの幅の中にある列を読み、`build_tables.column_for` が封装の合う側を選ぶ。
  決められないときは、左右で違う行を載せない
- 同じ形の列は34文書でここだけ。動いたのは F8U6 の行だけ（product_attributes 1,779→1,778、capabilities 1,772→1,771）
- `check_tables` の `usb_controllers_have_pins`: V20x の `usbd`／`usbhd` に、対応する端子が pin 表にあること
- pin 表は封装の間で共用なので、F8U6 の `pinout` には製品表に無い I2C2・CAN1 の信号が残る

## 2026-12-26 CH32X035 の USB Host の受信応答ビット（[core] の報告）

`errata` に `x035-usbfs-host-rx-no-ack-bit2` を足した（32→33行）。`HOST_RX_CTRL` の `RB_UH_R_RES` は RM（中・英とも）が
bit 2、EVT の `USBFS_UH_R_RES` が bit 0 で、X035C8T6 の実測は RM のとおり。X033 と、送信側の `RB_UH_T_RES` は測っていない。

- ⬜ **残り: `*_usb.h` のビット定義が `register_fields` に入っていない**。`extract_registers.py` が USB のレジスタを
  番地と幅だけ読み、ビットは読まないので、この食い違いは `conflicts` に自動では出なかった。入れれば RM との照合が
  全 family で効く（X035 と V103 は 8 bit のレジスタ、他は 16 bit にまとめた表もある）
- 名前で粗く突き合わせた結果（RM の本文と `*_usb.h`、10 family）: X035 は同名50のうち食い違いはこの1件だけ。V103 は同名74で0件。
  他の family で出た候補は、USBFS と USBHS で同じ名前を使うもの・2つの 8 bit レジスタを RM が 16 bit で書くもの
  （`UEP_R_TOG` の bit 10）が多く、1件ずつは判定していない。H417・X315 の `USBHS_UEP_{TX,RX}_FIFO_{S,E}`
  （RM は 15:0／31:16、EVT は 0xff／0xff00）は本当の食い違いかもしれない
- M030 の英語版 RM の 16.2.3.7（p.232）は、X035 と同じ古い並び（bit 7/4/2）と新しい並び（bit 3/2/0）の表を2つ続けて載せている。
  中文版（p.212）と EVT は新しいほうだけ

## 2026-12-31 H417 の PC1 の AF と RNG の RNGEN（[core] の実測）

どちらも1個ずつの測定。資料の食い違いは残るので、行は `conflict` のまま。

- **PC1 の `SAI_SD_A` は AF6**（中文版 V2.0 の値。英語版 V1.9 は AF7）。CH32H417QEU6 で AF を 5〜8 に変えて端子の変化を
  数えた。`curated/pin-functions-measured.json` を新設し、pin_functions の5行の basis に `measured:…` を足した。
  英語版が直って conflict が消えたら生成が止まるので、その項目を消す
- **`RNG_CR` の `RNGEN` は V307 も bit 2:1**。header と RM は揃って bit 2 だけと書くので、資料が一致していて実機だけが違う
  初めての field。`registers` の V307 は bits 2 → 2:1（confirmed → conflict、conflicts 260→261）。V407 は EVT の 2:1 に、H417 は揃っている資料に実測が付いた（3台とも 0x4・0x6・0x2 が書いたまま読める）
- 実測の位置を採る場所を、索引（`build_index`）から証拠（`extract_registers.settle_measured`）へ移した。それまで
  L103 の `FLASH_OBR` `DATA0`/`DATA1` と V205 の `HYS1_H`/`HYS2_H` は、`registers` が実測の位置なのに `conflicts` の
  `kept` が header の位置で、公開面の中で食い違っていた
- errata に2行: `rng-rngen-both-bits`（bit 2 だけだと語の7割が重複）・`rng-first-words-repeat`（始めた直後の語が毎回ほぼ同じ）
- ⬜ 残り: V303・V305・V317・V467 と H415・H416 の RNG は測っていない（errata の series には入れていない）

## 2026-12-31 中文版3冊（CH32H417DS0 V2.0・CH32H417RM V1.9・CH32V007DS0 V1.9）と EVT（H417・V407）の取り込み

英語版の3冊は前の版のまま（H417DS0 V1.9・H417RM V1.8・V007DS0 V1.8）。増えた conflict 33 行の大半は、中文版だけが直ったもの。

- **新しい型番2つ**: `CH32H417QFU6`（QFN128、Code FLASH 1984K、chip ID `0x4170060D`）と `CH32M007G8R7`（G8R6 の 105℃ 版）。
  どちらも中文版と EVT だけが名乗るので `reference`。ピンと機能の行数は兄弟（QEU6・G8R6）と同じ
- **ピン表の組み方が変わった**: 1本の番号列に型番を2つ縦書きで並べる（`QEU6`｜`QFU6`、`E8R6`｜`E8R7`）。
  `extract_pins.share_blank_columns` が束ね、`extract_pin_tables.expand_grades` が英語版の `V007E8R` を両方に対応させる
- **CH32V007/M007 の比較表の Code FLASH が 62K から 65K に変わった**。注によれば 62KB に BOOT 区 3328B を足した量で、
  使うには WCH-LinkUtility の設定が要る。`flash_bytes` は 62K（63488）のまま、65K は属性 `boot_code_area` に置く
- **片方の版にしか無い型番の属性名**は、同じ資料の兄弟の中英の対から借りる（`build_tables.borrow_labels`）
- **表番号の人の判断（review.json）を引き直した**。34件はすべて新版の表に対応が付いた。中文版の 28・31・35・38・43・46 章は番号を
  振り直したので、英語版との対が崩れないように 13 対を足し、中文版だけの表46-3（1984K の構成）を単独の表と記録した
- **EVT**: `RNG_CR_RNGEN` が bit 2 から bit 2:1 になった（V407 の RM は bit 2 のままなので conflict）。`FMC_Bank3` の番地が
  `0x40025460` に直り、RM と一致した
- ⬜ **残り: 英語版が改版されたら**、新型番の `reference` と耐圧などの conflict が解けるか、65K の注の英文を
  `extract_products.BOOT_INCLUDED` に足すかを見る
- ⬜ **残り: H417 の性能モード**（V5F 500 MHz・V3F 200 MHz、70℃以下）は `clock_max` に入れていない（既定は 400/160 MHz）

## 2026-12-22 CH32M030DS0 英語版 V1.2→V1.3 の取り込み

中文版（V1.3）に版が揃った。動いたのは M030 の行だけ（operating_conditions 3,926→3,931、conflicts 228→227）。

- `V_IOFFSET` の max が中文版と同じ `-8/+12` になり、conflict が1件解けた。電源の立ち上がり・立ち下がりの速度は
  `t_VDD`→`t_VHV` に直り、2行が confirmed になった。`I_2`（HSE の駆動電流）の条件は新しい版が書いていない（中文版と同じ）
- 狭い欄の折り返し2種（`V -`⏎`DD8`⏎`GND`、`VDD33-`⏎`0.4V`）は、別の commit（91bec74）で生成器を直した
- ⬜ **残り: 中文版と照合できていない行が5つ増えた**（`V_DD8`・`V_IH`・`V_IL`・`t_EXTIpw`・`t_r(IO)out`、en p.36、
  いずれも `reference`）。中文版の p.30 に同じ値があるが、`operating_rows` の「見出し語のあるページ＋次の1ページ」の
  窓の外にある。窓でなく表題で選べば届くが、全 family の行が動くので別に測ってから決める
- ⬜ **残り: 縦に結合した条件の欄を下の行が継がない**（`t_r(IO)out` の `CL = 50pF, VDD33 ≥ 3V` が空になる。同じ表の
  `t_f(IO)out` には付く）

## 2026-10 EVT 一斉改版の取り込み（2026-10-20）

WCH が全14 EVT パッケージを改版（目録の自動更新 0c662f2・c768d0e・08ec35b。CH32V003 は 1.0→2.2）。
PDF の原本は不変で、mirror の12 family repo が `catalog/sources.csv` の固定 commit から1〜2 commit 進んでいた。
`regenerate.py --full --verify` で取り込み。動いたのは EVT 由来の表だけで、**値の後退は無い**。

- **register_fields**（33,365→33,368）: WCH の header 訂正がそのまま入った。H417 `AFIO_EXTICR2` の註
  （`PA[2]`→`PA[10]` ほか56件）、`OPA_CTLRx_NSELx_2`・`SAI_SR_FLTH_2`・`DFSDM_FLTFCR3_FOSR_9`・M030
  `ADC_SMP12_1` の値の訂正、V407 `DMA_MADDR8_MA` の誤記→`DMA_MADDR9_MA`、V407 `AFIO_PCFR2_USART7_REMAP_*`
  （旧版は PARTIALREMAP1/2 が同値 0x400000 だった。新版 0/1/2/3 で remap_fields の RM 値と一致）、
  追加 `LPTIM_ISR_ARROK`・`SDMMC_SLV_FORCE_ERR`・V407 `EXTI14_PE`。register_blocks/layouts の hash はその追従。
  **既存の癖**: 値がフィールド全体のマスクと同じ define（`…_FULLREMAP` = 0b11）は `kind=field` に分類される
  （V003〜V407 に20行。V407 USART7 は今回この形になった）。改版で生まれた問題ではない。**同日に別commitで直した**（`extract_registers.full_value_parent`。同じ形の
  「全bitを立てる値」161行が `kind=value` に。bit 位置・mask は不変）
- **clock_enables** 429→428: X035 の rcc.h から `RCC_AHBPeriph_IO2W` が消えた（WCH 側の削除）
- **flash_geometry**: V103 に IAP サンプル（`UART_USB_IAP`）が加わり、`blank_check_word` に WCH 自身の
  根拠が付いた（R-31 で「DBから引けない唯一のfamily」だった件。実測は `note` に残る）
- **evt_examples** 1,608→1,653（例題の追加のみ。V103 に `INT` グループ新設）。中文版の目録が大小文字だけ違う綴り
  （`TIM_trigger`）で書く例題が2行になる既存の癖も同日別commitで直した（`build_evt_examples` が小文字で束ねる。→1,645）、**eval_boards** は X035 の
  ボードフォルダ名の変更（`CH32X035C8T6_R0`→`CH32X035C8T-R0` ほか。型番の対応は不変）
- **device_ids**: V003/V103 の EVT の型番表記が温度グレード無しに（`CH32V003F4P6`→`CH32V003F4P`）。値は不変
- **clock_configs**: H417/L103 の `evt_copies`（例題数の分母）だけ。設定値は不変

## 利用状況（優先順位の根拠）

| # | 誰 | 最初の問い |
|---|---|---|
| U1 | 買ってしまった人 | このピンは何？どう書き込む？Lチカの最短経路は？ |
| U2 | 選定する人 | 要求を満たす型番は？落とし穴は？ |
| U3 | 開発中の人 | この機能はどのピンに出せる？remap値は？例題は？ |
| U4 | 移植する人 | メモリマップ・割り込み番号・機械可読定義は？ |
| U5 | 原典に到達できない人 | 最新版は？いつ同期した？両言語あるか？ |
