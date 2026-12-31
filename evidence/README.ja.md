# 証拠（evidence/）

[English](README.md)

**資料は何と書いているか**を、行ごとに出所（`basis`）と確度（`confidence`）を付けて写した
15 表で、索引（[`index/`](../index/README.ja.md)）の材料です。資料の事実のうち、そのまま公開する表は `index/` に置いています（[docs/data-layout.ja.md](../docs/data-layout.ja.md)）。綴りは原典のまま——
`pin_functions.signal` は `TX1` / `UTX` / `USART1_TX` と資料どおりに揺れ、`pad` は
`PA0-WKUP` と装飾ごと持ちます。資料どうしが食い違えば値を直さず `conflict` にして両方を残します。
**引く**ための表（語彙で揃えた名前・結合済み・型番ごとに割ったもの）は
[`index/`](../index/README.ja.md) にあり、鍵の表（family・series・型番）もそこにあります。

**テーブルごとの信頼度（どこまで固いか・既知の穴）は
[docs/table-reliability.ja.md](../docs/table-reliability.ja.md)**、用語は
[docs/glossary.ja.md](../docs/glossary.ja.md) にあります。

## 列の種類

| 種類 | 例 | 規則 |
|---|---|---|
| 資料の綴り・値 | `signal`・`pad`・`parameter`・`request`・`define` | そのまま。型だけ揃える（数・hex・単位） |
| **付与識別子** | `remap_fields.selector`・`operating_conditions.symbol`・`product_attributes.attribute`・`pins.kind`・`clock_symbols.role`・`opa_cmp_registers.unit` | 資料が名前を付けていないものに repository が付けた鍵。資料の綴り（`field`・`parameter`・`label_zh/en`・`type`）が同じ行に残る |
| 目録の鍵 | `part_number`・`series`・`family`・`document` | 正規化した名前（結合のため） |
| 出所 | データの列のあとの `confidence`・`basis`（`products` は列ごと） | 全行に付く |

語彙で導出した列（`peripheral`・`role`・`port`・`gpio`、pin から数えた `channels`）は
ここには**無く**、索引にあります。

**証拠の表はどれも契約ではありません。** consumer が読むのは [`index/`](../index/README.ja.md) の下だけで、そこが公開面の
全部です。資料の事実のうち、そのまま公開する表は `index/` に直接書かれ、ここにはありません（一覧は
`pipeline/common/paths.py` の `PUBLISHED` と索引の README）。

## 各ファイル

### `pins.csv` / `pin_functions.csv`

**注文型番単位**です。pins.csvは1行1(part_number, pin, pad)で「この型番のlead Nにどのpadが載るか」、pin_functions.csvは1行1(part_number, pad, signal, route)で「この型番のpadが持つ機能」。datasheetのpin表は1つのpinoutを複数型番で共有します（表題が適用範囲を宣言: `CH32V103x8x6`、`CH32V006（除F4U6以外）`、`TSSOP20(F8)`）が、その解決は生成時に済ませてあり、**行はpart_numberでそのままproducts.csvと結合できます**。共有していた事実はメタ側のdatasheet/table列（出典）に残ります。

#### `route`の値の意味（**「デフォルト」が2つの別々のことを指します**）

`route`は**datasheetのpin表の列そのもの**です。全12 familyが同じ4列を持ちます（列見出しを実測して確認）。

| `route` | 出所の列 | 意味 | **電源投入直後に動くか** | 行数 |
|---|---|---|---|---|
| `main` | 主功能（复位后）/ Main function (after reset) | リセット直後にそのpadがやっていること | **動く** | 4,510 |
| `default` | 默认复用功能 / Default alternate function / 引脚功能 | remapレジスタを触らず（値0のまま）**AFモードにしたら**出る機能 | **動かない** | 9,335 |
| `remap-N` | 重映射功能 | AFIOのremapフィールドに N を書く | 動かない | 9,869 |
| `af-N` | 同じ列にAF番号が併記される（`SDA(AF7)`） | そのpadのAF番号に N を書く | 動かない | 4,507 |
| `alias` | pad名の欄の括弧（`LO1\n(PA0)`） | **機能ではない**。そのpadの**GPIOとしての名前**を資料が別名として添えたもの | — | 30 |
| 空 | — | 経路番号が資料になく要確認 | — | 242 |

#### `alias`——pad名にGPIO名が括弧で付くとき（CH32M007 / CH32M103）

CH32M007とCH32M103のゲートドライバ出力は、pin表のpad欄が **`LO1` と `(PA0)` の2行**です。
pad の名前は`LO1`で、括弧はその足が素のCH32V007ではPA0であること（GPIOとしての名前）を
言っています。逆にCH32M030は同じ種類のpadを`PB9`と書いて`HO0`を`default`機能の側に置きます
——**同じ物理を資料が反対向きに書いている**ので、どちらにも寄せずに資料の向きのまま持ちます。

| 資料の書き方 | `pins.pad` | `pin_functions` の行 |
|---|---|---|
| CH32M030: pad `PB9`、既定代替機能 `HO0/TIM1_CH1` | `PB9` | `(PB9, HO0, default)` `(PB9, TIM1_CH1, default)` |
| CH32M007: pad `LO1 (PA0)`、主機能 `LO1` | `LO1` | `(LO1, LO1, main)` **`(LO1, PA0, alias)`** |

**見方**:
- 「M007のPA0はどの足か」→ 索引`index/pinout.csv`で`port=A, gpio=0`を引く（`port`/`gpio`はaliasからも埋める）。証拠だけで辿るなら`pin_functions`の`signal=PA0, route=alias`から`pad`→`pins`の`pin`
- 「M007のLO1はどの足か」→ `pins`で`pad=LO1`
- `alias`の行は**機能の一覧に混ぜないでください**（索引`index/pinout`には機能として載せず、生成READMEでは
  pad名の隣に`LO1 (PA0)`と出す）。PA0としてGPIO出力に使えるかは資料が言っていないので、
  この表も言いません
- `tools/check_tables.py`が、alias行のsignalがGPIO名であること・padがGPIO名でないこと・
  padごとに1つであることを見ます

**`default`は「設定しなくても動く」ではありません。** 「remapを書かなくても届く」です。リセット直後のGPIOはフローティング入力で、**GPIOモードを代替機能にするまで代替機能は出ません**。AF方式のfamilyでも同じで、`GPIOx_AFLR`のリセット値0がAF0を選ぶことと、GPIOモードを代替機能にすることは別の設定です。

具体的には、**UARTは`main`が1行もありません**（TX/RXは全部`default`/`remap-N`/`af-N`）。電源を入れただけではUARTは出ません。`main`に出るのは`SWDIO`/`SWCLK`/`BOOT0`/`BOOT1`と、専用padのリセット機能（`NRST`・`OSC_IN`/`OSC_OUT`・`XI`/`XO`・Ethernetの`MDI*`・USB3.0の`SS*`）だけです。

#### **どちらの列に書くかはfamilyで揃っていません**

同じSWDが、datasheetによって主功能列だったり既定代替功能列だったりします。

```
主功能列に書く:       CH32L103 / CH32V103 / CH32V20x / CH32V307
既定代替功能列に書く:  CH32H417 / CH32M030 / CH32V003 / CH32V006 / CH32V205 / CH32X035 / CH32X315
両方に出る:           CH32V407
```

CH32L103はPA13の主功能を`SWDIO`と書き、CH32X035はPC18の主功能を`PC18`（GPIO）、既定代替功能を`DIO`（＝SWDIO）と書きます。**物理的にはどのfamilyもリセット時にSWDが生きています**（それでデバッガが素で繋がる）。列の違いは資料の書き方の違いです。

**なので「リセット時に生きているか」を引くときは`main`だけを見ないでください。** `main`で引くと7 familyのSWDを落とします。`pipeline/build/build_readme.py`が`main`と`default`の両方を見ているのはこのためです。

`route`は資料の列を保つ（綴りと出所が証拠なので変えない）方針なので、この揺れの吸収は読む側の仕事です。

両言語照合で吸収している表記ずれ: 表番号のずれ（X315はzh`表2-1-1`=en`Table 2-1`。表題中のシリーズ名で照合）、列見出しの綴り（`QFN48×7`、`QFN28(6)`、zh`LQFP64M`=en画像`LQFP64`は表内の消去法でペアリング）、1列が複数packageを兼ねる見出し（`LQFP48/QFN48X7`は成分ごとに登録）。

**pin表とRMのremap格子が食い違う行**は、**値はpin表のまま**`conflict`にし、basisに`!rm-remap-grid(route=remap-2)`と格子の値を並べます（格子が2つ以上の値に置くときは`;`で並べる）。格子の値を採るのは索引`index/pinout.csv`の側です。現在この形の行は0です。
**CH32V103のdatasheetは接尾辞を値として書かない**——remapしている機能を値に関係なく全部`_1`と書きます（`TIM3_CH1_1`をPB4とPC6の両方に、`TIM2_CH3_1`をPB10に。RMの表10-12はPB4=2・PC6=3、表10-11はPB10を値2と値3に置き、値1のCH3はPA2のまま。値1ではPB10にPWMが出ないことを実機でも確かめた。F-27）。pin表は「remapしている」としか言っていないので食い違いではなく、`conflict`にしません。route列はpin表の綴りのまま、basisに**格子が置く値の全部**を`rm-remap-grid(route=remap-2;remap-3)`のように`!`無しで並べます（既定のpadが別の値でも使われるなら`default;remap-1`）。`index/pinout.csv`はそれを1値1行に開き、pin表が書いた値でない行は`reference`です（`build_candidate.REMAP_SUFFIX_NOT_VALUE`）。

### `product_attributes.csv`

比較表の**全属性を縦持ち**で保持します（列に昇格済みのflash/sram/pin数/GPIO/温度/packageは除く）。両言語はラベルの語が違う（`定时器`↔`Timer`）ため、**正規化した値の並びのLCSで行を対応付け**ます——翻訳は表の行順を保つので、同値同順は同じ行です。対応付いて値が違う行はconflictになります（例: CH32H417WEU6のOPA数はzh=1/en=2で本物の食い違い）。`label_zh`/`label_en`に原文ラベルを残しています。

**`order`は資料の行の並び**です。比較表は関連する行を固めて組んでいるので、属性名のアルファベット順に並べ替えると読みにくくなります。ファイルもこの順で並びます。

**`label`は表示用の見出し**です。`value`と同じ作法で、英語版が言っていればそれを、無ければ中文を訳したものを置きます（原文は`label_zh`/`label_en`に残ります）。**中文が混ざらないのはこの列だけ**なので、表示にはこちらを使ってください。

**`group`は見出しの上の段**です。比較表の見出し列は2段組みで、`label`はそれを繋いだ全体（`Communication interfaces CAN`）を持ちます。下の段だけが要るとき（表示するとき）に上の段を剥がせるよう、分けて持ちます。`group`は必ず`label`の接頭辞です。

剥がすかどうかは読む側が決めます。目安は2つ——剥がすと別の行と同じ名前になるとき（`ADC/TKey Unit`と`HSADC Unit`）と、剥がすと普通の英単語しか残らないとき（`Unit`・`Voltage`）は剥がさない。略語か数を含んでいれば（`CAN`・`Basic (16-bit)`）それ自身が何かを名指しているので剥がせます。`attribute`列（結合キー）は**繋いだ全体から作る**ので、剥がしても衝突しません。見出しの段の切れ目が行末ハイフン（`General-`／`purpose timer`）なら空白を入れずに繋ぎます（`pipeline/common/wrap_rules.py`。`attribute`はどちらの綴りでも同じslugになる）。

### 同じlead番号を複数のpadが持つ行

**`(part_number, pin)`は主キーではありません。** 1本の足に2つのpadが出ていることがあり、datasheetはそれを**番号のセルを縦に結合して2行に掛ける**ことで書きます（`CH32L103F8U6`は結合を使わず`17`を2度書いていて、同じことを別の書き方で言っています）。96箇所あり、意味は4通りです。

| 形 | 件数 | 意味 |
|---|---|---|
| `gpio` + `gpio` | 65 | **チップ内部で短絡されたIOペア**。`PA11`と`PA13`が同じ足 |
| `gpio` + `other` | 15 | `BOOT0`と`PB9`のような、機能padとIOの共用 |
| `power` + `power` | 12 | 小さい封装で基準電圧を電源に寄せたもの（`VREF-`と`VSSA`） |
| `power` ×3 | 2 | `VS1`/`VS2`/`VS3` — 同じ電源節点 |
| `gpio` ×3 | 2 | 8ピン品。3つのIOが1本に出る |

**内部接続であることを別の列や表記では持ちません。** 番号が一致していることがそれそのものなので、`(part_number, pin)`で引けば相手が出ます。`PA13 (PA11)`のような表記を足すと、同じ事実が2箇所に分かれて食い違い得るうえ、検索の邪魔になります。

**「両方を同時に出力にしてはいけない」も列を持ちません。** 同じ`pin`に`kind=gpio`の行が2つ以上あることから導けます——datasheetの注記がそう書いています:

> the PC10 and PC17 pins are short-joined inside the chip, and **both IOs are prohibited from being configured as output functions**（CH32X035DS0 注記4）

電源padの共有（`VS1`/`VS2`/`VS3`、`VREF-`と`VSSA`）は同時使用が当たり前なので、`kind`が自然に両者を分けます。

読み方は資料の別の場所で検算できます。CH32L103の注記8は`F8U6`について`PB1`/`PB10`・`PB6`/`PB13`・`PA12`/`PA14`・`PA11`/`PA13`の**4組を名指し**していて、結合セルから復元した4組と一致します。CH32V407の`VREF-`と`VSSA`が同じ足になるのは、電気特性表の`V_REF- is equal to V_SS`が独立に裏付けます。

#### 資料が「使わない」と書いた足（`kind=nc`）

何も出ていない足にも番号があり、pin表はその行を印刷しています。同じ文書群がその行のpad欄を4通りに綴り——`NC`・`NC.`・`未使用`・`Unused`——型と機能の欄は空です。この行も持ちます。padの綴りは`NC`に揃え、`kind=nc`（露出パッドの番号を`EP`と綴るのと同じ正規化）、`pin_functions`の行は持ちません。5型番の8 lead（CH32V203RBT6の47/48、CH32V205VCT6とCH32V303/307/317VCT6の73）。

**数がそのまま検査になるので落としません。** LQFP100の足は1〜100の100本しかない、と`index/packages.pin_count`が言っていて、これはpin表の読みをpin表**以外**の出所で測れる唯一の不変条件です（`tools/check_tables.py`の`pin_numbering`）。落としていたときの実害は「無くなる」だけではありませんでした——pad欄をpad名と見なせないと、CH32V203RBT6のlead 47は**直前の行のpad名を継いで`VDD_2`になり**、LQFP64Mの表がそこに置いていないpadが表に出ていました（worklistのF-49）。

### `timers.csv`

**「このタイマのカウンタは何ビットか」**を機械可読にした表です。比較表は`Timer General-purpose TIM4 (32-bit)`のような**文**をseries粒度で持つだけで、綴りも`ADTM`/`GPTM`/`高级定时器`と揺れます。consumer側が32bitタイマの一覧を手書きすると、そこが間違ったときに周期の計算が静かにずれます。

出所は**RMのregister見出し**です。見出しが種類と対象タイマを、直後のfield表が幅を言います。

```
14.4.10 高级定时器的计数器（TIMx_CNT）（x=1/8）      [15:0] CNT[15:0]  → advanced 16bit
15.4.11 通用定时器的计数器（TIMx_CNT）（x=9/10/11/12） [31:0] CNT[31:0]  → 32bit
```

チャネル数（`channels`・`complementary`）はこの表には無く、pinに出ている機能から数えた導出として索引の[`index/timers.csv`](../index/README.ja.md)が持ちます。`update_vector`は`interrupts.csv`から引きます。高級タイマはベクタが4本に割れるので（`BRK`/`UP`/`TRG_COM`/`CC`）、**更新割り込みの`TIMn_UP`を名前で選びます**。

**幅がvariantで変わるものがあります。** CH32V20xのTIM5がそれで、RMの注が

> 注：32位的TIM5_CNT仅适用于型号为CH32F20x_D8W、CH32V20x_D8、CH32V20x_D8W系列的产品，其他系列芯片的TIM5_CNT为16位。

と書きます。名指しされたmacroを`condition`に置き（`interrupts.csv`と同じ持ち方）、`confidence`は`reference`。**同じRMを共有する別familyがそのvariantを持たない場合は`conflict`**にします——CH32V307はCH32V20xとRMを共有しますが注のvariantを持たないので、32bitと言い切れません。

### `flash_geometry.csv`

**低レベルflash APIの前提**です。`products.csv`は容量しか持たず、消去単位と書き込み粒度はfamilyごとに違います。

| 列 | 意味 |
|---|---|
| `page_erase_bytes` | 標準ページ消去の単位（1K/2K/4K） |
| `fast_erase_bytes` | 快速ページ消去の単位（64B/128B/256B）。V407/X315/H417は**per-pageの快速消去を持たず**ブロック消去のみ（空） |
| `fast_program_bytes` | 快速ページ書き込みの単位 |
| `block_erase_bytes` | 快速ブロック消去の単位（32K。V205は64K） |
| `flash_mode_bit` | 消去単位を切り替える flash モードの bit（`REGISTER.FIELD[bit]`）。いまは CH32H417 の `FLASH_CFGR0.DBMODE[28]` だけ。`page_erase_bytes`/`block_erase_bytes` はこの bit が 0（single）の値 |
| `page_erase_bytes_dual` / `block_erase_bytes_dual` | bit=1（dual flash mode）での標準ページ消去・快速ブロック消去の単位（H417 は 8K / 64K）。driver の @brief（`4KB or 8KB`）の大きいほうを、RM のレジスタ表が DBMODE=1 の説明で名指す寸法（`当DBMODE=1时，执行扇区（8KB）擦除操作`）と突き合わせ、一致したときだけ置く（`basis` の `rm-dbmode(...)`）。ch32rv 0010: DBMODE=1 の H417QEU6 に 4 KiB のつもりで PER を掛けると 8 KiB 消えた |
| `program_word` | `FLASH_ProgramWord`/`ProgramHalfWord`がdriverにあるか。**空＝快速ページ経由のみ**（L103/M030/V006/V205/X035） |
| `erased_read_word` / `erased_read_half` / `erased_read_byte_even` / `erased_read_byte_odd` | 消去後に読み出される値を**RMの原文のまま**。2系統ある——`0xFFFFFFFF`系（RMは`字读- 0xFF`と8bit幅で書くので列も`0xFF`）と`0xe339e339`系。4つの幅を全部書いているのは`0xe339e339`系だけで、他はwordしか書かないので残り3列は**空**（RMが言っていないので導出しない） |
| `blank_check_word` | **word読みと突き合わせる32bit値**。通常はWCH自身のEVT IAPサンプルが`*(uint32_t*)FLASH_Base`と比較する値（APPが焼かれているかの判定）。RMとは別の出所なので列を分ける——`0xFF`系のfamilyはここで初めてword幅が確定する。CH32V103 は長くサンプルにblank判定が無く他repoの実測を引用していたが、2026-10 の EVT 改版で IAP サンプル（`UART_USB_IAP`）が加わり、いまは全familyがEVT由来（実測は`note`に残す） |
| `zero_wait_note` | `flash_bytes`（零等待領域）と総容量の関係。option byteで動くfamilyは`memory_configs.csv`、総容量は`product_attributes`の`code_flash_bytes`を指す |
| `note` | RMが消去後の値を書いていないfamilyではその旨と、他repoの実測（あれば）も書く（flash モード依存は 2026-10-21 から `flash_mode_bit`・`*_dual` の列） |

