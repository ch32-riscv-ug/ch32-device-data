# 目録（catalog/）

[English](README.md)

**何が存在し、何と呼ぶか**を決める表の説明です（[docs/data-layout.ja.md](../docs/data-layout.ja.md)）。
鍵の4表（`families`・`series`・`packages`・`cores`）は公開面なので `index/` に置きます。`products` はここに置き、
`index/parts.csv` の一部として公開します。文書・mirror・上流ツールの3表（`documents`・`sources`・`toolchains`）もここに置きます。
ほかの全部の表はここの名前——family・series・型番・package・core・文書・mirror の版——を鍵にして結合します。名前の追加や改名は全表に波及するので、
[worklist](../docs/worklist.ja.md) に記録して行います。

`products.csv` は識別（型番・series・family・package・掲載 datasheet）に加えて、比較表と
ordering 表を突き合わせた主要仕様（flash・SRAM・GPIO 数・温度）を**列ごとの確度と根拠つき**で
持ちます。利用者はこれを、全列を持つ [`index/parts.csv`](../index/README.ja.md) として読みます。

`toolchains.csv` だけは他の表の鍵ではなく、**上流のツールの版**を写した一覧です（結合先を持ちません）。

`pipeline/build/build_tables.py` が products/packages/series/families/cores を、`pipeline/build/build_documents.py`
が documents を、`pipeline/build/build_sources.py` が sources を、`pipeline/build/build_toolchains.py` が
toolchains を生成します。確度・根拠の読み方は
[evidence/README.ja.md](../evidence/README.ja.md) の「確定の基準」「根拠の種類」を参照してください。

### `families.csv` — 最上位

1行1ファミリー。どのシリーズを含み、どのdatasheet・reference manual・EVTが該当するか。文書の対応は日次同期している`manifests/documents.json`から取ります。全体像はまずここを見ます。

### `series.csv`

1行1シリーズ（CH32V006, CH32V203, …）。core・ISAと、配下の全packageが共有する値だけを持ちます。packageで変わる値は値も確度も空になり、products.csvへ降ります（**表では空でも「不明」ではありません**。生成READMEのSeries表はこの場合、型番側の実値を全部並べます——`128K/256K`。2026-08-27）。**シリーズとdatasheetは1対1ではありません**（CH32V203CCT6はCH32V205DS0に掲載）。

### `products.csv`

1行1注文型番。flash・GPIO数・温度など製品固有の値だけを持ち、**寸法系はpackage名でpackages.csvを参照**します。`listed_as`は比較表での略記（`CH32V208CB`→`CH32V208CBU6`、ワイルドカード`C6x6`→C6T6/C6U6）。

**どの datasheet にも載っていない型番が1つあります——`CH32V006K8U6`**（worklist F-76）。WCH は
実際に出荷していて、公式ボード `CH32V006K8U6-EVT-R0`・EVT の project ファイル
（`EVT/EXAM/APPLICATION/WUI/wui_demo.wvproj` と `.template` が `MCU=CH32V006K8U6` と宣言。EVT ツリー全体で
CH32V005/V006/V007 の型番を名乗るのはこの1つだけ）・EVT の device header のコメント・probe-rs 0.32.0 の
ターゲット一覧が名乗ります。いっぽう比較表と订购情報は 105℃ グレードの `K8U7` しか刷りません。
行にはそう言っている出所だけを書きます——`part_number_basis` は `evt:project+silicon:wch-linke`
（consumer がボードで chip ID `0x00600600`・flash 63488・UID を実測。`curated/parts-measured.json`）で、
残りの列は **`rule:pn-temp-grade-sibling`**（末尾の温度グレードの桁だけが違う型番）から来ます。
目録で実測すると、**両方の桁がグレードである5組はそれ以外の列が完全に一致**し、一致しない唯一の組
（`CH32M030C8U3`/`C8U7`）の `3` はグレードではなく封装の変種——だから規則は両方の桁がグレードで
あることを条件にします。実機だけでは行を作りません。WCH の資料がその型番を名乗っていることが先です。

兄弟の比較表の属性も写します（`evidence/product_attributes`、根拠 `rule:pn-temp-grade-sibling`、確度
`reference`）。これで `index/capabilities` と `index/parts` の周辺の列が、この型番についても「USB が無い」を
言えます（何も言わないのではなく）。datasheet もこれを裏づけます: CH32L103 の注は「K8U7 は温度範囲が広いほかは
K8U6 と同じ性能」と書きます（表で K8U7 の CAN FD が空なのはセルの抜け）。

**例外が1つあります（ユーザーの判断）: `CH32V006F8U6`**（2026-12-08）。WCH の資料はこの型番を名乗りません——
datasheet と WCH の型番の一覧は `F8U7` だけ、EVT は温度の桁の無い `CH32V006F8U`（`CH32V006F8U-0x006206x0`）を
書きます。ただ、この名前で売られていて（WeAct Studio の「CH32V006F8U6 CoreBoard」）、ユーザーは `F8U7` と
書かないことを選びました。ベンチの石は chip ID `0x00620620` を読み、EVT の F8U の ID に合います。行は `K8U6` と
同じく兄弟の `F8U7` から作り（`rule:pn-temp-grade-sibling`、温度はグレードの桁から）、`part_number_basis` に
名乗った者を書きます: `listing:weact+manual:user+silicon:wch-linke`。判断と理由は
`curated/parts-declared.json` に記録しています。次の例外もそこに書き、ユーザーがはっきり決めたときだけ足します。

`flash_bytes`は**零等待で実行できる領域**（linker scriptの`FLASH`に入る量）です。
CH32V303/305/307のdatasheetは「Code FLASH（字节）480K」と「Flash（字节）256K」を
別の列で持っていて、前者はdie上のprogram flash全体、後者が零等待領域です。
同じフィールドに寄る列が2つあるときは**より具体的な綴りをpromote**し、
負けた側は`product_attributes.csv`へ落とします（480Kも事実なので消しません）。
振り直せるpartは`memory_configs.csv`を参照してください。

**CH32X305/X315の`flash_bytes`は192Kです。** 比較表の列は480Kの1つしかなく、
分割は脚注の散文（「480KB闪存包含192KB的零等待程序运行区域」）にあります。
文が総量と零等待量の両方を書いているので、そこから零等待側を取ります
（480Kは`code_flash_bytes`として`product_attributes.csv`に残ります）。
EVTの`Link.ld`も7本すべて192Kを基準にしています。CH32H41xは当てはまりません——
比較表の列が「非零等待Code FLASH」と名乗っていて、**零等待で走るFLASHが無い**
（零等待のコード領域はSRAM側のITCMにあります）。

`sram_bytes`は逆に**過小でした**。CH32H41xのdatasheetは合計を表に書かず、
ITCM 128K・DTCM 256K・共有領域 512Kの3行に分けて書きます。合計896KBは
本文の「内置総容量896K字節のSRAM」と一致します（F-15）。3行は
`product_attributes.csv`に残してあります。

### `packages.csv`

1行1package名の**マスタ表**。body size・pin pitch・lead数はpackageの属性なのでここに正規化し、productsには持たせません。根拠は全productのordering表記載の集約＋PACKAGE.PDF（封装寸法図面、`WCH-common`にmirror）の両言語目次＋package名の数字です。同名packageが複数ファミリーで違う寸法を主張すればconflictとして現れます（現在0件）。今は全部の値が`confirmed`で、QFN12・QFN20L・QFN26C3・QSOP24のlead数は製品の表が言わないため、package名の数字とpin定義表の一致を根拠にします（`rule:package-name+pin-table`）。

### `cores.csv`

1行1 QingKe core。coreのISA仕様（core manual一覧表、両言語確認済み）と、どのmanualに書いてあるかを持ちます。series.csvのISAはchip側datasheetの記述で、coreの任意実装部分（V3Bの[M][B]等）をchipがどう選んだかを表すため、cores.csvのISAとは別の事実です。

### `documents.csv`

1行1文書。`CH32L103DS0.PDF`という名前だけでは場所が分からないため、**中国語/英語それぞれのオリジナルページ（.html）・ダウンロードURL・mirror（GitHub raw）URL**と版数を持ちます。除外文書も`status`付きで載る完全なカタログです。EVT（ZIP）はarchive自体をmirrorに置かないため、mirror URLは展開済みツリーを指します。

### `sources.csv`

**どの版の原典を読んで生成したか。** 1行1 family。