**consumerが比較に使うのは`blank_check_word`です。** どのfamilyでも「word読みの結果そのもの」で幅が揃っています。`erased_read_*`は**RMの原文のまま**で、RM側の幅が揃っていません——`0xe339e339`系は4つの幅を全部書き、`0xFF`系は`字读- 0xFF`と8bit幅でwordの結果を書きます。つまり`erased_read_word`をfamily間で比べると違う幅を比べることになりますが、`blank_check_word`ならなりません。

出所は**EVTのflash driverの`@brief`**（`page size 4KB`・`1page = 256Byte`）と**RMの闪存章の本文**（`标准页（1K字节）`・`快速编程按页（128字节）`）の2つで、突き合わせて確度を決めます。**実際に食い違いが1件**あります——CH32V103のdriverは`ProgramPage_Fast ... 256Byte`と書きますが、RMは`快速编程按页（128字节）`、同じdriverの消去側も128B、`ROM_ERASE`の引数条件も`StartAddr%128 == 0`。EVTコメントの写し間違いと判断して値は128、`conflict`で両論を`basis`に残しています。

消去後の読み出し値は同じ闪存章の——標準ページ消去と快速ページ消去の**両方の直後に付く**`注：`——から採り、**中文版を一次**にします（英訳は5通りに揺れ、32bit値の`word`を`byte`と誤訳する版がある）。中文版にこの注が無いのはCH32M030だけで、そこはen版から採って`basis`に`rm-en(...)`と書きます。CH32V003とCH32V103はzh/enとも記述が無く、`erased_read_*`は空のままで`note`にその旨を書きます。`blank_check_word`には値が入ります——どちらもEVTのIAPサンプルからです（CH32V103 は 2026-10 の EVT 改版で加わったサンプル。それまではch32rvがCH32V103R8T6で読んだ実測を`measured:ch32rv(...)`として引用しており、その実測は`note`に独立の裏付けとして残しています）。`blank_check_word`はEVTのIAPサンプルから読み、`basis`にファイルと行番号を書きます。

### `flash_program_method.csv`

**粒度ではなく順序**です。`flash_geometry.csv`は消去単位と書き込み粒度を持ちますが、**その bit をどの順に叩くか**が無いため、consumerはfamilyごとに実機で当てるしかありませんでした。実害も出ています——CH32X035をPgStart方式で実装するとprogramが**まったく無反応**（消去は全familyで共通なので「消えているのに書けない」状態になる）。

| 列 | 意味 |
|---|---|
| `program_method` | 快速ページ書き込みの手順を、**RMが名指す制御bit**で表す。2系統——`fast page, <N>-bit buffer writes (FTPG + BUFRST/BUFLOAD, then STRT)`と`fast page, direct writes (FTPG, then PG_STRT)` |
| `program_buffer_load_bits` | buffered系で**bufferに一度に積む幅**——`32`/`64`/`128`。bufferを持たないdirect writes系は空 |
| `program_commit` | 実際に書き込みを起動するもの——`STRT (bit6)`か`PG_STRT (bit21)` |
| `erase_method` | 快速消去の手順。per-pageの快速消去を持たないfamily（V407/X315/H417）はその旨とブロック消去のbitを書く |
| `ctlr_bit_names` | その familyの`FLASH_CTLR`のフィールド名を**`register_fields.csv`の綴りで**。RMは`FTPG`/`BUFRST`、EVT headerは`PAGE_PG`/`BUF_RST`と同じbitを別名で呼ぶので、2つの表をjoinするconsumerには後者が要る |
| `undocumented_note` | driverが行うのにRMが一切書いていない手順 |

出所はRMの**番号付き手順**（`4）设置FLASH_CTLR寄存器的FTPG位…`。中文版を一次）と、EVTのdriver（`FLASH_ProgramPage_Fast`と、`FLASH_BufLoad`/`FLASH_BufReset`が在るか——buffered系はbuffer書き込みを別関数に分けているので、関数の有無が系統の印になる）。

**bufferの幅はbuffered系でも同じではありません。** V003/V006/V205/X035/L103が`32`、**CH32M030が`64`**、**CH32V103が`128`**で、familyの幅より小さい単位で積むと**エラーも出ずに内容が壊れます**。ch32rvがCH32V103で踏んだのがまさにこれで、DMI経由のword単位の積み込みが128bitの塊を満たせずに壊れ、標準half-word書き込み＋下の未文書commitへ退避しています。RMの番号付き手順は幅を書かないので、出所はdriverの`FLASH_BufLoad`のシグネチャ——`uint32_t Data`引数1本＝32bit（`FLASH_BufLoad(Address, Data0)`＝32、`(Address, Data0, Data1)`＝64、`(Address, Data0..Data3)`＝128）——で、`basis`に`evt-bufload(<N>bit)`と書きます。

**食い違いが1件あり、RM側の誤りです**（2026-10-21 に裁定済み）。 CH32H417のRMは快速ページ編程の手順8を「FTPG位を'1'にして快速页编程を**启动**」と書きますが、`FTPG`は手順4で既に立てた有効化bitです。driverは`CR_PG_STRT`を使い、`register_fields.csv`にも`PG_STRT` bit21が在る（同系統の他familyと同じ）。**そこで列にはdriverの読み**（`fast page, direct writes (PAGE_PG, then PG_STRT)`）**を置き**、RMの書き方を`basis`に`!rm:program_method(...)`として残します——CH32V103の`fast_program_bytes`で判断が逆に出て（RMが正しい）RMの値を列に置いたのと同じ扱いです。**RM自身のレジスタ表がdriverを支持する**——R32_FLASH_CTLR の表は bit21 `PGSTRT` を「开始。置1启动一次页编程」（en: `Start. Set to 1 to start a page programming`）、bit16 `FTPG` を有効化と書き、bit17 は Reserved で FTER は無い。表と driver の2つが一致し、異を唱えるのは手順の文1か所だけなので `confirmed` にしました（`basis` の `rm-register(...)`。異議は `!rm:program_method(...)` に残る。ch32rv 0010）。表で確かめられない family が同じ形で食い違えば、従来どおり `conflict` のままです。

**RMに無い手順が要るfamilyが2つ。** CH32V103とCH32M030のdriverは、各erase/programの後に`0x40022034`へ書き込みます（アドレスのXORはV103が`0x1000`、M030が`0x100`）。ch32rvはCH32V103で**これが無いとeraseもprogramも無反応**だったと報告しています。CH32M030は先方の手元に実機が無いので、こちらは実測ではなく注意喚起です。

### `opa_cmp_registers.csv`

**コンパレータ/OPAクラスの前提**です。baseは`memory_map.csv`、入力padは`index/pinout.csv`が持つので、足りないのは**フィールドの配置**——enable・入力select・出力・gain。

**実測で位置を決めた field は実測を採ります**（`curated/register-fields-measured.json`）。V205 の`CMP_CTLR`の`HYS1_H`/`HYS2_H`は header が bit 29/30、RM の図が 19/29（30 は予約）で、ch32rv のコアが CH32V205RCT6 で書き読みすると bit 19・29 だけが残った（2026-11-19）。`bits`/`mask`は実測の位置で、header の位置は basis の`!evt(...)(bits=…)`に残し、資料の食い違いは残るので conflict のまま。

**blockの置き方がfamilyごとに違い、それがこの表の要る理由です。**

| family | 置き場所 |
|---|---|
| X035 / L103 / V006 | OPA block。`CTLR1`がOPA、`CTLR2`がCMP（同じblock） |
| M030 | OPA blockの中に`CMP_CTLR`/`CMP_STATR`（QII/ISPと同居） |
| V205 / H417 | OPA blockに`OPA_CFGR1`/`CMP_CTLR`…と名前を全部書く |
| V30x / V407 | OPA blockは`CR` 1本 |
| V003 | OPAは**`EXTEN_CTR`のbit16-18**（blockを持たない） |

`unit`列が**そのレジスタがOPAのものかCMPのものか**を言います。RMの見出しは`OPA控制寄存器 2（OPA_CTLR2）`としか書かず（blockを言うだけ）、フィールドの説明文（「CMP3正端输入通道选择」対「OPA2正向输入端选择」）の多数決で決めています。RMがそのblockのfieldを1つも書かないfamily（V30x/V407の`CR`、H417）は名前で分かる`CMP_*`以外をOPAとします。

出所はEVTヘッダの構造体（配置）とbit define（`OPA_CTLR2_EN1 ((uint32_t)0x00000001)`）で、**RMのレジスタ表と突き合わせ**ます。bit位置が一致すればconfirmed（293行中200）。**食い違いが5件**あり、両論を`basis`に残しています（F-44/F-45）——CH32X035の`OPA_CTLR2_CMP_LOCK`は`0x2000`（bit13＝`PSEL3`と同じ）と書かれていますがRMはbit31で、**ヘッダの値で書くとCMP3の正入力選択を壊します**。L103の`ITRIMN`/`ITRIMP`はヘッダ5bit・RM6bit、V205の`HYS1_H`/`HYS2_H`はヘッダbit29/30・RMbit19/29。

`purpose`はfield名の綴りから機械的に付けます（`EN`→enable、`PSEL`→positive input select…）。名乗っていないものは空です。多bit fieldの値の列挙（`BKIN_CFG_0`/`_1`）はfieldではないので載せません。OPA/CMPのbit defineを持たないfamily（V20x・V103・X315）は行がありません。

### `clock_enables.csv`

**family × peripheral → どのRCCレジスタの何bitか。** consumer側が`CH32_RCC_APB1_TIM4`のようなdefineをfamilyごとに手書きしていたものを、全peripheral分揃えたものです。

出所はEVTの`ch32*_rcc.h`——`RCC_<bus>PeriphClockCmd()`に渡す定数がperipheralごとのbitで、**busの名前がレジスタを言います**（`RCC_AHBPeriph_USBPD`→`RCC->AHBPCENR`）。busの呼び名はfamilyで違います（AHB/APB1/APB2、HB/PB1/PB2、HB/HB1/HB2）。`RCC_<bus>PeriphClockCmd`が`RCC-><bus>PCENR`へ書くことは8 familyのrcc.cで確かめ、例外はありません。

RMのレジスタ表（`RCC_HBPCENR`の`USBPDEN`）と突き合わせ、**395行中364行がconfirmed、conflict 0**。referenceの31行はRM側のfield名がEVTと綴りで一致しなかったもの（`ETH_MAC_Rx`など）で、bitの誤りではありません。GPIOはEVT`GPIOA`/RM`IOPAEN`と綴りが違うので別名として引いています。

**rcc.h にはその family に無い周辺の定数も残っています**（他 family のヘッダからの写し）。V20x の`RCC_AHBPeriph_RNG`・`FSMC`・`SDIO`・`USBHS`・`DAC`と、V103 の`FSMC`・`SDIO`・APB1 の`USB`（CH32F103 の USBD）・`CAN1`・`CAN2`・`CEC`の11行です。共有 RM（`CH32FV2x_V3xRM`・`CH32xRM`）の表は bit の適用 family を書かないので EVT と一致して confirmed になっていました——RM の RNG の章は「CH32F20x・CH32V30x・CH32V31x に適用」と書いています。機械では見分けられないので、人の判定を`curated/clock-enables-absent.json`に置いて落とします（2026-10-21、ArduinoCore-CH32RV の依頼。項目が rcc.h から消えるか、device header にその周辺のブロックが現れたら生成が止まる）。device header にブロックが無くても実在するもの——H417 の`BKP`（H417 専用 RM が`BKPEN`を書く）、H417/V205 の`PIOC`と V103 の`USBFS`（EVT に例題と専用ヘッダがある）——は残しています。**V208 の Ethernet のクロックはこの表に無い**のが正しく、RCC ではなく`EXTEN->EXTEN_CTR`の`EXTEN_ETH_10M_EN`（bit2）で入れます（EVT`ETH/NetLib/eth_driver.c`）。

### `opa_cmp_selects.csv`

OPA・CMP の選択 field の値ごとに、何がつながるか（端子か内部の接続）。生成は`pipeline/extract/rm/extract_opa_cmp_selects.py`。値ごとの端子は RM の field の説明だけが書き（`MODE1 … 1：输出信号通过PA7输出； 0：输出信号通过PB1输出`）、**datasheet のピン表の番号（`OPA_OUT1`/`OPA_OUT2`）は値と一致しない family があります**（V407 の MODE1 は 0 が PB1・1 が PA7）。`target` は端子か英語の記号（`OPAn_OUT`・`DAC_OUT`・`PGA`・`OFF`・`GND`・`VREF`）。説明に区切りの `；` が無い版（L103 zh）があるので次の値の符号までを1つの説明にし、field の幅と違う桁数で書く版（H417 en の 1 bit の MODE2 を `00:`/`01:`）も読みます。zh・en 版が同じ target を言えば confirmed。**H417 の OPA2/OPA3 の MODE は zh 版と en 版で逆**（zh は 0＝PE7/PA0、en は 0＝PB1/PA4）で、**実機では zh 版の向き**でした——ch32rv のコアが CH32H417QEU6 で OPA を駆動し出力の候補を ADC で読んだ（`curated/opa-cmp-selects-measured.json`、basis の `measured:opa-drive(...)`）。資料の食い違いは残るので conflict のまま。

### `timer_itr.csv`

タイマどうしの内部トリガ——従タイマの ITR0〜ITR3（`TIMx_SMCFGR.TS`）にどのタイマの TRGO がつながるか。生成は`pipeline/extract/rm/extract_timer_itr.py`。RM の表「TIMx内部触发连接」/「GTPM内部触发连接」（en「TIMx internal trigger connection」）を zh・en で読み、同じ主を言えば confirmed。en 版は汎用タイマの表に表題を付けなかったり別の表の表題を付けたりするので、見出しの行（「从定时器」/「Slave timer」と ITR の列）で表を選び、次のページに落ちた続きもつなぎます。主の書き方（`TIM2_TRGO`）は `TIM2` に揃え、並ぶもの（`TIM8/USB/ETH`）は `;` で並べ、空欄・`0`・`-` はつながっていないので行を持ちません。RM を共有する family（V20x/V307）は、その family が持つタイマ（`evidence/timers.csv`）の行だけを持ちます。

### `exti_lines.csv`

EXTI の線ごとに、何がその線を起こすか（`GPIO` の端子・`PVD`・`RTC_ALARM`・`AWU`・`<周辺>_WAKEUP`）と、起こす割り込みのベクタ。生成は`pipeline/extract/rm/extract_exti_lines.py`。RM の表「EXTI中断映射」（zh・en）と EVT の`*_exti.h`（`EXTI_Line16 … Connected to the PVD Output`）を突き合わせ、同じ元を言えば confirmed、片方だけなら reference、違えば conflict。**食い違うときはその family に割り込みのベクタがあるほうを採ります**（V205 の線21 は en 版 RM が LPTIM、EVT と zh 版が USBHS——V205 に LPTIM は無い）。RM の表は線の元を variant ごとに書き分けることがあり（CH32FV2x_V3xRM の線20 は「USBHS唤醒事件（适用于CH32V30x_D8C…）／USBFS唤醒事件（适用于其余芯片型号）」、線21 は V20x の D8/D8W だけ）、その family の variant の macro（`evt_variants`）を `condition` に持ちます（全 variant に当たれば空）。EVT のヘッダーは variant を書き分けないので、どれかの variant の行と同じ元を言えばその行の裏付けにし、ほかの行には異を唱えません。斜線で2つ並ぶ元（V30x の線18「USBD/USBFSOTG」）は `;` で並べます。`vector`・`irq` は`index/interrupts.csv`から（GPIO の線は `EXTI9_5` などのまとめたベクタ）。conflict は V407 の線18・20（RM は 18＝USBHS1・20＝USBHS2、EVT の`ch32v4x7_exti.h`は逆。ベクタの名前は RM・startup・ヘッダーで RM と同じ向き。**実機でも RM の向き**——ch32rv のコアが線ごとに片方のベクタだけを有効にして呼ばれた（`curated/exti-lines-measured.json`、basis の `measured:selfexti(...)`）。資料の食い違いは残るので conflict のまま）、X035 の線28（RM は「USB」、EVT は USBFS）、X315 の線20（en 版が RTC wakeup）など。

### `pvd_levels.csv`

PVD（電圧監視）の段ごとの閾値。1行は datasheet × `PLS` の値 × 向き（`rising`/`falling`）。生成は`pipeline/extract/datasheet/extract_pvd_levels.py`。datasheet の表「复位及电压监测」/「Reset and voltage monitor」を、ページをまたぐ続きの断片と`logical_id`でつないでセルとして読みます——`operating_conditions`の`V_PVD`は凍結時の規則でページの本文を読むので、続きの段を落とします（L103 は 8 段のうち 5 段、CH32V007DS0 は 0 段）。同じ series が2つの datasheet に載ることがあるので（V203 は CH32V203DS0 と、V205 のダイの品番を載せる CH32V205DS0）、品番からは`index/parts.csv`の`datasheet`で引きます。zh・en 版が一致すれば confirmed。CH32V004DS0 と CH32M030DS0 は段の表を持たない（電源投入・遮断の閾値だけ）ので行がありません。