このリポジトリは原典を自分の中に持たず、`/home/mt/dev_wch/<FAMILY>/`にある
**別々のgitリポジトリ（mirror）**のPDFとEVTを読みます。mirrorはGitHub Actionsが
毎日15:07 UTCにWCHから取り直してcommit/pushするので、**入力が勝手に動きます**。
版を控えておかないと、生成物の差分の原因が

1. 抽出のコードを変えた
2. mirrorが更新された
3. 誰かが再生成を忘れた

のどれなのか区別できません。`pipeline/build/build_all.py`は入力とコードが同じなら何度
回しても差分が出ない（実測済み）ので、**版さえ控えれば差分は1か3に絞れます**。

**生成時刻は入れていません。** 入れると回すたびに行が変わり、「差分が出たら異常」
という判定そのものが使えなくなります。控えるのはcommit hashと、そのcommit自身が
持つ日付だけ——どちらも再実行で動きません。

`dirty`はmirrorに未コミットの変更があったという印で、立っている行は
**commit hashが読んだ中身を説明しません**。`tools/check_tables.py`が落とします。

この表は`evidence/`を作り直す一連の実行の中で回します。mirrorを同期した後・生成の
前後どちらでもよいですが、**生成の途中で同期しないこと**。


### `toolchains.csv` — 上流のツールの版

**MounRiver が「いま最新」と言っている配布物**の一覧です。1行1ファイル。ArduinoCore-CH32RV を
建てるのに要る IDE（MounRiver Studio）・RISC-V ツールチェーン（`MRS_Toolchain_*`）・
ベンダのチップ対応パックが対象で、`.github/workflows/toolchains.yml` が毎週取り直します。

版の情報は <https://www.mounriver.com/download> にしか出ませんが、あのページは Vue の SPA で、
中身は公開 JSON API（`https://api.mounriver.com/mountriver/api/version/…`）から来ています。
`pipeline/build/build_toolchains.py` の docstring にどの endpoint が何を返すかを書いてあります。

| 列 | 意味 |
|---|---|
| `kind` | `toolchain`（`MRS_Toolchain_*`）/ `ide` / `ide-community` / `components`（ベンダのチップ対応パック） |
| `edition` | IDE は製品系列（`mrs1` / `mrs2` / `community`）、`components` は**ベンダ名**（`wch` ほか）。`toolchain` は空 |
| `os` / `arch` | `windows`・`linux`・`macos` / `x86`・`x64`・`arm64`。上流の綴り（`MAC`・`X64`）ではなくこちらで正規化した語彙。上流が bits を言わない行は**配布ファイル名の語**から取る（言っても書いてもいなければ空） |
| `version` | 上流の版番号。`components` だけは連番（`verIndex`）で、実体の日付はファイル名にある |
| `file` | 配布ファイル名（`MRS_Toolchain_Linux_X64_V240.tar.xz`） |
| `size_bytes` | 配信されている実サイズ（生成時に HEAD で確かめた値） |
| `released` | 上流の掲載日 |
| `download_api` | **URLを返すAPI**。叩くとその場で有効なダウンロードURLが返る |

**ダウンロードURLを直接は持ちません。**上流の URL は署名つきで、しかも**要求した側のIPに
紐付きます**（`?sign=…&from=<IP>`）。表に書き写しても他のホストからは 403 になるので、
代わりに URL を返す API を持ちます。使う側はこうします:

```sh
curl -s "$(grep MRS_Toolchain_Linux catalog/toolchains.csv | cut -d, -f9)" | python3 -c 'import json,sys; print(json.load(sys.stdin)["result"])'
```

確度は「掲載」と「配信」の2つの出所で決まります。`confirmed` = 掲載されたファイルが実際に
配信されている（署名URLを解決して HEAD 200。上流がサイズを言う行はサイズも一致）、
`conflict` = 配信されているサイズが掲載と食い違う、`reference` = 掲載のみ（`--no-verify`）。

**旧版は表に入れません**（「いま最新」だけを持ちます）。IDE の旧版は
`uv run pipeline/build/build_toolchains.py --history` で上流の一覧が出ます。ツールチェーンの旧版は
上流のAPIが持っていません。

なお [worklist](../docs/worklist.ja.md) の「載せないもの」——ツールチェーンの**チップ別対応状況**
——とは別物です。あちらは人が書き写すしかなく検出手段がないので載せません。こちらは上流が
公開している版の一覧そのもので、毎週機械が取り直し、上流が壊れれば run が赤くなります。


## 全表の結合キー

`tools/check_tables.py` が全参照の結合可能性を機械検査します。1列の参照（その中の `check()`）:

```
series.family / products.family / packages.families           → families.family
adc_internal.family / adc_triggers.family / dac_triggers.family / adc_dual_modes.family / exti_lines.family / timer_itr.family / opa_cmp_selects.family / clock_configs.family / clock_enables.family → families.family
clock_init.family / clock_prescalers.family / clock_sources.family → families.family
clock_symbols.family / debug_data.family / dma_requests.family   → families.family
eval_boards.family / evt_examples.family / evt_variants.family   → families.family
feature_tags.family / features.family / flash_geometry.family    → families.family
flash_program_method.family / interrupts.family / memory_map.family → families.family
opa_cmp_registers.family / pin_alternate.family / register_blocks.family → families.family
register_fields.family / register_layouts.family / sources.family → families.family
systick.family / timers.family / usbpd_plumbing.family           → families.family
option_bytes.family / esig.family / device_id_addresses.family   → families.family
products.series / remap_fields.series / errata.series            → series.series
operating_conditions.series / absolute_maximum_ratings.series    → series.series
feature_tags.series / features.series / pinout.series            → series.series
pvd_levels.series                                                 → series.series
pins.part_number / pin_functions.part_number / pinout.part_number → products.part_number
product_attributes.part_number / evt_variants.part_number        → products.part_number
memory_configs.part_number / eval_boards.parts / link_firmware_issues.target → products.part_number
products.package                                                 → packages.package
series.core / families.cores                                     → cores.core
series.datasheets / products.datasheet / families.datasheets     → documents.document
families.reference_manuals / families.evt / cores.manual         → documents.document
pvd_levels.datasheet                                              → documents.document
pins.datasheet / pin_functions.datasheet / features.datasheet    → documents.document
absolute_maximum_ratings.datasheet                               → documents.document
```

複数列にまたがる参照と、列の中の値を読む参照:

```
pin_functions.(part_number, pad)                    → pins.(part_number, pad)
pinout.(part_number, pad, pin)                      → pins.(part_number, pad, pin)
pinout.(part_number, pad, route, signal)            → pin_functions.（同じ4つ組。route だけ RM 格子の値を採る行がある）
pin_functions(route=af-N).(part_number, pad)        → pin_alternate.(family, pad)
remap_routes.(series, selector)                     → remap_fields.(series, selector)
remap_routes.value                                  → remap_fields.valid_values
register_blocks.(family, type) / registers.(family, type) → register_layouts.(family, type)
option_bytes（OB の block）                          → register_blocks.(family, block)
option_byte_fields.family                           → option_bytes.family
link_firmware_issues.(device, mcu)                  → link_firmware.(device, mcu)
clock_configs.(family, hpre|ppre1|ppre2)            → clock_prescalers.(family, field, divider)
clock_configs.(family, pll|outside_rccの各記号)      → clock_symbols.(family, symbol)
clock_init.(family, function)                       → clock_configs（の設定）
clock_configs.condition / clock_sources.condition / interrupts.condition の macro → evt_variants.(family, macro)
dma_requests の variant                              → evt_variants.(family, macro)
```

索引の表は、元の証拠の表に含まれることも見ます（`pinout` と conflicts は上か `index/README.ja.md`）:

```
index/routes                                        → remap_routes
index/register_map.(family, block)                  → register_blocks
index/register_map.(family, type, register)         → registers
index/dma                                           → dma_requests
index/capabilities                                  → product_attributes
```

`tools/check_docs.py` が、`tools/check_tables.py` の `check()` の参照がすべて最初の一覧に載っていることを両言語で見るので、参照を足してこの頁に書き忘れることはありません。

表ごとの生成器は `tools/check_tables.py` の `COLUMN_SOURCES`（表の列を決めているモジュール）が一覧で持ちます。それが全部 `pipeline/publish/regenerate.py` の順序に載ることも `check_tables.py` が見ます。生成の順は [pipeline/README.ja.md](../pipeline/README.ja.md) にあります。