### `adc_dual_modes.csv`

ADC のデュアルモード——`ADC_CTLR1` の `DUALMOD[3:0]`（`[19:16]`。ADC1 で設定し、ADC2 では保留の bit）の各値が選ぶモード（ADC1 と ADC2 の同時・交互）。生成は`pipeline/extract/rm/extract_adc_dual_modes.py`（2026-11-19 に ch32rv の依頼で新設）。`mode` は意味を英語の記号で、RM の並びのまま `+` でつなぎます（`0001` は `regular_simultaneous+injected_simultaneous`）。EVT の ADC ヘッダの `ADC_Mode_*` と RM の field の説明を突き合わせ、一致すれば confirmed。RM の説明はページをまたぐことが多いので（H417 は 0100 までが前のページ）、`register_fields.extract` が次のページの表の先頭の続きの行をつないだ説明を読みます。対象は device ヘッダに DUALMOD の field がある family（H417・V103・V20x・V307・V407・X315）。L103・V205 などの ADC ヘッダも `ADC_Mode_*` を並べますが、DUALMOD を持たない（ADC が1つ）ので行がありません。デュアルモードには ADC を2つ持つ品番が要ります。

### `dac_triggers.csv`

DAC の変換を始める外部トリガ——`DAC_CTLR` の `TSEL1`（ch1、`[5:3]`）・`TSEL2`（ch2、`[21:19]`）の各値が何を選ぶか（タイマの TRGO・EXTI の線・ソフトウェア）。`TENx` を 1 にしたときに効きます。生成は`pipeline/extract/rm/extract_dac_triggers.py`（2026-11-19 に ch32rv の依頼で新設）。列は `adc_triggers` と同じで、`group` は `dac`、`remap_field`・`remap_value` はいつも空です（DAC のトリガを切り替える remap の bit は無い）。EVT の DAC ヘッダの `DAC_Trigger_*`（mask は ch1 の位置で `TEN1` を含む。値は mask を `register_fields` の `TSEL1` の位置で割る。`DAC_Trigger_None` は TEN を 0 にする値なので行を持たない）と、RM の field の説明（`000：TIM6 TRGO事件；…`）を突き合わせ、一致すれば confirmed です。ch2 は SPL が定義を 16 bit ずらして使うので、`TSEL2` の行も同じ定義を `define` に書きます。対象は EVT が DAC ヘッダを持つ H417・V307・V407（capabilities も DAC を言う）。V103 の RM（CH32xRM）と device ヘッダは DAC の register を書きますが、datasheet は DAC を持たず EVT にもドライバが無いので行がありません。主タイマを持たない品番があるので（V303 に TIM5〜TIM8 があるかは品番で違う）、品番からは `timers` と合わせて引きます。

### `adc_triggers.csv`

ADC の変換を始める外部トリガ——`ADC_CTLR2` の `EXTSEL`（規則チャネル）と `JEXTSEL`（注入チャネル）の各値が何を選ぶか（タイマのイベント・EXTI の線・外部の端子・ソフトウェア）。family で違い、M030 は 4 bit（`[19:16]`・`[14:11]`）で並びも違います。生成は`pipeline/extract/rm/extract_adc_triggers.py`。EVT の ADC ヘッダの `ADC_ExternalTrigConv_*`／`ADC_ExternalTrigInjecConv_*`（値は mask を `register_fields` の field の位置で割る）と、RM の field の説明（`000：定时器1的CC1事件；…`）を突き合わせ、一致すれば confirmed、RM が別の事象を言えば conflict、RM の説明が値を書かなければ reference です。

**1つの値に候補が2つ並ぶ外部トリガ**（`Ext_IT11_TIM8_TRGO`＝EXTI11 か TIM8 の TRGO、`Ext_PD3_PC2`＝PD3 か PC2）は、AFIO の remap の bit（`AFIO_PCFR1.ADC1_ETRGREG_REMAP` など）が選びます。header がその bit を持つ family では **bit と値ごとに1行**にし（`remap_field`・`remap_value`。0 が先の候補——RM の「0：…与PD3相连；1：…与PC2相连」のとおり）、`trigger` には1つだけ書きます。ADC1 と ADC2 で別の bit を持つ family はそれぞれの bit で行が分かれます。

**header の定義をそのまま採らないもの**: V20x/V30x の header は STM32 の ADC3 用の名前（`T4_CC3`・`T8_CC2`・`T5_TRGO`…）を同じ値に並べ、V205 は値6の中を EXTI15/OPA/TKEY に分ける別の選択子の定義（`Ext_IT15_OPA`=0・`TKEY`=0x01000000）を並べます。同じ値に定義が2つ以上あるときは RM と一致する定義だけを採り、field の外に bit を持つ定義は読みません。現在の conflict は V103 の規則・注入の値6（header は EXTI11/TIM8_TRGO・EXTI15/TIM8_CC4、RM は EXTI11・EXTI15 だけ——V103 は TIM8 を持たない）と V205 の注入の値6（en 版 RM が EXTI15 だけを書く）です。

### `adc_internal.csv`

**`temperatureRead()`相当のAPIの前提**です。温度センサと内部参考電圧が**ADCのどのチャネルか**はfamilyで違い、温度センサを持たないfamilyもあります（V003/V006/X035/X315は`vrefint`行のみ）。**資料が内部参考電圧を書かないfamilyにも`vrefint`行を置く**——値は空、`confidence=missing`、`basis=searched(<探した資料>)`（いまはCH32M030）。「資料に無い」と「読み落とし」を区別するため。

| 列 | 意味 |
|---|---|
| `source` | `temperature_sensor` / `vrefint` / `vdd_half` |
| `channel` | ADC_INの番号 |
| `sample_time` / `sample_time_unit` | 読むときに必要なサンプル時間。**単位がfamilyで違う**（`us`または`adc_cycles`=ADCクロック周期数）ので揃えず両方持つ。`sample_clock_mhz`は`us`のときの条件。表が値を2つ刷るとき（V006 `3 240`・V003 `3 500`・V103 `0.107 17.1`）は2つ目＝最大（推奨の遅いサンプリング）を採る |
| `v25_mv`（min/max） | 25℃での温度センサ出力 |
| `avg_slope_uv_c`（min/max） | 平均傾き（負温度係数。datasheetはmV/℃、ここはuV/℃） |
| `vrefint_mv`（min/max） | 内部参考電圧 |
| `temp_range_c` / `temp_error_c` | 測定範囲・誤差 |
| `enable_register` / `enable_field` / `enable_bit` | そのチャネルを読む前に立てるビット。RM の ADC の field 表で、説明が「（温度传感器和）内部电压（V_REFINT）通道使能」で始まる field——多くの family は `CTLR2.TSVREFE` bit 23（温度と VREFINT の両方）、X315 は `CTLR2.VREFE`（VREFINT だけ）。**空＝RM の ADC レジスタにそのビットが無い**（X035/V003/V006 は両版とも `CTLR2[31:23]` が Reserved）。2026-10-01 に追加（R-35） |
| `enable_confidence` | 有効化ビットだけの確度。RM の両版が同じ field・bit を言えば `confirmed`、片方しか読めなければ `reference`（V103 は en 版の CTLR2 表が読めない）。`basis` に `rm-enable(<RM>:<言語>)` が付く |

`vrefint_mv` が空で `vrefint_mv_min`/`_max` が埋まっている行は、datasheet の表が最小・最大の2列だけのもの（CH32V103）。

**チャネルを有効にする前に校正する。** V20x/V30x と H417 の RM は `ADC_CTLR1.BUFEN` の注（両版）で、`TSVREFE`（または `TKENABLE`）を立てると入力 buffer が開いて閉じられないので、ADC の校正（`RSTCAL`/`CAL`）は `TSVREFE` を立てる前に buffer を閉じて行う、と書く。L103 の RM は同じ `BUFEN`/`PGA` を持つがこの注は無い。値ではなく順序の規則なので列にはしない。

**内部参考電圧の工場校正値は、12 family のどの datasheet・RM にも書かれていない**（2026-10-01 に探した）。なのでこの表に校正値の番地の列は無い。

出所はdatasheetの散文（「温度传感器在内部被连接到IN16输入通道上」）と電気的特性の表（`温度传感器特性`・`内置参考电压`）。英語版に同じ表があるので数値が一致すればconfirmed。**V003とX035はdatasheetがチャネル番号を書かず、RMのADC章が書く**（`连接ADC_IN8通道`/`ADC_IN15`）ので、そこはRMから取って`basis`に書いています。

**conflictはzh/enの食い違いそのもの**です。CH32V20x/V307のAvg_Slope最大値はzh 4.8 / en 4.7 mV/℃。

### `usbpd_plumbing.csv`

**X035以外のseriesへPDを広げる前提**です。足りなかったのは**RCCのenable bit**（`clock_enables.csv`のUSBPD行）と**PHY設定bitの所在**で、後者はfamilyで置き場所が違います。

| family | PHY設定bit |
|---|---|
| X035 | `AFIO->CTLR` の `USBPD_PHY_V33`(bit8) / `USBPD_IN_HVT`(bit9) |
| L103 / V205 | `AFIO->CR` の `USBPD_IN_HVT`(bit9) |
| X315 | `AFIO->CR` の `USBPDHVT`(bit0) / `USBPDRISE`(bit2:1) |
| H417 | `AFIO->PCFR1` の `USBPD_CC_HVT`(bit20) |
| M030 | `EXTEN->EXTEN_CTLR0` の `USBPD0/1_CC_REF` / `CC_HVT` / `LVE_T`（PDが2つ） |

**PDのfieldだけ**を載せます。X035の`AFIO_CTLR`やM030の`EXTEN_CTLR1`にある`UDP_*`/`UDM_*`（USBのD+/D-パッド制御）はUSBの配管でPDではないので入れていません。1行が1つのPHY fieldで、RCC側の列は行ごとに繰り返します。出所はEVTヘッダ（define名がレジスタを名乗るか、名乗らないものは直前のbanner「Bit definition for EXTEN_CTLR0 register」）で、RMのレジスタ表とbit位置を突き合わせています。

### `register_blocks.csv` / `registers.csv` / `register_fields.csv`

**レジスタマップの、機械的に集められる部分**です（consumerのR-20。2026-08-25）。出所は12 family
すべてを覆う唯一の機械可読ソースであるEVTのdevice header（`ch32*.h`）で、reference manual（zh）の
レジスタ表でbit位置を突き合わせています。**EVTは参照するだけで複製しない**という作法どおり、
headerの定義をそのまま写すのではなく、構造（block→型→register→field）に分解した事実だけを持ちます。

| 表 | 1行 | 何が分かるか |
|---|---|---|
| `register_blocks` | family × block（`USART1`）679行 | 型（`USART`）・base address・layout key。`#define USART1 ((USART_TypeDef *) USART1_BASE)`から。**RM zh版の絶対アドレス表と1つ以上のregisterの番地が一致したblockはconfirmed（562）**。型の構造体がdevice headerに無いblockが1つ（H417の`UHSIF`）あり、layoutは空 |
| `registers` | family × 型 × register 5,353行 | 構造体内のoffset・幅（8/16/32/64）・配列数。入れ子の構造体（CANの`sTxMailBox[0].TXMIR`）は親からのoffsetで平坦化。unionで重なるregister（H417 TIMの`CNT`と`CNT_32`）は同じoffsetの2行。`rm_address_check`はRMの絶対アドレス表との照合（`ok:N`=一致したinstance数、`mismatch:N`）、`rm_reset`はその表の復位値（`0x0000xx83`のように`x`を含むことがある） |
| `register_fields` | family × register × bit define 33,320行（field 24,602・value 8,718） | bit位置（`hi:lo`）・mask・種類（`field`か、fieldの中の`value`か）・EVTの1行説明・RMのaccess/reset。**`define`はEVTの綴りそのまま**（`RCC_APB2PCENR_USART1EN`）、`field`は型・registerの接頭辞を落とした読みやすい名前。field 24,602 のうち 7,611 がRMとbit位置一致、70 がconflict。実測した field（`curated/register-fields-measured.json`）は `bits`/`mask` が実測の位置で、違うことを言う資料が basis に `!` で残る |
**`rm_access` とその確度**（2026-10-01 に追加）。`rm_access` は RM 中文版の「访问」欄を印刷どおりに写したもの。どの RM も冒頭で語を定義する: `RO` 読み出し専用（ハードが変える）、`RZ` 読むと 0 に戻る、`WO` 書き込み専用、`WA` Safe モードで書ける、`WZ` 書くと自動で 0、`RW`、`RWA` Safe モードで読み書き、`RW1` 1 の書き込みが有効、`RW0` 0 の書き込みが有効、`RW1Z` 1 を書くと消える。**定義に無い語を刷っている field が16ある**（`W1` 7・`W0` 4・`RWO` 4・`R0` 1。多くは `0` と `O` の取り違えで、L103 `FWAKE_FLAG` は `RWO` と刷りながら説明は「写0清零」）。印刷どおりに残し、`check_tables.KNOWN_ACCESS_MISPRINTS` が名前で固定する。`rm_access_confidence`/`rm_access_basis` は英語版 RM と照合した結果: `confirmed` 両版一致（6,940）、`conflict` 食い違い（24。`rm_access_basis` に `!<RM>:en(=X)`、`index/conflicts.csv` に `field=rm_access` で並ぶ）、`reference` 英語版の field が読めない（721）。行の `confidence`/`basis` は従来どおり bit 位置の確度。英語版の欄には説明の文字が落ちることがある（`RW t`・`1 0 RW0 o a`）ので、定義の語か既知の誤植がちょうど1つあるときだけ数える。

導出の **layout key**（family × 型 → 構造体の形のハッシュ。同じkeyのfamilyは同じレジスタ定義を共有できる）は索引の[`index/register_layouts.csv`](../index/README.ja.md)にあります。register×fieldを結合して絶対番地を付けた引き口も索引（`index/registers.csv`・`index/register_map.csv`）です。

**見方**:
- **絶対アドレス** = `register_blocks.base_address` + `registers.offset`（同じfamilyの`type`で結合）。
  `USART1->STATR`なら blocks(USART1)=0x40013800 + registers(USART, STATR)=0x000
- **`register_fields.register`はheaderのbanner（`Bit definition for RCC_APB2PCENR register`）の綴り**で、
  RMのレジスタ表と同じ形（`RCC_APB2PCENR`）。構造体のメンバーへの対応は`member`列
  （`RCC.APB2PCENR`）に**付くものだけ付けます**。bannerがinstance番号を含むもの（`DMA_CNTR7`→
  `DMA_Channel.CNTR`）は付きますが、CANのメールボックス/フィルタ（`CAN_TXMI0R`・`CAN_F30R2`）や
  構造体を持たないdefine群（H417の`SERDES_*`・`TKEY_*`、M030の`UART_*`・`CMP_*`）は`member`が空です（843行）。**空でも行は消していません**
  ——bit位置とmaskはheaderが言っているとおりです
- **`kind=value`はfieldの中の値**。`RCC_PLLMULL_3`は`PLLMULL`の値。`of_field`が親、`value`がその値
  （`mask >> lo`）。`kind=field`だけを数えればfieldの数になります。**全bitを立てる値**（`…_FULLREMAP`＝0b11、`RCC_HPRE_DIV512`＝15）も値として読みます——親と mask が同じなので、同じ親の下により狭い値が他に在るときだけ。末尾が数字だけの名前（`MODE0_1`）はbitの番号の慣例なので対象外
- **`bits`が空の`field`**はmaskが連続していないもの（少数）。maskを見てください
- **D-5（型のversion）は`index/register_layouts.layout`**。「I2Cは4型」のような分け方は、`type`ごとに
  `layout`でgroup byすれば出ます。keyはハッシュなので**意味は持たず、同じか違うかだけ**を言います。
  header側の定義が1つでも変われば変わる（版が上がると同じsiliconでも変わり得る）
- **RMとの突き合わせは綴りが一致したものだけ**。RMの`GPIOx_CFGLR`・`IDRy`の`x`/`y`は数字を落として
  比べます。一致してbit位置が同じ→`confirmed`、違う→`conflict`（`basis`に`!rm:<manual>(bits=hi:lo)`）、
  RMに同名が無い→`reference`。**`reference`は誤りではなく裏取り待ち**で、`value`行は照合対象外
  なので常に`reference`です
- `conflict`は本物の食い違いです（例: CH32V003の`GPIO_LCKR.LCKK`はEVT bit8 / RM bit16、
  `ADC_RDATAR.DATA`はEVT 32bit / RM 16bit）。どちらかに寄せていません
- **絶対アドレスの裏取り**: RM zh版の各章冒頭の表（`R32_PWR_CTLR | 0x40007000 | 説明 | 復位値`）
  8,369行のうち**5,110行がEVTのblock base＋offsetと一致、不一致4行**（`registers`のconflict 4＝
  H417のCAN2の`FMCFGR`/`FSCFGR`/`FAFIFOR`/`FWR`がRMでは+4。CAN1は一致）。残り2,937行は名前が
  headerの構造体に結べないもの（`BMC_*`・`ESIG_*`・`PFIC_*`・V20xの`CAN1_TTCNT`など、device header
  以外の型やheaderに無いregister）。RMが`R32_USBPD_STATUS`のように32bitの名で書くregisterは、
  EVTがunionで重ねた32bit側のメンバー（`USBPD_STATUS`@0x08）と照合する（8bitの`STATUS`@0x09ではない）

**持っていないもの**: RMのfield説明文（中国語。行が多いので入れていない。`extract_registers.py`で取れる）。
D-7（DMA channel→周辺）は`dma_requests.csv`。

### `dma_requests.csv`

**どの周辺の要求がどのDMA channelに繋がるか**（consumerのR-20 D-7）。EVT headerには無く、
reference manualのDMA章の「DMAx各通道外设映射表」だけが持つ情報です。zh版とen版を別々に読んで
(family, variant, dma, channel, request)で突き合わせ、両版一致で`confirmed`、片方だけなら`reference`。
650行すべてがconfirmed（~~73のreferenceは全部CH32V407~~ → 2026-09-04 に V407 の en 版 RM が加わって両版そろった）。
**綴りは資料のまま**（`request`。zh版の綴りで、`TIM1_UP*`の`*`やX315の`_0`/`_1`も残す。en版の綴りが違えば`request_en`）。印の読み（`remap`）と語彙で揃えた`peripheral`は索引の[`index/dma.csv`](../index/README.ja.md)が持ちます。

| 列 | 意味 |
|---|---|
| `variant` | 同じRMの中でDMAの構成が違う組（CH32V20x/V30x）。EVTのmacro名（`CH32V20x_D6`など、`|`区切り）。それ以外は空 |
| `dma` / `channel` | `DMA1`/`DMA2`と1始まりのchannel番号。**H417は空**（下記） |
| `request_id` | **H417だけ**。DMAMUXの要求入力番号（1〜123。`CHANNELx_MUX`に書く値は番号−1）。channelは固定でなく、どのchannelにもこの要求を割り当てられる |
| `request` / `request_en` | 資料の綴り。`*`印（V205/V20x/V30x。`EXTEN_CTLR1`で経路を選ぶ要求。同じ要求がDMA1とDMA2の両方に出る）は zh版だけが付けることがあり、そのとき`request_en`に en版の綴りが入る。X315の`_0`/`_1`は`EXTEN_CTR`で選ぶ既定/remap側 |
| `note` | 脚注の印（V006の`（1）（2）`＝CH32M007とV006/V007でTIM3の割り当てが違う）、資料の誤植の注記（V407の`13C`、H417の`I3X_RX`は綴りを保ったまま「as printed」） |

**見方**:
- 「USART1_TXはどのchannelか」→ 索引`index/dma.csv`の`request=USART1_TX`（またはperipheral=USART1）で引く。この表で引くなら`request`に印が付くことに注意。1つの要求が複数channelに出ることがある（V205の`*`付き、X315の`_0`/`_1`）
- 1つのセルに複数の要求（`TIM1_CH4`と`TIM1_TRIG`）が書かれているものは行を分けてある。**同じchannelに複数の要求が来る＝同時には使えない**という資料の含意はそのまま
- CH32V20x/V30xは`variant`で絞ってください。V20x_D6は1 DMA・8ch、V20x_D8/D8Wは1 DMA・8ch、V30x_D8/D8Cは DMA1 7ch＋DMA2 11ch
- H417はDMAMUX方式で、この表は「要求の番号表」です。channelへの割り当ては実行時に`DMAMUX`へ書く

表の形が5通りある（1ページ格子／次ページに見出し無しで続く／channel 8以降が別の表／2 DMA＋`*`印＋セルの
ページ跨ぎ／DMAMUX番号表）のを1つの読み方で読んでいます。セル内の折り返し（`USART2_T`⏎`X_1`）は1語に繋ぎ、その折り返しの**間にページ境界が来た**もの（前ページ最終行の`USART1_T`＋続き表先頭行の`X_0`）も、続き側の断片から前の行へ書き戻して繋ぎます。読み方の規則と資料側の癖は
`pipeline/extract/rm/extract_dma_requests.py`の冒頭に書きました（凍結tool `tools/build_dma_requests.py` を
bundle入力でbyte一致を確認して置き換えた新経路の生成器。2026-09-09）。
**`通道8〜`から始まる表は新しい DMA の始まりではなく、直前の格子の続き**として読みます——CH32V407RM は表題を表の下に置くので、DMA1 の ch8〜13 の表の直後に`Figure 11-3 DMA2 ...`が来て、ADC1(ch12)・ADC2(ch13)・USART9/10・I3C・ARGB の8行が DMA2 に化けていました（2026-10-27 に直した。header の DMA1 は ch13 まで、DMA2 は ch11 まで。ArduinoCore-CH32RV が ADC1 を DMA1 ch12 で実機確認）。`check_tables`は (DMA, channel) が header の`DMAx_ChannelN`に実在することを見ます。

### `pin_functions.csv`は**pinout単位**で、型番の機能一覧ではありません

datasheetのpin表がそう書いています（`CH32V20x_30xDS0`は表の直前に断っています）:

> 注意，下表中的引脚功能描述针对的是**所有功能，不涉及具体型号产品**。不同型号之间外设资源有差异

同じpinoutを共有する型番は同じpad行を読むので、`pin_functions.csv`（と`index/pinout.csv`）は**そのsiliconが出せる機能の和**になります。CH32V303CBT6はUSARTを3つしか持ちませんが、pin表には`UART8_TX`まで並びます。**どの型番が実際に持つかは比較表**（`product_attributes.csv`）が型番単位で数えます。個別の例外は脚注が名指しします（注17「CH32V303CBT6和CH32V303RBT6芯片均不支持TIM8」）。

consumerが型番ごとの機能一覧を作るなら、**この2つを掛け合わせてください**。`tools/check_counts.py`が両者を突き合わせて数を出します:

```
pairs cross-checked 391  agree 352  more on the pin side (superset from a shared pinout) 30  fewer on the pin side 9
  - counted by the comparison table but on no pin at all: 0 pairs
```

「pin側が多い」が共有pinoutの分、「pin側が少ない」はその封装に出ていないinstance（`CMP2`・`LPTIM1`で、入力が内部だけの可能性がある）。**「pin に1つも出ない」が0であること**が、比較表が数える周辺は必ずpinから引けるという保証です。

**`CH32V006K8U6` は `CH32V006K8U7` の列を読みます。** 比較表にも订购情報にも刷られていない唯一の
目録型番（worklist F-76）ですが、ピンは述べられています——引脚定义の表は
`CH32V006引脚定义（除CH32V006F4U6以外）` と表題が series 全体から1型番だけを除いた形で、QFN32 の
封装ごとの列がたまたま 105℃ グレードの綴りで見出しを持っているだけです。見出しがグレードの桁を
落とした綴り（`CH32V006E8R`）のときは既に両グレードがその列を読んでいて、これはその綴りが
省略されていない場合にあたります。`resolve()` がこの列を採るのは、**見出しの型番の封装がこの型番と
同じ列が丁度1つ**で、かつ表題がこの型番を除外していないときだけ。出てくる行は `CH32V006K8U7` と
1バイト違いません。

### `remap_fields.csv` / `remap_routes.csv`

AFIO route selectorの定義と、値→経路の対応です。pin_functions.csvの`remap-N`は、remap_routes（selector×値→signal/pad）→remap_fields（どのregisterの何bitか）と辿って解決します。出所はcandidates/（EVTヘッダ+RM register表+RM remap格子+datasheet pin表の結合）で、**`confidence` は「2つの資料が一致したか」を言います**——datasheet の pin 表と application manual の両方が述べている経路が `confirmed`（4,354行）、片方だけが `reference`（483行）。manual の述べ方（格子か、レジスタ説明文か）は数に影響しません——食い違いが起きるのは**資料のあいだ**で、同じ manual の zh/en が経路について食い違うことは全corpusで一度もないからです。**値を格子から採った経路は `reference` のまま**です（pin 表はその pad にその signal が在るとは言っていますが、その値だとは言っていません。`CH32V103` の TIM3 は pin 表が PB4 と PC6 の両方に `_1` と書き、manual が値2と値3に置く）。`remap_fields.csv` には**行ごとの確度を付けていません**——行が複合で、列ごとに出所が違うからです。`bits`/`register`/`field` は EVT header と manual の和集合（片方しか名指さない register は他方の抜けで、食い違いではない）、`valid_values` は6つの出所から集めた**下限**、`reset_value` は manual だけ。1つの確度を付けると下限まで「2つの資料が一致」と読めてしまいます。代わりに consumer が実際に書く `bits` を固定してあります——header と manual が**同じ register に違う bit**を言ったらその行は `conflict` になり、manual の言い分が `basis` の `!rm-register-table(bits=...)` に残ります。全corpusで **0 件**です（27件は manual が register を別の綴りで書いたもの、16件は manual が header に無い bit を補ったもので、どちらも処理済み）。1行だけ `conflict` があります——RM の重映射格子と datasheet の pin 表が**同じ pad に別の selector 値**を与えるところで、値は pin 表を保ち、格子の言い分を `basis` に `!rm-remap-grid(value=N)` と書きます（他の表と同じ `!<出所>(<列>=<値>)` の DSL）。いまは `CH32M030` の `ADC_ETR` で、RM 表6-15 は `ADC_ETRGIN_RM=0`（既定）を PB6・`=1` を PA14 に置き、pin 表は PA14 を既定・PB6 を `ADC_ETR_1` と書きます。**zh/en とも各資料の中では一致**しているので、版の食い違いではなく資料どうしの食い違いです。`index/conflicts.csv` が格子の値を `alternative` に持ちます。H41x/X315系はremapではなくAF番号方式なので対象外（pin_functionsの`af-N`が持つ）。

読み方に注意が要る列が3つあります。

**末尾の `:xx` はその経路を述べた manual の版です。** 長らく `:en` の決め打ちで、両版を読んでいるのに**中文版しか言っていない経路も `en` を名乗っていました**（説明文由来の503経路。格子由来では en のみが29）。manual が述べていない行には印が付きません。

**`bits`はbitごとにregister名を持ちます**——`PCFR1:2;PCFR2:19;PCFR2:20`のように、値のLSBから順に`<register>:<bit>`を`;`で並べます。ほとんどのselectorは1つのregisterに収まりますが、CH32L103 / CH32M103 / CH32V20x / CH32V30x / CH32V4x7では**selectorがPCFR1とPCFR2にまたがります**。PCFR1だけを書くとエラーにならずに別の経路が選ばれるので、上位半分を落とさないための修飾です。`register`列は同じことを`PCFR1|PCFR2`と要約します。

**`signal`は原典の表記のまま**で、同じ役割が資料により`USART1_TX` / `UART_TX` / `TX1` / `UTX`と書かれます。語彙で揃えた`peripheral`/`role`は索引の[`index/routes.csv`](../index/README.ja.md)が持ちます（規則が当たらない行はそちらで両方空）。

**`UART`と`USART`は同じものへ畳みます。** WCHは同じseriesの中でも呼び分けが揺れていて、CH32V307はpin表が`UART5_TX`なのにAFIOのfieldは`USART5_REMAP`、CH32M030はpin表が`UART_TX`でfieldは`UART1_REMAP`です。畳まないとsignalが自分のselectorを見つけられません（実際にCH32V303/V307/V317のUSART5〜8が丸ごと落ちました）。12 familyのEVTヘッダを確認して**UARTnとUSARTnのAFIO fieldを両方持つfamilyは無い**ので、同じsiliconで別のペリフェラルを指すことはありません。索引の`peripheral`列は正規化後の`USART5`になりますが、`remap_fields.csv`の`field`列と`selector`のid（付与識別子）は原典の綴り（`UART1_REMAP` / `afio-uart1-remap`）を保ちます。

**`value=0`の行は既定経路です**。datasheet pin表の`default`列を値0として展開したもので、`basis`が`candidates(datasheet-pin-table-default:en)`になります。remap後の経路と同じ表に並ぶので、既定位置を知るためにpin_functions.csvを引き直す必要はありません。

**`valid_values`は下限です**。3つの資料の和を採っています——RMのremap格子が挙げる値、datasheet pin表が実際に経路を持つと示した値、EVTヘッダが定数として列挙している値。格子は「どちらでもよい」桁を`x`で書くので過大に出ることがあり（CH32X035の`USART4_RM=1xx`が4通りに展開される）、逆にどの資料も触れていない値は落ちます。**列挙されていない値が使えないとは限りません**が、列挙されている値はいずれかの資料が実証しています。`remap_routes.csv`に出る経路はすべてここに含まれます。

`tools/check_tables.py`が表だけを読んで検査する内容: `bits`が`register:bit`形式であること・重複がないこと・`register`列と一致すること、`valid_values`が`bits`の幅に収まること、`reset_value`が`valid_values`に含まれること、**`remap_routes.value`がすべて`remap_fields.valid_values`に含まれること**。

### `pin_conditions.csv`

signal の pad が、AFIO の重映射 field ではなく**どの周辺を有効にしたか**で決まる箇所です。

`index/pinout.csv` には同じ signal の `default` が2つ載る組が 34 あります（6 series。
`SDIO_D0` が `PC8` と `PB14`、`I2S3_MCK` が `PC7` と `PA8`）。どちらも `AFIO->PCFR1` を
書いて選ぶ重映射ではありません——application manual は列見出しが RCC のクロック有効化
ビットと AFIO 外のいくつかのビットである格子を刷っていて、成り立っている列の pad が
効きます。この表はその格子で、1行が `(series, signal, condition, pad)` です。

**条件の読み方。** `condition` は資料の綴りの連言で、`&` で並ぶ各項が `NAME=0` か
`NAME=1` です（`SDIOEN=1&ETHMACEN=1`）。項が全部成り立つ行が効き、**項の多い行が
勝ちます**——`SDIOEN=1&ETHMACEN=1` は `SDIOEN=1` を含むので、両方成り立つときの pad は
長いほうの行が言うものです。同じ格子が言っている相手側も出すので、**勝ち負けはこの表の
中だけで決まります**（資料に戻らなくてよい）。

**載せるのは pad が条件で動く signal だけです。** 格子は動かない signal も並べますが
（SDIO の10本のうち8本）、それは「pad は動かない」と言っているだけで `pinout.csv` が
既に言っていることです。ここに無い signal の pad は、これまでどおり `pinout.csv` を
見てください。

**項は AFIO 抜きとは限りません。** CH32V407 の DVP と SDIO の格子は AFIO の selector と
有効化ビットを混ぜます（`DVPEN=1&DVP_RM=0` の隣に
`DVPEN=1&USBHS1EN=1&RB_UD_RST_SIE=0` と `DVP_RM=1`）。AFIO だけの列は
`remap_routes.csv` にもありますが、**両方が立ったときどちらが勝つか**は
`remap_routes.csv` では言えないので、ここでは繰り返して持ちます。

**`pad` が空なのは「その条件ではその signal は使えない」と資料が書いているとき**です
（`SPI3EN=1&ETHMACEN=1` のときの `SPI3_NSS`。英語版の綴りは `Invaild`）。読めなかった
という意味ではありません——読めなかったセルは行になりません。

**全行がその series の pin 表に裏付けられています。** application manual は family 単位
なので、そのままでは SDIO も DVP も無い CH32V203/V208 にまで同じことを言ってしまいます。
その格子がその signal について挙げる pad を `pin_functions.csv` が**全部**載せている
series にだけ出すので、載っている signal は必ず条件を2つ以上持ちます。

**datasheet が同じことを散文で言っていて、2つ目の資料として読んでいます。**
注記は `SDIO_D0和SDIO_D1默认映射自动改到PB14和PB15`／`the default mapping of SDIO_D0 and SDIO_D1 is automatically changed to PB14 and PB15`
の形で、条件は同じ文の前半に
あります（`bit[14]ETHMACEN=1与bit[10]SDIOEN=1`。`CH32V407DS0` の英語版だけは
`bit [14] (ETHMACEN) and bit [10] (SDIOEN) ... are both set to 1`）。`basis` に
`ds:<言語>(...)` を足すのは、**signal・pad・条件の項の集合が全部一致したときだけ**です
——項の順は資料で違うので集合で比べます。3つの注記（`I2S3_SD`・`I2S3_MCK`・
`SPI3_MOSI`）は条件をビットで書かず「10M以太网とI2S3を同時に使うと」と書くので、
裏付けにはなりません。

**`errata` 列は、ロット依存があるときその行の `id` を指します。** 「自動で変わるのは
一部の批号だけ」と言っているのは datasheet だけで、その範囲は `errata.csv` が正規化して
1箇所に持っているので、範囲そのものは写さず `id` で繋ぎます。どの errata の行かは
`scan_errata` と同じ契約で決め（`match` を `<mirror相対パス> <注記>` に当てる）、さらに
**その errata の `series` が行の series を名指していること**で絞ります。注記が付いているのに `errata`
が空な行は、**資料がロットの条件を書いていない**という意味です——`CH32V407DS0` の注記には
そもそも批号の条件が無く、`CH32V317` は**自分の pin 表（表3-2）と自分の注記**を持っていて
そちらにも批号の句がありません。批号つきの注記は `CH32V303/305/307` の pin 表（表3-1）と、
型番非依存と断っている複用功能の表（表3-4）に付くものです。

### `clock_configs.csv` / `clock_prescalers.csv` / `clock_sources.csv` / `clock_symbols.csv` / `clock_init.csv` / `evt_variants.csv`

EVTが`system_ch32*.c`に用意しているクロック設定です。1関数=1設定で、本体はレジスタ書き込みの列そのものなので、そこから発振器・各クロックドメインの周波数・バス分周・PLL設定・flash latency・RCC外のレジスタを読み出しています（`pipeline/build/extract_clock_tree.py`→`pipeline/build/build_clock.py`）。**PDFもコンパイラも要らず、静的に読むだけ**です。

読み方に注意が要る列が4つあります。

**`domains`は`名前=Hz`を`;`で並べます**——`SYSCLK=400000000;CoreCLK[V5F]=400000000;CoreCLK[V3F]=100000000`。ほとんどのfamilyは`SYSCLK`だけですが、**CH32V407はSYSCLKとHCLKが別**、**CH32X315はSYSCLK/CoreCLK/HCLKの3段**、**CH32H417は双核なのでCoreCLKがコアごと**です。`SYSCLK = HCLK`という1段のモデルではこの3 familyを表せません。名前が周波数を言っていない設定（`SetSysClockToHSE`＝水晶に直結）は**空**にしてあります。水晶の周波数は基板の属性でchipの属性ではないためです。

**`SYSCLK=`は常に本当のSYSCLK**です。EVTの`SetSysClockToN`のNは**HCLK（HPREの後）**なので、HPREが1でない設定は`SYSCLK=N*hpre;HCLK=N`と書きます——CH32M030の`SetSysClockTo72_HSI`はPLL固定のHSI×18＝144MHzをHPRE/2して`SYSCLK=144000000;HCLK=72000000`、X035の8〜24MHzはHSI 48MHzの分周、V003/V006の8MHzは24MHzの/3です（2026-10-22まで`SYSCLK=72000000`と書いていて、ArduinoCore-CH32RVがM030を144MHzのまま走らせて止まった）。

**`condition`はコンパイル時分岐です**。CH32V307の144MHzは`#ifdef CH32V30x_D8`で`RCC_PLLMULL18`、`#else`で`RCC_PLLMULL18_EXTEN`を書きます。**1つの関数が2つの事実**なので、分岐ごとに行を分け、どちらかを`condition`が言います。

**`outside_rcc`はRCC以外に触るレジスタです**。CH32L103/V103/V205/V20x/V30xはHSIからPLLを回すとき`EXTEN`を触ります（`EXTEN->EXTEN_CTR |= EXTEN_PLL_HSI_PRE`）。**CH32V205だけはこのregisterを`CTLR0`と呼びます**。「RCCだけ見ればよい」というモデルでは組めません。

**`evt_copies`は「何個のコピーがこの設定を書いているか」です**。EVTは`system_ch32*.c`を例題ごとに配っていて、**コピーは同一ではありません**（CH32H417は390個中に12種類）。`162/168`なら主流、`4/168`なら特定の例題専用です。捨てずに全部載せて、判断はconsumerに委ねています。

`ppre1`に注意してください。CH32V20x/V30xはHSI由来のどの周波数でも`ppre1=2`で、**`PCLK1 = HCLK/2`**です。USART(BRR)・I2C(FREQ/CKCFGR)・SPI(BR)を`PCLK1 = F_CPU`前提で書くと、PLLを使った瞬間に壊れます。

**`fpre`は CH32H417/X315 の V3F 側（HCLK）の分周**です。H417 の 400M 設定は`fpre=4`で V3F を 100M にします（`domains`の`CoreCLK[V3F]`と一致）。**`pll`の`記号=0`**は、その field だけを消して値を書かない設定です——CH32H417 は`RCC_SYSPLL_SEL`をクリアして PLL を SYSPLL に選び、`RCC_SYSPLL_GATE`で通します（V407 もゲートを持つ）。旧 family のように複数の field を束ねて消してから値を書く形は`=0`と読みません（2026-10-21、ArduinoCore-CH32RV の依頼。H417 の倍率`RCC_PLLMUL16`は綴りが`PLLMULL`と違って取りこぼしていた）。

`flash_latency`が空の行は**その設定がlatencyを書かない**ことを意味します。書くfamilyの範囲も違います: V003は0〜1、V006/V103/L103/X035は0〜2、M030は0〜3、V205は0〜4。

**`flash_sck_div`は待ちサイクルではなくフラッシュクロックの分周比です。** CH32X315とCH32H417のFLASH_ACTLRは`LATENCY[n:0]`を持たず、`SCK_CFG[1:0]`で**HCLKを何分周するか**を選びます。記号名が`FLASH_ACTLR_LATENCY_HCLK_DIV4`なので`flash_latency`に入れると「4待ち」と読まれてしまい、単位が違うので列を分けました（`check_tables.py`が両方を持つ行を弾きます）。**CH32X315はHCLK/1・/2・/4・/8、CH32H417はHCLK/2**です。240MHzへ上げるのに既定のままだと落ちるので、落としたままにはできない事実です。

**CH32V407 も同じ「FLASH アクセスクロック＝HCLK/n」を持ち、場所が違います**——`FLASH_CTLR`の`SCKMOD[1:0]`（RM: `00`＝HCLK、`01`＝/2、`10`＝/4）。120MHz は 1、240/350/400MHz は 2、480MHz は 4 で、`flash_sck_div`に入ります。V407 は SCKMOD を変える前に`FLASH->KEYR`と`MODEKEYR`へ鍵（`0x45670123`・`0xCDEF89AB`）を2組書き、後で`FLASH->CTLR |= 0x00008080`とします。記号の無い数値の書き込みなので、**`flash_writes`列が書いた順に持ちます**（CH32X315 は同じ手順を`SystemInit`で行うので`clock_init`の step 10〜15 にあります）。V407 の`pll`には CFGR2 の`RCC_SYSPLLSRC_PLL`と`RCC_SYSPLLDIVn`（120MHz は DIV2、他は DIV1）も入ります（2026-10-27、ArduinoCore-CH32RV の依頼。下線の無い綴りを取りこぼしていた）。

**CH32X315 は USBHS/USBSS の PLL を系統クロックの源にします**——`pll`は EVT の書き込み順に、CFGR2 の源と基準（`RCC_USBHSPLLSRCC_HSI`・`RCC_USBHSPLLREFSEL_20MHz`）、CFGR0 の`RCC_PLLSRC_USBHSPLL_480M`と`RCC_PLLDIV2`、切り替え前の`RCC_PLLGATE=0`を持ちます（480M/625M は`RCC_PLLSRC_HS`＋`RCC_PLLHS_SRC_*`）。PLL を起動する`RCC_USBHSPLLON`と準備完了の`RCC_USBHSPLLRDY`は設定ではないので`pll`に入れず、`clock_symbols`に役割つきで載ります（他 family の`RCC_PLLON`と同じ扱い）。`記号=0`の判定は名前ではなく bit の重なりで行います——H417 の 480M は`RCC_SYSPLL_SEL`を消してから同じ field の`RCC_SYSPLL_USBHS`を書くので`=0`ではありません（2026-10-27 まで誤って`RCC_SYSPLL_SEL=0`と出していた）。

**X315 の CPU は CoreCLK（HPRE の後）で、HCLK は FPRE でさらに割ったバスです**（RM のクロックツリー図 p.15: HPRE の出力が「to Core/memory」、その後ろに FPRE /1・/2 → HCLK）。**SysTick の時計は資料で食い違います**——図は「/8 to Core System timer」を FPRE より前（コア側）から出し、STK のレジスタ表（p.84）は STCLK を「1: HCLK、0: HCLK/8」と書きます。CoreCLK = HCLK の設定では同じ値です。

**V407 の CPU は HCLK で動きます。** データシートと RM のクロックツリー図が HB プリスケーラの出力を「to HB bus/core/memory/DMA」と書いています（DS en p.9／zh p.6、RM en p.19／zh p.17）。EVT の設定はどれも`HCLK = SYSCLK/2`で、**480MHz 設定の HCLK 240MHz は比較表の CPU 上限`Max: 200MHz`を超えます**（EVT が用意している設定であって、資料の保証範囲ではない）。

この2 familyは**書き方も違います**——レジスタを直接触らず、ローカル変数へ写して直してから書き戻します（`FLASH_Temp = FLASH->ACTLR; FLASH_Temp &= ~FLASH_ACTLR_SCK_CFG; ...`）。`BLOCK->REGISTER op= value`しか見ていないと中身が丸ごと見えず、これが「X315はlatencyを書かない」という誤りの原因でした。

**この3表だけはseriesではなくfamilyで引きます。** クロックツリーはsiliconの性質で、EVTのcloneは1 silicon分だからです（`families.csv`がどのseriesを覆うかを持っています）。seriesで引くとCH32V20xの19設定がV203とV208へ複製されるうえ、2つのfamily dirが同じseriesに触れている場合（V203はCH32V20xとCH32V205の両方から作られたSKUがある）に**別のsiliconのツリーを拾います**。

`clock_sources.csv`はUSB・RTC・ADC・I2S・RNG・ETH等を「どのクロックから取れるか」で、`<fam>_rcc.h`の`RCC_*CLKSource_*`定数と、それがどのregister fieldへ行くか（`<fam>_rcc.c`の`RCC_*CLKConfig`）の組です。ここも`condition`が要ります——CH32V20xは`RCC_RTCCLKSource_*`の**値0x300が、D8/D8Wでは`HSE/512`、それ以外では`HSE/128`**です。同じ値が別の意味になるので、分岐を落とすとRTCが4倍ずれます。USBの`PLLCLK_Div5`もD8/D8W限定です。CH32X035は選択肢が1つも無く、USB PHYがクロック選択を必要としないことと整合します。

**`clock_symbols.csv`は`pll`と`outside_rcc`の記号を数値に落とします。** この2列だけは値ではなく**記号名**が入っています（`RCC_PLLMULL18`、`EXTEN_PLL_HSI_PRE`）。名前から値は導けません——CH32V307の`RCC_PLLMULL18`は`0x003C0000`、`RCC_PLLMULL18_EXTEN`は`0x00000000`で、**同じ「×18」が別の値**です（`RCC_PLLMULL15`は`0x00340000`、`_EXTEN`版は`0x00380000`で、ずれ方も一定ではありません）。1行が(family, symbol)で、`value`は**シフト済みの10進**（`clock_prescalers.value`と同じ規約）、`register`は書き込み先を`BLOCK->REGISTER`で、`address`はそのregisterの**絶対アドレス**です。

アドレスを載せているのは、レジスタ名から場所が決まらないからです。EVTは`#define EXTEN_BASE (HBPERIPH_BASE + 0x3800)`のように**base定数の連鎖**で書き、綴りもfamilyで違います（`HBPERIPH_BASE`と`AHBPERIPH_BASE`）。**CH32V205だけがEXTENのregisterを`CTLR0`と呼び、CH32X315はEXTENを`0x400220C0`に置きます**（他は`BASE+0x3800`）。`pipeline/build/extract_addresses.py`がbase連鎖とstructのメンバーオフセット（reserved配列も数える）を解いています。

**`evt_variants.csv`は型番→コンパイル時macroです。** `condition`列が`CH32V20x_D8W`や`CH32V30x_D8`といったmacroを参照しますが、どの型番がどれに該当するかはEVTのdevice headerの**コメントにしか書かれていません**。該当するfamilyは3つで、既定値（headerが最初から有効にしているもの）は`default`列が言います:

| family | macro | 該当型番 |
|---|---|---|
| CH32V20x | `CH32V20x_D6`（既定） | CH32V203 の F6/F8/G6/G8/K8/C6/C8（11型番） |
| CH32V20x | `CH32V20x_D8` | CH32V203RBT6 のみ |
| CH32V20x | `CH32V20x_D8W` | CH32V208 の4型番 |
| CH32V307 | `CH32V30x_D8` | CH32V303 の5型番 |
| CH32V307 | `CH32V30x_D8C`（既定） | CH32V305/V307/V317 の9型番 |
| CH32V006 | `CH32V002` / `CH32V004` / `CH32V005` / `CH32V006`（既定） / `CH32V007_M007` | 型番の先頭一致で26型番 |

**macroを設定しないプロジェクトは既定のvariantで黙って通ります。** CH32V203RBT6にD6のまま組めば、HSE_VALUEが24MHzのまま（正しくは32MHz）、周辺の集合も違う、という形で表に出ません。

**`clock_symbols.csv`の`role`列は、その記号が何なのかを言います。** 観測から決めています——`&= ~X`なら`mask`、`|= X`なら`value`、`while(REG & X)`なら`poll`。438行の内訳は value 226 / mask 177 / poll 35 です。

マスクが要るのは**setterが全部read-modify-writeだから**です。値だけでは書けません。ところが**ベンダのコード自身がフィールドをクリアせずにORしている**ことがあり（CH32V20xは`RCC->CFGR0 |= RCC_HPRE_DIV1`をリセット値に依存して書く）、ソースの観測だけではマスクが揃いません。足りない分はヘッダの形から認定しています——「名前が`_`境界で他の2つ以上の記号の接頭辞になっていて、値が連続した1本のビット列である」。これがちょうど`RCC_HPRE`（対`RCC_HPRE_DIV1..DIV512`）・`RCC_SW`（対`RCC_SW_HSI/HSE/PLL`）・`FLASH_ACTLR_LATENCY`に当たり、`RCC_HSEON`のような単一ビットには当たりません。レジスタの位置はヘッダのbannerコメント（`/*** Bit definition for RCC_CFGR0 register ***/`）から引きます——名前は`RCC_ADCPRE`がCFGR0のものだと言わないので。

出所は`basis`で分かれます: **`evt(device-header+system_ch32*.c)`は設定コードが実際に書いたもの（309行）、`evt(device-header)`はヘッダに定義があるだけ（129行）**です。

**`confidence=conflict`はヘッダが1行の中で自分と食い違っている記号です。** 5件あります。代表は`FLASH_ACTLR_LATENCY`で、CH32V003/V006/V103/X035が値`0x03`（2bit幅）に対しコメントは`LATENCY[2:0]`（3bit幅）と書きます。名前を信じるか数を信じるかで書けるマスクが変わり、狭い方ではlatency 4が書けません。`basis`に両方の読みを残しています（`+!evt(device-header-comment:FLASH_ACTLR_LATENCY[2:0])`）。**マスクの幅自体もfamilyで違います**: V003/V006/V103/L103/X035が`0x03`、V20x/V307/M030が`0x07`、V205が`0x0F`。

比較は位置ではなく**幅**でしています。コメントは*フィールド内*のbit番号を書く慣行なので、`RCC_SWS[1:0]`はマスク`0xC`（3:2に置いた2bit）と矛盾しません。位置で比べると全familyが矛盾判定になります。

**`clock_init.csv`は`SystemInit`と各クロック設定の関数の手順です。** ここだけ順序（`step`列。関数ごとに0から）を持ちます。順序が方針ではなく**EVTが書いている順の転記**だからです——`SystemInit`の`RCC->CTLR |= 1`はSWをクリアする前に来なければ動かすクロックが無くなり、CH32X315 の設定は USBHS PLL の源と基準→`USBHSPLLON`→準備完了の待ち→PLLSRC/PLLDIV→Flash の SCK→PLLGATE を下ろす→SW の順でなければ切り替わりません。`function`は`clock_configs.config`と結合します（採用した版＝`evt_copies`の主流の本体から写す）。2026-10-27 まではクロック切替の順序を「方針」として入れていませんでしたが、consumer が EVT と同じ順で叩くには写しが要るので、**EVT の順の事実として**持つことにしました（ArduinoCore-CH32RV の依頼）。タイムアウトの方針や、EVT と違う順で叩いてよいかはここでは言いません。ドライバ関数の呼び出し（L103 の`RCC_HSI_LP_Cmd(ENABLE)`）はレジスタの書き込みではないので手順に入りません——関数の中の HSI トリム（`RCC_AdjustHSICalibrationValue`）だけは`trim`として呼ばれた位置に入ります。

この表が必要なのは、`SystemInit`が**記号ではなくベタのhexで書かれている**からです（`RCC->CFGR0 &= 0xF8FF0000`）。記号ベースの抽出には何も見えません。`action`は`set`(`|=`)・`clear`(`&=`)・`write`(`=`)・`poll`(`while`)・`trim`の5種で、**`clear`の`value`は原典どおりのANDマスク**（残すビット。落とすビットではない）です。数で書かれたマスクはそのまま、設定の関数に多い`&= ~X`は`~X`を32bitで取った値です（`~`を外したXは落とすビットで意味が逆になる）。

**HSIの工場トリム**も`action=trim`の行で入っています。3 familyが工場値を固定アドレスから読んで校正します。飛ばすとHSIが規格外のままです。

| family | 読む場所 | アドレス | マスク | 条件 | 書き込み先 | 出てくる関数 |
|---|---|---|---|---|---|---|
| CH32V003 | `CFG0_PLL_TRIM` | `0x1FFFF7D4` | `0x1F` | `!= 0xFF` | `RCC->CTLR` | `SetSysClockTo_48MHZ_HSI` |
| CH32L103 | `HSI_LP_TRIM_BASE` | `0x1FFFF72A` | `0x1F` | — | `RCC->CTLR` | `SetSysClockToHSI_LP` |
| CH32V205 | `HSI_LP_TRIM_BASE` | `0x1FFFF72A` | `0x1F` | — | `RCC->CTLR` | `SetSysClockToHSI_LP` |

**記号名がfamilyで違います**（`CFG0_PLL_TRIM`と`HSI_LP_TRIM_BASE`）。CH32V003は`SystemInit`でも`0x10`という既定値を無条件に書き、あとで工場値が`0xFF`でなければ上書きします——つまり**未書き込み品では既定値のまま**です。CH32L103とCH32V205は低消費HSIの設定関数の中だけで、常時ではありません。

出典は`evt(system_ch32*.c)`・`evt(rcc-header+rcc-driver)`・`evt(device-header+system_ch32*.c)`・`evt(device-header)`・`evt(system_ch32*.c+device-header)`・`evt(device-header-comment)`で単一資料のため**conflictを除いて全行reference**です。reference manualが同じfieldを記述しているので、そちらを second reading にするのが確定化の道筋です。

### `debug_data.csv`

**debug module の data0/data1 レジスタの hart 側アドレス**（consumer の R-27。SDI print＝DMDATA0/1 の
mailbox 経由の printf が書く番地）。1行1 family。**番地は die で違う**——V2 系（V003/V00x）は
`0xE00000F4`、V4 系（L103/M103・V20x・V30x・X035）は `0xE0000380`、V3 系の多く（M030・V205・V407・X315）
と H417 の両コアは `0xE0000340`、ただし V3A の V103 は `0xE0000380`。core 世代では決まらないので family 単位。

出所は3つで、揃ったものが `confirmed`:

| basis | 中身 |
|---|---|
| `evt(<debug.c>)` | 各 EVT の debug.c の `#define DEBUG_DATA0_ADDRESS ((volatile uint32_t*)0x…)`（SDI_Printf の実装）。family 内の全 debug.c で同じ値であることを見る（`+N more`） |
| `manual:qingke-vN(dataaddr=0x380)` | QingKe プロセッサマニュアル debug 章の hartinfo 表。**V2（`0x0f4`）と V4（`0x380`）は固定値**、V3 と V5 は `0xXXX`＝「以具体读出为准」（実装ごとに hartinfo を読め）なので `dataaddr=read hartinfo` と書き、根拠には数えない |
| `hartinfo:wch-linke(...)` | WCH-LinkE の HARTINFO 実測（`curated/debug-data-measured.json`）。日付・対象は各 basis に保持。従来の V003・V103・V203・X035・L103 と、2026-10-10 の M030・V407・H417 |

CH32H417 は EVT に define が無く（SDI_Printf 例が無い）、V5/V3 のマニュアルは値を固定しないので、
両コアの実測による `0xE0000340` / `0xE0000344` を `reference` として収載。
独立2セッションの hartsel 0/1 が HARTINFO `0x00212340` を返した。M030・V407 は実測と EVT が一致して `confirmed`。
`dm_data1_addr` は常に `dm_data0_addr + 4`
（`check_tables` が見る）。生成は `pipeline/extract/manual/extract_debug_data.py`。

### `debug_wiring.csv`

**debug配線（1線SWIO／2線SWDIO+SWCLK）のWCH-Link manual側の証拠**（consumerのR-29）。
1行1 series（26行——manualに載らないM103は行なし。M103のwire数はdatasheetの節見出しが持つ）。
出所は`WCH-LinkUserManual.PDF`（zh 2.8／en 2.7、WCH-commonにmirror）の2箇所で、zh/enが
一致した行が`confirmed`:

- **配線表**（常用芯片型号／SWDIO／SWCLK）→ `swdio_pad`・`swclk_pad`。SWCLK欄が`-`の
  chip（V003・CH641）は`swclk_pad`空＝1線のみ
- **両対応の注記**（「…支持单线（SWDIO）和两线（SWDIO-SWCLK）调试接口」）→ `dual_support=yes`

抽出は新経路（`pipeline/extract/manual/extract_debug_wiring.py`。構造化bundle入力で、
zh版のページを跨ぐ配線表はL1結合層で結合してから読む）。chip群のtoken→seriesは
総当たりの辞書で、辞書に無いCH32系tokenが現れたら生成が落ちる。**manualの主張を
pin表が裏付けない箇所が2つ**（V002/V004——manualはV00x群を両対応と括るが、両者の
pin表にSWCLKが無くdatasheetの見出しも1-wire）——証拠はmanualの綴りのまま残し、
裁定は`index/debug_interfaces`側（見出しを採り、manualの異議をbasisに記録）。

### `option_bytes.csv`

**ユーザー選択字（option bytes）領域の書き込みレイアウト**（consumer依頼R-30——
構造化した`target option get/set`と工場値書き戻しには、各バイトの意味・補数
バイトの配置・書込単位が要る）。RMのoption bytes章「用户选择字信息结构」表から
family×バイトごとに1行。全11 RMが同じcaptionでこの表を持つ（2026-09-01実測）。
新経路の抽出（`pipeline/extract/rm/extract_option_bytes.py`・bundle入力・
ページ跨ぎ断片はL1で結合）。

- `address`／`offset`: バイトの絶対番地と、OB base（領域の最小番地）からの
  距離。baseは`register_blocks.csv`の`OB` blockと`check_tables`が突き合わせる
  ——RMの表とEVTヘッダという独立な2ソースの相互検査
- `byte`: 記載どおりのバイト名（RDPR／USER／Data0／WRPR0／Reserved…）
- `complement_address`: 補数バイト（`nRDPR`…）の位置。表が対にしていない
  バイト（Reservedの語）は空
- `write_unit`: 領域の書込方式。「用户选择字编程」手順が名指す制御bitで分類
  ——`half-word (OBPG)`（V003系）か`fast page, 32-bit buffer writes (FTPG)`
  （L103/M030系）。RMが「高バイトはFPECが自動で反码を計算する」と書いていれば
  `; complement auto-computed`を足す。ちょうど1方式に当たらなければ生成が落ちる

zh/enの両版が一致した行が`confirmed`。~~CH32V407（RMがzh単独）は`reference`~~ → **2026-09-04 に V407 の en 版 RM が加わって全98行 `confirmed`**。

### `option_byte_fields.csv`

**option bytesのbit割当とRM記載の復位値**（構造表の直後にある無captionの
「名称/字节」表から）。記載されたfieldまたはbyte群ごとに1行: `byte`（RDPR／
USER／Data0-Data1／WRPR0-WRPR3）・`bits`・`field`・`default`、WRPR群の行には
`wrpr_bit_protects`——**1bitが保護する範囲**をWRPR群の説明文から（「N個扇区×
サイズ」・「4K字节」・DBMODE条件つき、の3形。どれにも当たらなければ生成が
落ちる）。復位値は**RMが述べる粒度のまま**残す——工場出荷の生バイト列への合成は導出なのでしない
（consumer側が新品実測との突き合わせに使う）。両版の比較は復位値セルの
**値トークンの列**で行う（周りの散文は言語で違い、文字層では句読点がセルに
漂着する）。識別子・値は空白とdashだけ畳んで資料どおり。**第三の証拠があるzh/en齟齬は
裁定済み**（2026-09-02）——X315のbitは`USBHSDLEN`（EVTの`ch32x3x5_flash.h`が
en版の`USBFSDLEN`ではなくzhを支持）、FV2x/V3xのSRAM分割fieldは`RAM_CODE_MOD`（OBR読み出し側が支持。
en版は無名のまま）、X035の復位値は`xxxb`（`rule:bit-width`——[7:5]は3bit）——
いずれもconfirmedで、もう片方の版の異議はbasisに残る。証拠の無い齟齬は
`conflict`のまま（文書ごとに逆転するIWDG_SW/IWDGSWの綴り、X315のWRPR粒度）。

**WCH の EVT が各 field をどう書くか**——`option`・`evt_argument`・`evt_values`。「IWDG をソフト
モードに」と書き込むには field と極性が要り、それを両方言っている API が EVT の
`FLASH_UserOptionByteConfig`（`Peripheral/src/*_flash.c`）です。引数の並びがその family の取る
option、説明コメントが引数ごとの定数、`inc/*_flash.h` が定数の値を言います。引数は、その定数が
**変わる bit** の USER field に結びます——CH32V407 の `OB_RAM_CODE_MOD0/1`（0x80/0xC0）は Reserved の
bit7 を両方とも既定値 1 で立て、bit6 だけで選びます。変わる bit が2つの field に跨る、またはどの
field にも当たらない引数があれば生成が落ちます。header の宣言は読みません。CH32M030 の header は
`FLASH_UserOptionByteConfig(uint16_t OB_IWDG, uint16_t OB_STOP, ...)` と宣言しますが、動く .c は
STOP・STDBY・RST・RST_PIN・OV_CFG を取ります。違うのは引数の名前だけで（数と型は同じ）、header に
`OB_IWDG_*` の定数は無く、RM の USER bit0 は Reserved なので、chip についての食い違いではありません。
WRPR の行の `1=protected` は `FLASH_EnableWriteProtection` の引数の向きで、この関数は引数の補数を
書くので、書かれたバイトの中では 0 の bit が保護です。

### `device_id_addresses.csv`

**32bit chip識別子（device_id）の読み出し番地をfamilyごとに**（consumer依頼
R-28——chip IDによるtarget自動判定）。一次資料はEVTの`DBGMCU_GetCHIPID()`——
`*_dbgmcu.c`の即値、またはdevice headerの`CHIPID_BASE`で解決する`CHIPID`
マクロ（L103/V205）。全12 familyに行がある——**第三者DBに無いfamilyも含む**
（V205/V407/X315は`0x1ffff704`、M030だけ独自の`0x1ffff384`）。`check_tables`が
`memory_map.csv`のCHIPID領域（ある家系）と、`device_ids.csv`全行の`id_addr`と
突き合わせる。

### `esig.csv`

**flash 容量と 96 bit の UID を読む番地**（依頼 R-35: `getFlashChipSize()`・チップ ID）。RM の電子署名（ESIG）の章の表から、1行1（family, register）: `FLACAP`（16 bit、flash 容量、単位 KiB）と `UNIID1`〜`UNIID3`（32 bit の語が3つ、`UNIID1` が下位）。工場で書かれる読み出し専用の語で EVT の構造体が無いので `registers`/`register_map` には現れない。幅は `R16_`/`R32_` の接頭辞、単位は field の説明（`以Kbyte为单位` / `in unit of Kbyte`）から。RM の両版を読み、番地と幅が一致すれば `confirmed`（いまは48行すべて）。**CH32M030 だけ `0x1ffff3a0` 起点**、他の family は `0x1ffff7e0`。`check_tables` は全 family に4行、`FLACAP` が 16 bit・KiB、UID の3語が 4 byte 間隔であることを見る。**実測では固有なのは `UNIID1`|`UNIID2` だけ**——`UNIID3` は全1か、別チップで同じ値（エラッタ `esig-uniid3-not-unique`、2026-10-01）。

### `device_ids.csv`

**型番ごとの32bit device_id**。`pipeline/build/build_device_ids.py`が読むのは公式EVTの`DBGMCU_GetCHIPID`のChipID Listだけ。
照合は完全一致か末尾の温度グレード1/6/7の省略だけ。封装の接尾辞は推測しない。
`basis`にmirrorのcommit、file、資料の型番表記とIDを残す。EVT内でIDが食い違えば
生成を止め、1型番に複数IDを書くEVT行（CH32V203F6P）は収載しない。
2026-10-14 まで第三者DB ch32-rs/ch32-data も取り込んでいたが、外部サイトに依存しないため外した
（取り込み72行のうち67行はEVTと同値。EVTに根拠が無い3型番と、V003の重複4行が消えた）。

資料による登録は`reference`。`curated/device-ids-measured.json`のmemoryと
AttachChip実測に一致した行のみ`confirmed`、`id_source=memory`にする。
ID確認はflash書き込み検証を意味しない——consumer が erase・program・readback をその型番で通した記録（`curated/flash-measured.json`の`programmed`）がある行だけ`note`を「flash programming verified」にし、`basis`に`flash:<誰>(...)`を足す（2026-10-22: ch32rv、CH32M030G8R7・CH32V407WEU6、OEP probe の1線SWIO。2026-12-09: ArduinoCore-CH32RV、12型番をスケッチから消して書き、プローブで読み直した）。IDを測っていない行にも付く。同じ記録は`flash_program_method`の該当familyの行の`basis`にも`measured:<誰>(...)`として入る。`dont_care_bits`は`[7:4]`。
108型番のうち102型番を収載。未登録はCH32M007K8U7・CH32V103C6T6・CH32V103C8U6・CH32V203C6U6・CH32V203F6P6・CH32X035D8U6の6型番（EVTにIDが無いか、複数IDで曖昧）。
**1型番1行を保つ**——consumer の ch32rv は型番をキーに読む（2行目が黙って上書きされ、
もう片方の ID のチップを誤って拒否する）。1型番に複数 ID を載せる形にするときは、先に ch32rv へ知らせる（2026-10-14 合意）。兄弟の封装から ID を推測しない。

### `link_firmware.csv`

WCHが配るデバッガ用ファームウェアの一覧。生成は`pipeline/build/build_link_firmware.py`で、
`WCH-LinkUtility.ZIP`（またはMounRiver Studio同梱の同じディレクトリ）を読む。
**`.bin`自体はこのrepositoryに置いていない**——再配布になるため、載せるのは
sha256・サイズ・取得元URLだけ。

**「あなたのLinkは古い」を言える**（2026-08-29、F-11 解決）。`wcfg_version`列はWCH独自の
番号（`wchlink.wcfg`の`CH32V307Ver=42`等）で、実機がUSBで申告する`major.minor`との
対応は **`wcfg = major*10 + minor`**（majorは観測した全個体で2）。復号した値が
`reported_version`列で、`tools/read_link_version.py`が実機から読んだ値が
`measured_version`列。**両者が食い違う行は`conflict`にする**規則で、いまは全一致
（実機を持っている2機種ぶんだけ埋まり、残り8行は空）。導出と実測の記録は
[docs/link-firmware-survey.ja.md](../docs/link-firmware-survey.ja.md)。
「手元のファイルが今配られているものと同じか」は**sha256**で判る。

MCUの割り当ては推測ではなく先頭命令から出している（`02`=8051の`LJMP`、
`6f`=RISC-Vの`jal`）。WindowsのZIPとLinux版MounRiver Studioの10本は
**sha256まで完全に一致する**ので、更新にWindowsは要らない。

### `systick.csv`

SysTickのregister配置。`core_riscv.h`の`SysTick_Type`から機械抽出する
（`pipeline/build/build_systick.py`）。**配置が4種類あり、CH32V103だけ`CMP`の位置が違う**
——他11 familyは`CMP@0x10`だが、CH32V103は`0x10`が`CMPHR`（上位32bit）で
比較値の下位は`0x0C`。`write_bits`列が「8bit単位でしか書けない」を言う。
CH32H417は`SysTick`が2本ある（双核なのでコアごと）。bit定義はreference manualに
しか無いので[register-map-survey](../docs/register-map-survey.ja.md#先出し1-systickr-24追補3のe-1)に置いた。

### `pin_alternate.csv`

**AF番号をどこに書くか。** `pin_functions.csv`の`route = af-N`（5,452行）のNの
書き込み先で、1行1（family, pad）。`pipeline/build/build_pin_alternate.py`。

CH32V205・CH32X315・CH32H417の3 familyは**AFIO remapを持たない世代**で、
経路をピンごとの4bitのAF番号で選びます。残る9 familyの`remap_fields.csv`と
対になる表です。

| 世代 | 経路の選び方 | 表 |
|---|---|---|
| remap（9 family） | `AFIO->PCFR1`の周辺機器ごとのフィールドに経路番号 | `remap_fields.csv` / `remap_routes.csv` |
| AF（3 family） | `AFIO->GPIOx_AFLR`/`AFHR`のピンごとの4bitにAF番号 | この表 ＋ `pin_functions.route = af-N` |

`pin 0-7`が`AFLR`、`pin 8-15`が`AFHR`で、下から4bitずつ。この規則は決め打ちでは
なくEVTの`GPIO_PinAFConfig()`の`~(0xF << (tmp << 2))`と`GPIO_PinSource >= 0x08`を
読んで確かめています。**番地はfamilyごとに違います**——CH32H417のAFIOは`PCFR1`の
直後にAF registerが並ぶので`GPIOA_AFLR`が`0x40010004`、CH32V205とCH32X315は
`ECR`/`EXTICR`/`CR`が前にあるので`0x40010020`から。同じ番地がfamilyによって
別のregisterを指します（CH32H417の`GPIOD_AFHR`とCH32V205の`GPIOA_AFLR`）。

`check_tables.py`が**`af-N`の行すべてについて書き込み先の存在**を見ます。
経路の情報が行き止まりになるのを防ぐためで、これが無いままV205のPWMが
consumer側で全滅していました（docs/worklist.ja.mdのF-10/F-12）。

### `memory_configs.csv`

**FLASH/SRAMの境界が用户选择字（option byte）で動くpart**の組合せ表。
1行1（型番, 符号）。`products.csv`の`flash_bytes`/`sram_bytes`はdatasheetの比較表が
載せる1組しか言わないので、振り直せること自体がそこから読めません（`pipeline/extract/rm/extract_memory.py`）。

対象は**19 part / 3 family**——CH32V20xの`_D8`/`_D8W`（V203RB・V208）、
CH32V30xのC品（V303RC/VC・V307RC/VC/WC・V317VC/WC）、CH32V407/V467。
CH32X315は`Link.ld`のコメントが可変だと書いていますが**嘘**です
（V407からのコピー忘れ。headerに`RAM_CODE_MOD`が無く、480K=零等待192K＋
非零等待288Kで固定）。

**「出荷時の組」と言えるものはありません。** RM 32.4.6は`RAM_CODE_MOD`の復位値を`x`と
書き、「USERとRDPRTはシステムリセット後に用户选择字領域から読み込む」と注記します——
決めるのはoption byteで、RMはその出荷値を書きません。EVTも決めません。
例題ごとに違う組をlinkしています（符号表に載る組だけ数えて）:

```
CH32V20x   128K+64K ×14  144K+48K ×1
CH32V307   256K+64K ×17  192K+128K ×8  288K+32K ×2
CH32V407   576K+136K ×7  512K+200K ×1
```

そこで列は「既定」と名乗らず、**出所を名前にします**——`datasheet_value`は
**datasheetの比較表が載せる組**（`products.csv`の`sram_bytes`に当たる行）で、
それ以上の意味は持ちません。**可変partのlinker scriptを起こす側は、
どれか1組を決め打つのではなく自分のscriptに合わせてoption byteを書く**必要があります。

`condition`はその符号だけに付く制約（`110`は批号倒数第六位が0でない品のみ）。
書き込み先と読み出し先を別の列で持ちます——`option_byte_bits`が
`0x1FFFF800`のUSERバイトの中の位置（書く側）、`obr_bits`が`FLASH_OBR`の中の
位置（読む側）。

**CH32V20x・CH32V30xの行は`conflict`です。** 中文版RMは`RAM_CODE_MOD[2:0]`を`[9:7]`、English版は
`SRAM_CODE_MODE`を`[9:8]`と書き、EVT headerは後者と同じ2bitマスクを持ちます。
組合せが5通りある以上3bit要る（2bitでは`110`と`111`が同じ値になる）ので
中文版が正しく、`basis`に両方を残しています。

**CH32V407の行は実測で`confirmed`です**（2026-12-09）。RMは`FLASH_OBR`の位置を`[8:8]`、EVT headerは`[9:9]`と書きます。CH32V407WEU6で読む速さが変わる位置（zero-waitの終わり）は512Kでした（1語あたり3.5クロックから19.4クロックに変わる）。同じ型番の`FLASH_OBR`は`0x03fffefe`（bit8=0・bit9=1）です。RMの位置で読むと512K CODE、EVTの位置で読むと576K CODEなので、測った終わりと合うRMを採りました。EVTの位置は`!evt(...)`として`basis`に残します。実測は`curated/flash-measured.json`の`zero_wait`にあり、片方の位置だけが測った値と合うときに限って`confirmed`にします（`extract_memory.settle_by_zero_wait`）。

### `interrupts.csv`

割り込みベクタ表。1行1（family, 番号, condition）。**出所はreference manualではなく
EVTのdevice header**で、`IRQn_Type`列挙が番号・名前・1行説明を全部持っています。
コンパイルされる側の定義そのものなので、RMの表を読むより確かです。

**EVTのstartupのベクタ表**（`.word ADC1_2_IRQHandler` の並び）と突き合わせ、その番号にstartupが項目を置いていれば`confirmed`（2026-11-17から。それまでは全行`reference`）。startupの処理関数の名前は`handler`列に持ちます——列挙の名前と違うことがあります（V30xの34は列挙が`ADC`、処理関数が`ADC1_2_IRQHandler`）。variantごとのstartup（`startup_ch32v30x_D8.S`）は名前の末尾が同じmacroの表で、**ヘッダーがvariantの区画に書き落とした番号はstartupから行を足します**（V30xの`_D8`の58 `USBWakeUp`はヘッダーではD8Cの区画にしか無いが、`startup_ch32v30x_D8.S`とRMの表にはある。`reference`）。

`kind`が`exception`（RISC-Vのプロセッサ例外）と`irq`（PFICの周辺割り込み）を分けます。
**境目の番号はfamilyで違います**——ほとんどは16番からですが、CH32H41xは**32番**から
で、16〜28はIPC（コア間通信）とHSEMです（2コアなのでプロセッサ側の枠が広い）。
番号で決め打つと5本を取り違えるので、ヘッダー自身の横断幕
（`RISC-V Processor Exceptions Numbers` / `RISC-V specific Interrupt Numbers`）を
読んでいます。検査は「例外の番号は全部、割り込みの番号より小さい」という形です。

**同じ番号が別の周辺を指すことがあります。** CH32V20xの61番は`_D6`で`UART4`、
`_D8`/`_D8W`で`ETH`。`condition`列がその条件で、どの型番がそのmacroを立てるかは
`evt_variants.csv`が持ちます（`clock_configs.condition`と同じ辿り方）。

### `memory_map.csv`

アドレス空間の地図。1行1（family, kind, region）。**DS 1.2章の図ではなくEVTの
device headerの`*_BASE`定数から**取ります。相対の連鎖
（`EXTEN_BASE = HBPERIPH_BASE + 0x3800`）の解決は`pipeline/build/extract_addresses.py`が
持っています。

`kind`は4種類:

```
memory       FLASH・SRAM・OB（用户选择字）・PIOC_SRAM（PIOC のコード用 RAM。EVT の PIOC のヘッダーの PIOC_SRAM_BASE から）
bus          PERIPH_BASE / APB1PERIPH_BASE / AHBPERIPH_BASE ── 束ねる側
peripheral   TIM2_BASE・GPIOA_BASE … 個々の周辺
link-origin  EVTのlinker scriptが実際に使う先頭番地
```

**FLASHの番地は2つあります。** ヘッダーの`FLASH_BASE`はCH32V307で`0x08000000`、
EVTのlinker scriptは`ORIGIN = 0x00000000`を使います。どちらも実在の窓口で、
**linker scriptを起こす側が要るのは後者**なので両方を別の行で持ちます。
IAPの例題はbootloaderのぶんだけずらしたORIGINを書くので、`link-origin`は
**一番多い値**（＝領域の先頭）を採っています。

`FLASH_R`はFLASHの制御レジスタ（`0x40022000`）で記憶域ではないため`peripheral`です。

### `features.csv`

そのdatasheetが覆うシリーズが持つ周辺の一覧。1行1（series群, 節番号）。

**比較表からは作れません。** 比較表は「シリーズ内で差がある列」しか持たないので、
シリーズ共通の周辺は列ごと存在しません——CH32V307の属性は6種しかなく、USBHSも
Ethernetも行がありません（実際には両方あります）。**「属性が無い＝機能が無い」は
誤り**です。機能説明の章は別物で、その製品が持つ周辺を節見出しとして並べます。

**章番号は決め打ちできません。** CH32L103は`1.4`、CH32V103は`1.5`、CH32V20x/V30xは
`2.5`です。題（`Functional Description` / `功能概述`）で章を探します。

**節番号は言語に依らない**ので中英の対応が推測なしで取れます……が、**保証では
ありません**。CH32V208は23節中18節が対応する一方、英語版が通信系を`2.5.15.1〜6`と
入れ子にし、中文版が同じものを`2.5.19〜`と平らに振るため、残りが噛み合いません
（`reference` 11行）。**その節が片方の版に無いのか、番号の振り方が違うだけなのかは
この表からは決まりません**——題を突き合わせないと分かれないので、生成時は断定せず
一致数・片方のみの数を出します。

**granularityは`series`です。** 1つのfamilyがdatasheetを複数持つことがあり
（CH32V006はV002/V004/V006/V007の4冊）、**節番号は1冊の中でしか一意ではない**ため、
familyを主キーにすると別々の冊子の`1.4.17`が衝突します。

書き込み方式（worklistのA8）もここに出ます——`1-wire Serial Debug Interface (SDI)`
（CH32V002/V003/V004/V006/V007）と`2-wire SDI Serial Debug Interface`
（CH32L103・V103・V203・V30x・X035）が節見出しとして立っています。

### `figures.csv`

**型番の図がデータシートのどの版面に在るか。** 1行が `(part_number, kind)` で、`kind` はいまの
ところ `pinout` だけ。生成 README はこれを `#page=N` のリンクにするので、パッケージ対応表から
辿った読者が表紙ではなく図そのものに着く。

**`page_zh` と `page_en` を別の列に持つのは、両版で割り付けが違うから**（`CH32V103R8T6` の
ピン配置図は中文版 p.11・英語版 p.13）。食い違いではないので、この表は構造上 `conflict` を
持たない——`confirmed` は両版が図を描いていること、`reference` は片版だけということ。いまは
図のある 104 型番すべてが `confirmed`（目録の残る1つ `CH32V006K8U6` は、下の限定のとおり行を持たない）。

**1枚の図が複数の型番を代表する。** 図の見出しは完全な型番とは限らず、伏字（`CH32V103Cx` は
C6T6・C8T6・C8U6 を覆う）・温度グレードの桁を省いた形（`...E8R6` に対する `CH32V006E8R`）・スラッシュで連ねた形
（`CH32V303RxT6/CH32V303RCT7`）がある。目録の型番へ展開して1型番1行にし、同じページを指す。

**ページは見出しが載っている版面**で、ピン配置の章（`2.1 引脚排列` / `2.1 Pinouts`）を
**行の順**に歩いて決める。次の節の見出しより上に在る図はまだこの章のもの——`CH32V003` の SOP8
図は、下半分が `2.2 引脚描述` であるページの一番上に在る。

`tools/check_tables.py` が表だけで見ていること: 型番が目録に在り `document` がその型番の
データシートであること・ページが正の整数で片版以上が埋まっていること・`confidence` が埋まった
版の数と一致すること・`basis` の `p.N` が列と同じであること・そして**データシートの表が載せている
型番すべてに `pinout` の行が在ること**。

最後の限定は `CH32V006K8U6`——どの datasheet も載せていない唯一の目録型番（worklist F-76）——の
ためにあります。ピンは述べられています（引脚定义の表は `CH32V006引脚定义（除CH32V006F4U6以外）` と
series 全体を表題にしている）が、QFN32 のピン配置図の見出しは `CH32V006K8U7` としか刷られていないので、
**この表はこの型番の図を主張しません**。K8U7 のページを読んでください。違いは温度グレードだけです。

### `eval_boards.csv`

評価ボードの資料と回路図。**WCHの配布物ではなくEVT同梱**なので`documents.csv`
（ダウンロードURL付きの文書カタログ）には入りません。`kind`で5種類を分けます:

```
board          型番ごとの板（SCHPCB/<型番>-R<版>/）        78
board-variant  用途違いの派生板（-UHSIF- / -USB）            3
board-manual:en / :zh   family単位の説明書              12 / 12
schematic-pdf  family単位の回路図PDF                      12
```

**`board`が一番効きます**——「自分の型番に評価ボードはあるか、版はどれか」に答えます。

**板の名前は型番と別の綴りで、80枚のうち27枚が素の一致では外れます**（温度グレードの
桁落ち`CH32V203CCT`、CH32F系との共用`CH32F&V208C`、区切りが`_`、`x`のワイルドカード
`CH32V4x7RET`、派生板`-UHSIF-`）。`listed_as`と同型ですが、板は**package単位で作られる**
ので複数の型番に当たるのが正常で、末尾の補完も3文字まで要ります（`CH32V208C`→`CBU6`）。
比較表用の`resolve_full_names`（2文字まで・1つに寄せたい）とは要件が違うので別規則です。

決められない3枚は`parts`が空です——`CH32V006K8U6`・`CH32V203K6T6`はcatalogueに無い型番、
`CH32X035USBPD_CH211`はcompanion chip込みのリファレンス板。近い型番に寄せると嘘になります。

`path`はmirrorの中での位置です。**CJK検査から除外しています**——
`EVT/PUB/CH32V30x评估板说明书.pdf`は中文名で実在するファイルで、翻訳したら指す先が
なくなります。「表示する値」ではなく識別子です。

### `errata.csv`

1行1エラッタ（ロット依存の挙動・ハードウェア注意事項）。ソースは`curated/errata.csv`（手編集）で、`condition`列がどのロット/型番に該当するかを持ちます。**両言語datasheetの記載ページ（source_zh/source_en）が記録済みの行はconfirmed**、片方のみはreferenceです。

**資料が言う行に、実機の測定を裏づけとして足せます**: curated/errata.csv の `measured` 列（`<日付> (<記録>)`）は basis に `measured:<日付>(<記録>)` として入り、確度は変えません（確度は資料が決める）。資料の記述を超えて測定で分かったことは、`measured` を出所にした別の行にします（`x035-adc-unavailable-reads-previous`: ADC のチャネル 3/7/11/15 が使えないロットでは、IN3 と IN7 が1つ前のチャネルの値を返す）。**資料の記述と食い違う測定**は `dissent` 列（`<日付> (<記録>) | <測定が示したこと>`）に書き、その行は `conflict` になって、basis に `!measured:<日付>(<記録>)(description=<測定が示したこと>)` として名指されます。`x035-adc-ch-i2c-unavailable` がそれで、データシートはそのロットで I2C が使えないと書きますが、そのロットの ADC の症状を示す CH32X035F8U6 で route 2（PC16/PC17）のハードウェア I2C が通りました。パッケージの刻印が読めないので、ロットはこの行自身が書く ADC の症状で見分けています。

エラッタは今後のdatasheet改版で増えうるため、`pipeline/extract/scan_errata.py`が全datasheetを走査して既知（curated/errata.csvの`match`列の正規表現で識別）と照合し、未知の記述があれば`NEW`として報告します（終了コード1）。NEWが出たらcurated/errata.csvに行を追加し、再実行でNEW: 0を確認します。

**既知の行が根拠を失ったときも走査は落ちます**——資料を引く行なのに、その `match` がどこにも当たらない場合です。いまの文に無いのが**正しい**2種類は除外します: 実機で測った行（`basis` が `measured:…`）と、**過去の版を名指す行**（`basis` が `CH32H417DS0.PDF@V1.8:zh(p.4)`）。後者があるのは、WCH が後の版で注記を消しても制約が無くなったとは言わないことがあるからです——CH32H417DS0 は V1.3〜V1.8 で「批号第5位が0の製品は GPHA・Ethernet・SerDes・CAN を持たない」「クロックツリーの青い部分はそれらに当てはまらない」と書いていましたが、**V1.9 で両方を消しました**。そのロットのチップは市中に残っているので、行は言っていた版を引いて残します。

application manual を引く行（`CH32H417RM.PDF p.374`——「批号第五位小于3」の `h41x-*-lot3` 4件）は、`--rm` の全走査でだけ判定します。

### `absolute_maximum_ratings.csv`

**絶対最大定格**——そこを超えると壊れる限界です。`operating_conditions.csv` の
**推奨動作範囲とは別の事実**なので、表を分けてあります。どちらも `symbol` が `V_DD` で
`min`/`max` を持つのに意味は正反対で、混ぜると区別できません（一度混ぜて測ったところ
`index/parts.csv` の供給電圧が `CH32L103` で `1.8..3.6V` から `-0.3..4.0V` に化けました）。
生成は `pipeline/extract/datasheet/extract_absolute_maximum.py`。

読むのはデータシートの絶対最大定格表（`表3-1 绝对最大值参数表` /
`Table 3-1 Absolute maximum ratings`。章番号は文書によって 3-1 と 4-1）だけです。
全corpus実測で**33表・33版、1文書1表、両版ある16文書はすべて 1/1 の対称**。
表の形が `operating_conditions` と違い、**`条件` の見出しも `典型值` の列もありません**
——条件は見出しの無い欄に書かれ、その欄すら無い版もあります。だから `typ` 列を持ちません。

記号・値・文章の読み方（添字の復元、単位が物理量に合うかの検査＝`UNIT_FOR`）は
`operating_rows.py` と共通です。

**取れていないもの**:

- **記号が物理量を名乗らない行**（en版310行のうち60行）。`∑I_INJ(PIN)`（全I/Oへの注入電流の
  合計）・`|△V_DD_x|` 系（供給ピン間の電圧差）と、`△` が別の行に落ちた綴りの崩れ
- **中文版だけが持つ行**（12行）。表示テキストは英語版から取る設計です

### `operating_conditions.csv`

**電気的特性の章を series ごとに**——クロック・電源電圧・発振器・ADC・Flash・I/O レベル・
リセットのタイミング。生成は `pipeline/extract/datasheet/build_operating_conditions.py`
（新経路——凍結した抽出ロジックをbundle入力で走らせた基礎行＋消費電流・ウェイクアップ
時間の行。基礎行の組み立ては `pipeline/extract/datasheet/operating_rows.py`——凍結 `tools/build_operating.py` の移植で、2026-09-09に元を退役させた）。合成層は凍結ロジックに
触れずに基礎行の `parameter`/`condition` の文字列だけ整えます——割れた下付きの結合（`V DD`→`VDD`）、
説明列の全角約物の半角化、ページ跨ぎで切れたセル（`Accuracy of HSI oscillator (after`＋次ページの
`calibration)`）を bundle の結合gridから補完（括弧が閉じる続きが1つだけのとき）。**行末のハイフンで割れた語**（`high-`⏎`speed`）は繋ぐ——左が全大文字（`V_REF-`のマイナス）か右が接続詞（`low-`⏎`and`の保留ハイフン）のときだけ空白を残す（規則は `pipeline/common/wrap_rules.py`）。

**採る行を記号の一覧では決めません。** 記号は頭字で物理量を名乗る（`V_*` は電圧、`I_*` は電流、
`t_*` は時間）ので、「その量に単位が合っているか」で採ります（`UNIT_FOR`）。資料の記法は決まって
いるので、一覧を持つより新しい family に強くなります。`T_S_*`（温度ではなく ADC のサンプリング
時間）・`t_RET`（年）・`N_END`（回数）は一般の規則より先に置いてあります。

値は数とは限りません。I/O のしきい値は電源に対する式で書かれ（`0.29*VDD-0.07`・
`0.41*(VDD-1.8)+1.3`）、上限が別の記号のこともあります（`F_HCLK`・`VREF+`）。

**取れていないもの**（理由は tool の docstring に）:

- **条件つきの消費電流**——`I_DD` は動作条件（`F_HCLK = 48MHz`・`开启`）が `min` の欄に
  流れ込む表で書かれていて、値として読めません。表の形の問題で、記号の問題ではありません
- **添字が文字層で `*` に化けた式**（`0.45*V+*0.41`。`0.45*V_DD+0.41` のはず）。兄弟の行を
  見れば人には分かりますが推測なので、埋めずに落とします
- **2つの記号が1行に畳まれた行**（`t_/t_r(SCK)_f(SCK)`）。値をどちらのものとも決められません

シリーズごとのクロックと動作電圧です。

- **`F_MAIN`**: datasheet 1ページ目の特徴リストが謳う**系統主頻**。製品として語られる周波数がこれです
- `F_HCLK`/`F_PCLK*`/`F_CORE*`: 電気的特性章「一般動作条件」表の**上限値**。F_MAINとは別の事実で、値も食い違います（CH32V003は本文48MHz・電気的特性の上限50MHz）。README の Clock 列は F_MAIN を優先し、無いシリーズ（CH32X035・CH32H41x）だけ F_HCLK / F_CORE に落とします
- `V_DD`: 動作電圧。ADC使用時・USB使用時などの条件行があります
- **`F_USBCLK` / `F_HCLK(USB)`**（2026-08-22追加）: USBのクロック要求。表ではなく本文にあるので散文から取ります。
  **48MHzは全familyの話ではありません**——USBHS/USBSSを持つCH32V407/V467とCH32X305/X315は専用PLL
  （`USBHS_PLL` 320/480MHz、`USBSS_PLL` 125/357/625MHz）を持ち、48MHzのUSBCLKを使いません。
  この2 familyには行が出ません。`F_HCLK(USB)`は**USB使用時に許されるCPU周波数の列挙**で、
  資料が直接書いています（V103は48/72、L103は48/72/96、V20x・V30xは48/96/144）。
  **離散集合はmin/maxで表せない**ので、許容値1つにつき1行（`typ`に値）です
- **`typ`列**（2026-08-21追加）: 発振器は「**公称値＋確度**」で規定されていて上下限を持ちません。`F_HSI`のばらつきは`ACC_HSI`の±%側にあり、周波数そのものは`typ`にしか出ません。この列が無いあいだ`F_HSI`はmin/maxが空の行で、**PLL入力が決まらないのでSYSCLKが計算できない**状態でした。中英どちらか一方だけが典型値の列を持つ表があるので、両方が値を持つときだけ突き合わせ、英語版が空なら中国語版で埋めます（数値なので言語に依りません）

  **HSIは8MHzではありません。familyで5通りあります。**

  | HSI公称値 | family |
  |---|---|
  | **8 MHz** | CH32L103・M103、V103、V203・V205・V208、V303〜V317 |
  | **20 MHz** | CH32V407・V467、X305・X315 |
  | **24 MHz** | CH32V002〜V007、M007、V003 |
  | **25 MHz** | CH32H415・H416・H417 |
  | **48 MHz** | CH32X033・X035 |

  低消費モードのHSIも別行です（CH32L103/M103とV203/V205は**1MHz**、CH32V00xは`HSI_LP=1`で30〜58kHz）。`F_LSI`もmin/typ/maxが揃い、**CH32V203は`applied for V203RBT6`だけ25/32/45kHz**で他の型番（25/39/60kHz）と違います——`evt_variants.csv`が`CH32V20x_D8`に割り当てる唯一の型番と一致します
- **発振器**（2026-08-21追加）: `F_HSI`/`F_LSI`と`ACC_HSI`/`ACC_LSI`（**確度**。`condition`列が温度範囲を持ち、範囲ごとに行が分かれます）、`F_HSE_ext`/`F_LSE_ext`（**外部クロックの許容範囲**。例: CH32L103は3〜25MHz、CH32M030は4〜25MHz、CH32V00xは3〜32MHz、CH32H41xは5〜32MHz）、`F_OSC_IN`/`F_XI`（水晶）、`DuCy_*`（デューティ比）
- **PLL**（同）: `F_PLL_IN`/`F_PLL_OUT`/`F_VCO`の上下限。例: CH32L103は入力3〜25MHz・出力18〜96MHz、CH32H41xは出力100〜600MHz
- **`f_ADC`**（同）: ADCのクロック上限。**familyで大きく違い、しかも電源電圧に依存します。** 記号だけ小文字始まりなのは原典の表記どおりです

  | family | ADCクロック上限 |
  |---|---|
  | CH32V003 | **6 / 12 / 24 MHz**（V_DD 2.8〜/3.2〜/4.5〜5.5V） |
  | CH32X033・X035 | **6 / 8 MHz**（V_DD < 3.2V / ≥ 3.2V） |
  | CH32V103・V203・V208・V303〜V317 | 14 MHz |
  | CH32M030 | 18 MHz |
  | CH32V407・V467 | 30 MHz |
  | CH32L103・M103・M007・V002・V004〜V007 | 48 MHz |
  | CH32V205 | 64 MHz（中英で食い違い。zh版は96 MHz → conflict） |
  | CH32H41x・X305・X315 | 80 MHz |

  `SYSCLK`を上げたときADCの分周を選び直す必要があり、その基準がこれです。**X035は6〜8MHzで、他familyより1桁近く厳しい**点に注意してください

上限が別の記号で書かれる行があります——`F_PCLK1`の`max`が`F_HCLK`のように。数値ではありませんが「PCLK1はHCLKを超えない」という事実そのものなので採っています。

表示テキストは英語版、最小/典型/最大/単位は両言語照合で一致すればconfirmedです。シリーズ列はdatasheet→products結合で展開しています（`;`区切り）。

発振器やADCの表は本体と別ページにあり（HSI/LSI/外部高速/外部低速/水晶/ADCで6種）、抽出器は**対象表を1つ見つけて打ち切らず全ページを走ります**。さらに**表はページを跨ぎ、続きページはヘッダ行を持ちません**（CH32V003のADCクロック上限の行はキャプションの次ページにしかない）。列数が同じなら直前の列並びを引き継いで読みます。この副作用で同じページにある他の`F_*`（`F_prog`＝flash書き込みクロック、`F_max(IO)out`＝IOの最大出力周波数）も入りますが、いずれも実在の周波数上限です。表の継承（記号セルが空の続き行）は多条件行には正しいものの、別パラメータが続くと記号を取り違えるので、**記号と単位と値の噛み合い**で弾いています（`F_*`にデューティ比の`%`が付く行など）。弾いた行は実行時に一覧で出ます。

電気特性章の残りのうち、絶対最大定格は `absolute_maximum_ratings.csv` に、消費電流・flash耐久（`t_RET`・`N_END`）・ウェイクアップ時間はこの表に入っています。まだ取れていない行は上の「取れていないもの」のとおりです（調査は docs/extraction-survey.ja.md）。

### `evt_examples.csv`

EVTに同梱される例題の一覧です。生成は`pipeline/build/build_evt_examples.py`。根拠は3つ——EVTの目録（`EVT/<name>_List_EN.txt`と中国語版。中国語版はGBK）の2版と、**展開済みEVTツリーの実体**です。

**confirmed は実体に在り、目録のどちらかにも載る行**です。目録2版は同じ作り手の写しなので、2版が一致しても実在の裏付けになりません（2026-11-13 の改版では、目録が実在しない `WUIGUI` や消えた `AIoCHub` を両版そろって載せていた）。reference は次の2種類で、どちらも文書側の事実です。

- **目録にしか無い行**（basis に `evt:tree` が無い）: 実体に無い例題名、目録の綴りゆれ（`SDRAM-16bit`／実体 `SDRAM_16bit`）、消えた例題。
- **実体にしか無い行**（basis が `evt:tree` だけ）: 目録のどの項目でも覆われない例題。例題の実体は `.wvproj` のあるディレクトリで、H417 のようにコア別（`V3F`/`V5F`）に分かれるときはその親を採ります。目録がグループの行だけ書いて中を書かないもの（CH32L103 の GPIO など）や、目録に無いグループ（USBHS など）がこれに入ります。説明と`source`は空です。

**目録が並べる項目でも、実体の下に `.wvproj` が1つも無いフォルダは例題として持ちません**（2026-11-18 から）——説明書・回路図・ライブラリのフォルダ（`WCH-GUI-FLASH/DOC`・`Udisk_Lib`・`DOC_SCH_PCB`・`Tool_Manual`）、別の場所を案内するテキストだけのフォルダ（`CherryUSB`・`DMA_MEM2PERIP`）、プロジェクトの中のフォルダ（PIOC の `Asm`）。実体が無い項目は名前（`DOC`・`*_Lib`）で決めます。綴りゆれの組は両方の行が残ります（機械的には同じ例題と決められない）。目録に無いグループは生成時にstderrへも報告します。説明は英語版のみを採用し、中国語版にしか説明が無い行は空にします。各 mirror の README の例題数は実体のある行だけを数えます。

## 確定の基準は「根拠の総合判断」

どの表でも、確度と根拠の列はデータの列のあとに並びます（`index/columns.csv` の `role` が `provenance`）。別ファイルに分けないのは、データとメタが構造的にずれないようにするためです。

| `*_confidence` | 判定 |
|---|---|
| `confirmed` | 独立した根拠が2つ以上一致、**または人が内容を確認して根拠を記録した** |
| `reference` | 根拠が1つだけで裏取りも矛盾もない。参考値 |
| `conflict` | 根拠同士が矛盾。**人の判断が要る** |
| （空） | 値が空なので確度も無い（理由は `index/columns.csv` のその列の `empty`） |

**`conflict`は行に付きますが、どの列が争点かは`basis`の`!`が言います。** `flash_geometry.csv`のCH32V103行にある`!evt-comment(fast_program_bytes=256)`は、食い違っているのが`fast_program_bytes`**だけ**だという意味で、同じ行の他の列は争点ではありません。`conflict`をfail-closedで落とすconsumerは、行ごと捨てる前に`!`を読んでください。

**確定は自動化に限りません。** 使い捨てスクリプトで該当箇所を提示させ、人が両言語を突き合わせて確認できたら確定とし、根拠を`curated/`に記録します。core・ISAはこの方式です（`curated/series-facts.json`、2026-08-18確認）。

## 根拠の種類（basis表記）

| basis | 中身 | 扱い |
|---|---|---|
| `products:zh/en`・`ordering:zh/en` | 比較表・ordering表。zhが原典、enは翻訳 | 通常の根拠 |
| `pin-table` | pin定義表のlead数・GPIO数（candidates/から） | **soft**: 一致すれば確定を押し上げ、不一致は`?pin-table`と記録するだけ（表抽出の行落ちがありうるため） |
| `package-pdf:zh/en` | PACKAGE.PDF（封装寸法図面）目次のbody size・pitch | 通常の根拠。`QFN48X7_A`のような変種suffixは基本名で引く |
| `rule:pn-letter` | 型番末尾2文字目=package種別（T=LQFP等、84+8件無例外） | 照合。矛盾はconflict（`!`表記） |
| `rule:pn-temp-grade` | 型番末尾数字=温度グレード（6=-40〜85℃、7=-40〜105℃。記載のある32件無例外） | temperatureの根拠・照合。比較表が最大値だけ載せる場合は`products:zh(max)`として照合に回る。末尾1・3は対象外 |
| `rule:package-name` | package名の数字=lead数 | pin_countの根拠・照合 |
| `rule:part-number-structure` | seriesは型番構造から決まる | seriesの根拠 |
| `manual:…` | 人が確認して記録した根拠（curated/） | 確定として扱う |
| `measured:…` | **他repoが実機で読んだ値**。文書パスと型番で引用する（`measured:ch32rv(docs/data-requests/measured/erased-read-2026-09-06.md, CH32V103R8T6)`） | 通常の根拠。ただし**WCH側のどの資料も値を言っていない場合だけ**使う。RMの原文をそのまま持つ列は空のままで、正規化済みの列だけを埋める |

**採用しなかった規則**: 型番の容量コード（8=64K等）。V30x/H41x系は比較表が最大構成を載せるため92件中24件で不一致になり、規則として成立しません。

## 吸収している表記差

単位語（`8-channel`↔`8路`）、全角記号、温度→数値2つ、容量→バイト数（脚注`(2)`除去含む）、packageセルへの寸法同居（`LQFP64M(10*10)`）、ワイルドカード列（`C6x6`）、略記型番の展開。**吸収しないと本物の差が埋もれます。**

## 既知の要確認事項

- **CH32V004F6U1のpackage**: zh `QFN20L` / en `QFN20`のconflictだったが、en版datasheetの改版で`QFN20L`に修正され、再生成で両言語4根拠一致のconfirmedへ自己解消（2026-08-19確認）
- **CH32V203CCT6**: V205DS0掲載の256K品。series=V203に数えているが設計はV205（青稞V3B）系の可能性。内核の個別記述未確認
- **CH32H415/H416のcore**: H417の記述（V5F+V3F双核）からの推定でreference

## 並び順と列順

再生成や途中挿入でdiffが局所に収まるよう、規則を固定しています。

- **行順**: 各表とも行の識別子の単純昇順。families=`family`、series=`series`、products=`(part_number, family, datasheet)`。productsのpart_numberだけでは一意保証がない（同じ型番が複数datasheetに載りうる）ため、識別子の組で並べます
- **列順**: 左から重要な値（識別子 → スペック → package詳細 → 出典）。次に`*_confidence`ブロック、`*_basis`ブロックを同じ順で並べます
- **pins系**: 行の識別子は（part_number, pin, pad）/（part_number, pad, signal, route）で、その昇順。出典の`table`・`datasheet`は確認用データとして確度と根拠の列のあと（メタ側）にあります

## 画像（現在は未使用）

生成READMEは画像を参照していません。データシートから図を切り出す仕組みは
用意しましたが（`pipeline/extract/images/extract_images.py` / `tools/check_images.py`）、切り出し
品質の調整が済んでいないため、生成物はミラーに置いていません。READMEはピン
配置図の代わりに、パッケージ→型番→データシートの対応表を出します。

切り出しで分かったこと（再開するときの前提）:

- 図の見出しはデータシートごとに置き方も表記も違う。上・下・内側・1行に横並びの4通り、表記は完全型番・伏字（`CH32V103Cx`）・温度グレード省略（`CH32V007K8U`）・スラッシュ連結（`CH32V303RxT6/CH32V303RCT7`）の4通り
- 90度回転した文字はPDF上の座標が実際の描画とずれるため、座標計算だけでは範囲が決まらない。描いた画像の縁を見て広げ直す必要がある
- 同じピン配置でも型番ごとに図が別々にあるため、ファイル名の代表型番と図中の型番が食い違いうる（82枚中6枚）
- CH32V407DS0のようにピン番号がフッタ罫線に重なる版がある

シリーズ構成図（`system_*.png`）は原典のデータシートには無く、WCHの製品ページ由来です。手作りが27シリーズ中10枚あり、17シリーズ分が欠けています。`tools/build_system_figures.py` でtables/から同等の情報をSVGとして生成できますが、見た目が別物になるため採用は保留しています。

## 生成

**正面玄関は `uv run pipeline/publish/regenerate.py --full`**——以下の全部を
依存順に構造化bundle入力で回し、検査まで進む（**約12分**。`--full`なしの`regenerate.py`は新経路
だけの速い再生成）。下の一覧は1表ずつ回すときのもの。**2026-09-10 に原本を直読みする
生成器は無くなった**ので、どれもそのまま呼べる（読み手は全部 bundle。原本を開くのは
bundle を作る側と図の描画だけ）。出力先は各ツールが `pipeline/common/paths.py` で決めます
（`--out <dir>` は試験用の上書き）。上から順に。

```sh
uv run pipeline/build/build_all.py --jobs 1               # .cache/candidates/（型番ごとの抽出候補。bundleから）
uv run pipeline/build/build_tables.py                    # catalog: families/series/products/packages/cores/documents  evidence: product_attributes/errata
uv run pipeline/extract/datasheet/extract_pin_tables.py                # pins/pin_functions（bundleから。数分かかる）
uv run pipeline/build/build_remap.py                     # remap_fields/remap_routes（candidates から）
uv run pipeline/extract/datasheet/build_operating_conditions.py  # operating_conditions（新経路・bundle入力。凍結ロジックの基礎行＋A11の行）
uv run pipeline/extract/datasheet/extract_absolute_maximum.py  # absolute_maximum_ratings（絶対最大定格表だけ。operating_conditions とは別の事実）
uv run pipeline/build/build_evt_examples.py              # evt_examples（EVTツリーと目録から）
uv run pipeline/build/build_clock.py                     # clock_configs/clock_prescalers/clock_sources/clock_symbols/clock_init（EVTから）
uv run pipeline/build/build_systick.py                   # systick（EVTのcore_riscv.hから）
uv run pipeline/build/build_pin_alternate.py             # pin_alternate（EVTのAFIO構造体とGPIOドライバから）
uv run pipeline/extract/rm/extract_memory.py         # memory_configs（RMの符号表とEVTのLink.ldをbundleから。数秒）
uv run pipeline/build/build_interrupts.py                # interrupts（EVTのIRQn_Type列挙とstartupのベクタ表から）
uv run pipeline/build/build_memory_map.py                # memory_map（EVTの*_BASEとLink.ldのORIGINから）
uv run pipeline/extract/datasheet/extract_features.py   # features（datasheetの機能説明章の節見出しをbundleから。数秒）
uv run pipeline/extract/rm/extract_timers.py         # timers（RMのTIMx_CNT見出しをbundleから。数秒）
uv run pipeline/extract/rm/extract_flash_geometry.py # flash_geometry（EVTのflash driver＋RMの闪存章をbundleから。数秒）
uv run pipeline/extract/rm/extract_opa_cmp_registers.py   # opa_cmp_registers（EVTヘッダ＋RMレジスタ表をbundleから。RM全読みで数分）
uv run pipeline/extract/rm/extract_clock_enables.py       # clock_enables（EVTのrcc.h＋RMレジスタ表をbundleから。RM全読みで数分）
uv run pipeline/extract/rm/extract_adc_triggers.py         # adc_triggers（EVT の ADC ヘッダと RM の EXTSEL/JEXTSEL の説明。register_fields の後に）
uv run pipeline/extract/rm/extract_dac_triggers.py         # dac_triggers（EVT の DAC ヘッダと RM の TSEL1/TSEL2 の説明。register_fields の後に）
uv run pipeline/extract/rm/extract_adc_dual_modes.py       # adc_dual_modes（EVT の ADC ヘッダと RM の DUALMOD の説明。register_fields の後に）
uv run pipeline/extract/rm/extract_exti_lines.py           # exti_lines（RM の EXTI 中断映射と EVT の *_exti.h。interrupts の後に）
uv run pipeline/extract/rm/extract_opa_cmp_selects.py      # opa_cmp_selects（RM の OPA/CMP の field の説明）
uv run pipeline/extract/rm/extract_timer_itr.py            # timer_itr（RM の TIMx/GTPM 内部触发连接。timers の後に）
uv run pipeline/extract/datasheet/extract_pvd_levels.py    # pvd_levels（datasheet の复位及电压监测の表）
uv run pipeline/extract/datasheet/extract_adc_internal.py  # adc_internal（datasheet両言語の散文と電気的特性表をbundleから。数秒）
uv run pipeline/extract/rm/extract_usbpd_plumbing.py      # usbpd_plumbing（clock_enablesの後。EVTヘッダ＋RMをbundleから）
uv run pipeline/extract/rm/extract_registers.py  # register_blocks/registers/register_fields ＋ index/register_layouts（EVTヘッダ＋RM全読みをbundleから。約16分。cacheは使わない——staleな--rm-cacheが正本を改版前の読みへ戻した実績あり）
uv run pipeline/extract/rm/extract_flash_program_method.py # flash_program_method（register_fieldsの後＝ctlr_bit_names。EVTのflash driver＋RMの闪存章をbundleから）
uv run pipeline/extract/rm/extract_dma_requests.py   # dma_requests（RM zh/en のDMA章の格子をbundleから。数秒）
uv run pipeline/build/build_eval_boards.py               # eval_boards（EVTのPUB/から）
uv run pipeline/build/build_feature_tags.py              # index/features（features + 比較表から。PDF不要）
uv run pipeline/build/build_capabilities.py              # index/capabilities（product_attributes から。PDF不要。manifest が入るので build_index より前）
uv run pipeline/build/build_conflicts.py                 # index/conflicts（catalog/・evidence/ の conflict を全部。PDF不要。同じく build_index より前）
uv run pipeline/build/build_sources.py                   # catalog/sources（読んだmirrorの版。**生成の一式の中で回す**）
uv run pipeline/build/build_evt_variants.py              # evt_variants（EVTのdevice headerから）
uv run pipeline/build/build_link_firmware.py             # link_firmware（WCHの配布物から）
uv run pipeline/extract/manual/extract_debug_data.py  # debug_data（EVTのdebug.cのdefine＋QingKeマニュアルのhartinfo表をbundleから。数秒）
uv run pipeline/extract/manual/extract_debug_wiring.py  # debug_wiring（WCH-Link manualの配線表＋両対応注記。新経路＝構造化bundle入力）
uv run pipeline/extract/rm/extract_option_bytes.py  # option_bytes + option_byte_fields（RMのoption bytes章。新経路＝構造化bundle入力）
uv run pipeline/build/build_device_ids.py                # device_id_addresses + device_ids（EVTのDBGMCU_GetCHIPIDとChipID List）
uv run pipeline/extract/rm/extract_esig.py      # esig（RMの電子署名の表を両版、bundleから。数秒）
uv run pipeline/build/build_index.py                     # **索引**: index/parts, pinout, routes, registers, register_map, dma, timers ＋manifest（秒）
uv run pipeline/build/build_readme.py                    # generated/readme/*.md（各 family の README）
uv run pipeline/extract/images/run_extract_images.py  # 各repoのimage/（凍結toolを原本hashゲート経由で。数分かかる）
uv run tools/check_images.py [--missing|--prune] # 画像の必要一覧と検査
uv run tools/check_tables.py                    # 全テーブルの参照結合・索引⊆証拠・manifest
uv run tools/check_counts.py                    # 比較表の周辺数 vs pinのinstance数
uv run tools/check_docs.py                      # 文書が書いている行数・穴の状態 vs 実際の表
node tools/check_viewer.js                      # pins.html の表示（script を DOM 無しで評価）
uv run pipeline/extract/scan_errata.py                     # エラッタ増分チェック（NEWで終了コード1）
uv run pipeline/build/build_tables.py --family CH32V006  # 1familyだけ
```
