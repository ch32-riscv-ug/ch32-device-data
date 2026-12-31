# Evidence (evidence/)

[日本語](README.ja.md)

**What the documents say**, copied row by row with its basis (`basis`) and confidence (`confidence`)
attached -- 15 tables, the material the index ([`index/`](../index/README.md)) is derived from. The facts published as they are live in `index/` itself ([docs/data-layout.ja.md](../docs/data-layout.ja.md) (Japanese)). Spelling is kept as in the original:
`pin_functions.signal` varies between `TX1` / `UTX` / `USART1_TX` exactly as the documents do, and `pad` keeps
decorations such as `PA0-WKUP`. When documents disagree, the value is not corrected; the row is marked `conflict` and both are kept.
The tables **to look things up in** (names normalised through the vocabulary, joined, split per part number) are in
[`index/`](../index/README.md), together with the key tables (families, series, parts).

**Per-table reliability (how solid each table is, and the known gaps) is in
[docs/table-reliability.ja.md](../docs/table-reliability.ja.md) (Japanese)**; terminology is in
[docs/glossary.ja.md](../docs/glossary.ja.md) (Japanese).

## Column kinds

| Kind | Examples | Rule |
|---|---|---|
| Document spelling / value | `signal`, `pad`, `parameter`, `request`, `define` | As is. Only the type is normalised (number, hex, unit) |
| **Assigned identifier** | `remap_fields.selector`, `operating_conditions.symbol`, `product_attributes.attribute`, `pins.kind`, `clock_symbols.role`, `opa_cmp_registers.unit` | A key the repository assigns to something the documents do not name. The document's spelling (`field`, `parameter`, `label_zh/en`, `type`) stays in the same row |
| Catalog key | `part_number`, `series`, `family`, `document` | Normalised names (for joins) |
| Provenance | `confidence` and `basis` after the data columns (per column for `products`) | On every row |

Columns derived through the vocabulary (`peripheral`, `role`, `port`, `gpio`, and `channels` counted from pins) are
**not** here; they are in the index.

**No evidence table is a contract.** Consumers read [`index/`](../index/README.md) only, which is the whole
public surface. Facts published as they are get written straight into `index/` and are not here (they are listed
in `pipeline/common/paths.py` `PUBLISHED` and in the index README).

## Each file

### `pins.csv` / `pin_functions.csv`

**Per ordering part number.** pins.csv has one row per (part_number, pin, pad): "which pad sits on lead N of this part number"; pin_functions.csv has one row per (part_number, pad, signal, route): "the functions this part number's pad has". The datasheet pin table shares one pinout among several part numbers (the caption declares the scope: `CH32V103x8x6`, `CH32V006（除F4U6以外）`, `TSSOP20(F8)`), but that resolution is done at generation time, and **rows join directly to products.csv on part_number**. The fact that a pinout was shared remains in the datasheet/table columns on the meta side (source).

#### Meaning of the `route` values (**"default" means two different things**)

`route` is **the datasheet pin-table column itself**. All 12 families have the same 4 columns (confirmed by measuring the column headings).

| `route` | Source column | Meaning | **Active right after power-on?** | Rows |
|---|---|---|---|---|
| `main` | 主功能（复位后）/ Main function (after reset) | What the pad is doing right after reset | **Yes** | 4,510 |
| `default` | 默认复用功能 / Default alternate function / 引脚功能 | The function that appears **once the pad is put in AF mode** without touching the remap register (left at 0) | **No** | 9,335 |
| `remap-N` | 重映射功能 | Write N to the AFIO remap field | No | 9,869 |
| `af-N` | The AF number is written alongside in the same column (`SDA(AF7)`) | Write N to that pad's AF number | No | 4,507 |
| `alias` | Parentheses in the pad-name cell (`LO1\n(PA0)`) | **Not a function.** The pad's **name as a GPIO**, given by the document as an alias | -- | 30 |
| empty | -- | The document gives no route number; needs checking | -- | 242 |

#### `alias` -- when the pad name carries a GPIO name in parentheses (CH32M007 / CH32M103)

For the gate-driver outputs of CH32M007 and CH32M103, the pad cell of the pin table is **two lines, `LO1` and `(PA0)`**.
The pad's name is `LO1`; the parentheses say that this lead is PA0 on the plain CH32V007 (its name as a GPIO).
CH32M030, conversely, writes the same kind of pad as `PB9` and puts `HO0` on the `default` function side
-- **the same physical thing is written in opposite directions by the documents**, so we lean to neither and keep each document's direction.

| Document notation | `pins.pad` | `pin_functions` rows |
|---|---|---|
| CH32M030: pad `PB9`, default alternate function `HO0/TIM1_CH1` | `PB9` | `(PB9, HO0, default)` `(PB9, TIM1_CH1, default)` |
| CH32M007: pad `LO1 (PA0)`, primary function `LO1` | `LO1` | `(LO1, LO1, main)` **`(LO1, PA0, alias)`** |

**How to read it**:
- "Which lead is PA0 on the M007?" → look up `port=A, gpio=0` in the index `index/pinout.csv` (`port`/`gpio` are also filled from alias). Following the evidence alone: `signal=PA0, route=alias` in `pin_functions` → `pad` → `pin` in `pins`
- "Which lead is LO1 on the M007?" → `pad=LO1` in `pins`
- **Do not mix `alias` rows into function lists** (the index `index/pinout` does not list them as functions; the generated README shows
  `LO1 (PA0)` next to the pad name). The documents do not say whether it can be used as a GPIO output as PA0,
  so this table does not say so either
- `tools/check_tables.py` checks that the signal of an alias row is a GPIO name, that the pad is not a GPIO name,
  and that there is one per pad

**`default` does not mean "works without configuration".** It means "reachable without writing remap". Right after reset the GPIO is a floating input, and **the alternate function does not appear until the GPIO mode is set to alternate function**. The same holds for AF-style families: the reset value 0 of `GPIOx_AFLR` selecting AF0 and setting the GPIO mode to alternate function are separate settings.

Concretely, **UART has not a single `main` row** (TX/RX are all `default`/`remap-N`/`af-N`). Powering on alone does not bring up a UART. What appears under `main` is only `SWDIO`/`SWCLK`/`BOOT0`/`BOOT1` and the reset functions of dedicated pads (`NRST`, `OSC_IN`/`OSC_OUT`, `XI`/`XO`, Ethernet `MDI*`, USB3.0 `SS*`).

#### **Which column things go in is not consistent across families**

The same SWD is in the 主功能 (primary function) column in one datasheet and in the 既定代替功能 (default alternate function) column in another.

```
Written in the primary-function column:            CH32L103 / CH32V103 / CH32V20x / CH32V307
Written in the default-alternate-function column:  CH32H417 / CH32M030 / CH32V003 / CH32V006 / CH32V205 / CH32X035 / CH32X315
Appears in both:                                   CH32V407
```

CH32L103 writes PA13's primary function as `SWDIO`; CH32X035 writes PC18's primary function as `PC18` (GPIO) and its default alternate function as `DIO` (= SWDIO). **Physically, SWD is alive at reset on every family** (which is why a debugger connects out of the box). The column difference is a difference in how the documents are written.

**So when looking up "is it alive at reset", do not look at `main` alone.** Looking up `main` only drops the SWD of 7 families. This is why `pipeline/build/build_readme.py` looks at both `main` and `default`.

Because the policy is that `route` preserves the document's column (spelling and provenance are the evidence, so they are not changed), absorbing this variation is the reader's job.

Notation differences absorbed by cross-checking both language editions: shifted table numbers (X315: zh `表2-1-1` = en `Table 2-1`; matched by the series name in the caption), column-heading spelling (`QFN48×7`, `QFN28(6)`; zh `LQFP64M` = en image `LQFP64`, paired by elimination within the table), one column standing for several packages (`LQFP48/QFN48X7` is registered per component).

**Rows where the pin table and the RM remap grid disagree** are marked `conflict` **with the value as in the pin table**, and the basis lists the grid's value as `!rm-remap-grid(route=remap-2)` (joined with `;` when the grid places the pad at several values). It is the index `index/pinout.csv` that adopts the grid's value. No rows of this kind exist at present.
**The CH32V103 datasheet does not write the suffix as the value**: it writes `_1` on every remapped function whatever the value (`TIM3_CH1_1` on both PB4 and PC6, `TIM2_CH3_1` on PB10; RM table 10-12 has PB4=2 and PC6=3, and table 10-11 places PB10 at values 2 and 3 and keeps CH3 on PA2 at value 1; on hardware, value 1 puts no PWM on PB10. F-27). The pin table only says "remapped", so this is not a disagreement and the rows are not `conflict`. The route column keeps the pin table's spelling, and the basis lists **every value the grid places**, without `!`, as `rm-remap-grid(route=remap-2;remap-3)` (`default;remap-1` when a default pad is also used at another value). `index/pinout.csv` expands this into one row per value; rows whose value the pin table did not write are `reference` (`build_candidate.REMAP_SUFFIX_NOT_VALUE`).

### `product_attributes.csv`

Holds **all attributes of the comparison table in long form** (except flash/sram/pin count/GPIO/temperature/package, which are already promoted to columns). Because the two language editions use different label words (`定时器`↔`Timer`), **rows are matched by LCS over the sequence of normalised values** -- the translation preserves the table's row order, so the same values in the same order are the same row. Matched rows whose values differ become conflict (e.g. the OPA count of CH32H417WEU6 is zh=1 / en=2, a genuine disagreement). The original labels are kept in `label_zh`/`label_en`.

**`order` is the document's row order.** The comparison table groups related rows together, so sorting by attribute name alphabetically makes it harder to read. The file is ordered this way too.

**`label` is the heading for display.** Following the same convention as `value`, it holds what the English edition says if it says anything, otherwise a translation of the Chinese (the originals stay in `label_zh`/`label_en`). **This is the only column with no Chinese mixed in**, so use it for display.

**`group` is the upper tier of the heading.** The heading column of the comparison table is two-tiered, and `label` holds the whole thing joined (`Communication interfaces CAN`). It is kept separately so that the upper tier can be stripped when only the lower tier is needed (for display). `group` is always a prefix of `label`.

Whether to strip is the reader's decision. Two guidelines: do not strip when stripping would give the same name as another row (`ADC/TKey Unit` and `HSADC Unit`), and do not strip when only an ordinary English word would remain (`Unit`, `Voltage`). If it contains an abbreviation or a number (`CAN`, `Basic (16-bit)`), it names something by itself and can be stripped. The `attribute` column (join key) is **built from the whole joined heading**, so stripping causes no collisions. When a heading level ends in a line-end hyphen (`General-` / `purpose timer`) the levels are joined without a space (`pipeline/common/wrap_rules.py`; `attribute` slugs identically either way).

### Rows where several pads share the same lead number

**`(part_number, pin)` is not a primary key.** One lead can carry two pads, and the datasheet writes this by **merging the number cell vertically across two rows** (`CH32L103F8U6` does not use merging and writes `17` twice, saying the same thing another way). There are 96 such places, with 4 meanings.

| Form | Count | Meaning |
|---|---|---|
| `gpio` + `gpio` | 65 | **IO pair shorted inside the chip.** `PA11` and `PA13` on the same lead |
| `gpio` + `other` | 15 | A function pad and an IO sharing a lead, such as `BOOT0` and `PB9` |
| `power` + `power` | 12 | A reference voltage folded into a supply in a small package (`VREF-` and `VSSA`) |
| `power` ×3 | 2 | `VS1`/`VS2`/`VS3` -- the same supply node |
| `gpio` ×3 | 2 | 8-pin parts. Three IOs on one lead |

**Being an internal connection is not held in a separate column or notation.** The matching number is the fact itself, so looking up `(part_number, pin)` returns the partner. Adding a notation such as `PA13 (PA11)` would split the same fact into two places that could disagree, and would get in the way of searching.

**"Both must not be outputs at the same time" has no column either.** It follows from there being two or more `kind=gpio` rows on the same `pin` -- the datasheet note says so:

> the PC10 and PC17 pins are short-joined inside the chip, and **both IOs are prohibited from being configured as output functions** (CH32X035DS0 note 4)

Shared power pads (`VS1`/`VS2`/`VS3`, `VREF-` and `VSSA`) are naturally used simultaneously, so `kind` separates the two cases by itself.

The reading can be checked elsewhere in the documents. Note 8 of CH32L103 **names 4 pairs** for `F8U6` -- `PB1`/`PB10`, `PB6`/`PB13`, `PA12`/`PA14`, `PA11`/`PA13` -- matching the 4 pairs recovered from the merged cells. That `VREF-` and `VSSA` of CH32V407 fall on the same lead is independently backed by `V_REF- is equal to V_SS` in the electrical characteristics table.

#### Leads the datasheet marks as not connected (`kind=nc`)

A lead that carries nothing still has a number, and the pin table prints a row for it: the same document family spells that row's pad cell four ways -- `NC`, `NC.`, `未使用`, `Unused` -- with the type and function cells empty. Those rows are kept, with the pad spelled `NC` and `kind=nc` (the same normalisation as numbering the exposed pad `EP`), and no `pin_functions` rows: 8 leads on 5 part numbers (CH32V203RBT6 47/48, CH32V205VCT6 and CH32V303/307/317VCT6 73).

**They are kept because the count is a check.** `index/packages.pin_count` says an LQFP100 has leads 1..100 and nothing else, which is the one invariant on the pin tables that does not come from the pin tables -- `tools/check_tables.py` (`pin_numbering`) measures the reading against it. Dropping the NC rows did not merely lose them: with the pad cell unrecognised, lead 47 of CH32V203RBT6 inherited the pad name above it and **became `VDD_2`**, a pad the LQFP64M table does not put there at all (worklist F-49).

### `timers.csv`

A machine-readable table of **"how many bits is this timer's counter"**. The comparison table only has **sentences** such as `Timer General-purpose TIM4 (32-bit)` at series granularity, and the spelling varies between `ADTM`/`GPTM`/`高级定时器`. If consumers hand-write the list of 32-bit timers, a mistake there silently skews period calculations.

The source is **the RM register headings**. The heading states the kind and the target timers, and the field table right below it states the width.

```
14.4.10 高级定时器的计数器（TIMx_CNT）（x=1/8）      [15:0] CNT[15:0]  → advanced 16bit
15.4.11 通用定时器的计数器（TIMx_CNT）（x=9/10/11/12） [31:0] CNT[31:0]  → 32bit
```

Channel counts (`channels`, `complementary`) are not in this table; the index's [`index/timers.csv`](../index/README.md) holds them as a derivation counted from the functions on pins. `update_vector` is taken from `interrupts.csv`. Advanced timers split their vectors into 4 (`BRK`/`UP`/`TRG_COM`/`CC`), so **the update interrupt `TIMn_UP` is selected by name**.

**Some widths vary by variant.** TIM5 of CH32V20x is one; the RM note says

> 注：32位的TIM5_CNT仅适用于型号为CH32F20x_D8W、CH32V20x_D8、CH32V20x_D8W系列的产品，其他系列芯片的TIM5_CNT为16位。

The named macros go in `condition` (held the same way as in `interrupts.csv`) and `confidence` is `reference`. **When another family sharing the same RM does not have that variant, it becomes `conflict`** -- CH32V307 shares its RM with CH32V20x but has none of the variants in the note, so it cannot be declared 32-bit.

### `flash_geometry.csv`

**The premises for a low-level flash API.** `products.csv` only holds the capacity; the erase unit and programming granularity differ per family.

| Column | Meaning |
|---|---|
| `page_erase_bytes` | Unit of standard page erase (1K/2K/4K) |
| `fast_erase_bytes` | Unit of fast page erase (64B/128B/256B). V407/X315/H417 **have no per-page fast erase**, only block erase (empty) |
| `fast_program_bytes` | Unit of fast page programming |
| `block_erase_bytes` | Unit of fast block erase (32K; 64K on V205) |
| `flash_mode_bit` | The flash mode bit that switches the erase sizes (`REGISTER.FIELD[bit]`); today only CH32H417's `FLASH_CFGR0.DBMODE[28]`. `page_erase_bytes`/`block_erase_bytes` hold its 0 (single) values |
| `page_erase_bytes_dual` / `block_erase_bytes_dual` | Standard page / fast block erase units with the bit set (dual flash mode; 8K / 64K on H417). Taken as the larger size in the driver's @brief (`4KB or 8KB`) and kept only when the RM register table names the same size for DBMODE=1 (`When DBMODE=1, perform a sector (8KB)`), cited in `basis` as `rm-dbmode(...)`. ch32rv 0010: a PER meant as 4 KiB erased 8 KiB on a DBMODE=1 H417QEU6 |
| `program_word` | Whether `FLASH_ProgramWord`/`ProgramHalfWord` exist in the driver. **Empty = fast page only** (L103/M030/V006/V205/X035) |
| `erased_read_word` / `erased_read_half` / `erased_read_byte_even` / `erased_read_byte_odd` | What a read returns after an erase, **exactly as the RM writes it**. Two systems: `0xFFFFFFFF`-style (the RM writes `字读- 0xFF`, so the column holds `0xFF`) and `0xe339e339`. Only the `0xe339e339` families state all four widths; the others state the word only and the remaining three columns stay **empty** -- the RM does not say them, so they are not derived |
| `blank_check_word` | **The 32-bit value to compare a word read against** -- normally the value WCH's own EVT IAP sample compares `*(uint32_t*)FLASH_Base` against to decide whether an application is programmed. A separate source from the RM, so a separate column; this is where the word width becomes explicit for the `0xFF` families. CH32V103 long had no blank check in its IAP sample and cited a third-party measurement; the October 2026 EVT release added one (`UART_USB_IAP`), so every family now takes it from the EVT (the measurement stays in `note`) |
| `zero_wait_note` | Relation between `flash_bytes` (zero-wait region) and total capacity. Families where it moves with option bytes point to `memory_configs.csv`; total capacity points to `code_flash_bytes` in `product_attributes` |
| `note` | Says when the RM states no erased read value, and cites another repository's measurement when one exists (flash mode dependence moved to `flash_mode_bit` and `*_dual` on 2026-10-21) |

**Which column to compare against: `blank_check_word`.** It is always the full 32-bit result of a word read, for every family. The `erased_read_*` columns are kept **as the RM prints them**, and the RM's width is not uniform -- the `0xe339e339` families print all four widths, while the `0xFF` families print `字读- 0xFF`, an 8-bit spelling of a word read. Comparing `erased_read_word` across families therefore compares different widths; `blank_check_word` does not.

The sources are two: **the `@brief` of the EVT flash driver** (`page size 4KB`, `1page = 256Byte`) and **the body text of the RM 闪存 (flash) chapter** (`标准页（1K字节）`, `快速编程按页（128字节）`); they are cross-checked to decide confidence. **There is actually one disagreement** -- the CH32V103 driver writes `ProgramPage_Fast ... 256Byte`, but the RM says `快速编程按页（128字节）`, the erase side of the same driver is also 128B, and the argument condition of `ROM_ERASE` is `StartAddr%128 == 0`. Judged to be a copying error in the EVT comment; the value is 128, marked `conflict`, with both readings kept in `basis`.

The erased-read columns come from the same RM chapter -- the `注：` that follows both the standard and the fast page erase procedure -- and are taken **from the Chinese edition**; the English wording varies five ways and one of them mistranslates `word` as `byte` for a 32-bit value. CH32M030 is the one family whose Chinese RM does not carry the note, so its word comes from the English edition and `basis` says `rm-en(...)`. CH32V003 and CH32V103 say nothing in either edition: their `erased_read_*` columns stay empty and `note` records that. Their `blank_check_word` still has a value -- both from the EVT IAP sample (CH32V103's sample arrived with the October 2026 EVT release; before that its value was a measurement ch32rv reported on a CH32V103R8T6, cited as `measured:ch32rv(...)`, which now stays in `note` as independent corroboration). `blank_check_word` is read from the EVT IAP sample, and `basis` cites the file and line.

### `flash_program_method.csv`

**The order, not the granularity.** `flash_geometry.csv` holds the erase unit and the programming granularity, but not **which control bit to set in which order** -- so a consumer had to find that out on hardware, family by family. It cost real time: programming a CH32X035 with the PgStart sequence does nothing at all (erase is common to every family, so the part looks "erased but unwritable").

| Column | Meaning |
|---|---|
| `program_method` | The fast-page programming procedure, named by the control bits the RM names. Two systems: `fast page, <N>-bit buffer writes (FTPG + BUFRST/BUFLOAD, then STRT)` and `fast page, direct writes (FTPG, then PG_STRT)` |
| `program_buffer_load_bits` | **How wide one buffer load is**, for the buffered system: `32`, `64` or `128`. Empty for the direct-writes families, which have no buffer |
| `program_commit` | What actually starts the write -- `STRT (bit6)` or `PG_STRT (bit21)` |
| `erase_method` | The fast erase procedure. Families with no per-page fast erase (V407/X315/H417) say so and give the block-erase bit instead |
| `ctlr_bit_names` | The `FLASH_CTLR` field names **as `register_fields.csv` spells them** for that family -- the RM says `FTPG`/`BUFRST` where the EVT header says `PAGE_PG`/`BUF_RST`, so a consumer joining the two tables needs the second spelling |
| `undocumented_note` | A step the driver performs that the RM never mentions |

The sources are the RM's numbered procedure (`4）设置FLASH_CTLR寄存器的FTPG位…`, Chinese edition first) and the EVT driver (`FLASH_ProgramPage_Fast`, and whether `FLASH_BufLoad`/`FLASH_BufReset` exist -- the buffered families keep the buffer loading in those separate functions, so the presence of the functions is what marks the system).

**The buffer width is not the same for every buffered family.** It is `32` for V003/V006/V205/X035/L103, **`64` for CH32M030** and **`128` for CH32V103**, and loading in a smaller unit than the family's width silently corrupts the page -- there is no error. ch32rv hit exactly this on CH32V103 over DMI: word-at-a-time loads into a 128-bit buffer produced garbage, which is why that family is programmed with standard half-word writes plus the undocumented commit below instead. The RM's numbered procedure does not state the width, so the source is the driver's `FLASH_BufLoad` signature -- one `uint32_t Data` argument per 32 bits (`FLASH_BufLoad(Address, Data0)` = 32, `(Address, Data0, Data1)` = 64, `(Address, Data0..Data3)` = 128) -- and `basis` says `evt-bufload(<N>bit)`.

**One disagreement, and it is the RM's.** The CH32H417 RM writes step 8 of fast page programming as "set FTPG to start fast page programming", but `FTPG` is the enable bit it already set in step 4; the driver uses `CR_PG_STRT` and `register_fields.csv` has `PG_STRT` at bit 21, as on every other family of that system. **The columns therefore hold the driver's reading** (`fast page, direct writes (PAGE_PG, then PG_STRT)`) and the RM's wording is kept in `basis` as `!rm:program_method(...)` -- the same treatment as `fast_program_bytes` on CH32V103, where the judgement went the other way and the RM's value is the one in the column. **The RM's own register table sides with the driver** -- R32_FLASH_CTLR gives bit 21 `PGSTRT` as `Start. Set to 1 to start a page programming`, bit 16 `FTPG` as the enable, and bit 17 as Reserved with no FTER. With the table and the driver agreeing and only the procedure text dissenting, the row is `confirmed` (decided 2026-10-21, ch32rv 0010): `basis` cites `rm-register(...)` and keeps `!rm:program_method(...)`. A family whose table cannot be checked the same way stays `conflict`.

**Two families need a step the RM does not document.** CH32V103 and CH32M030 drivers write `0x40022034` after every erase and program, with the address XORed by `0x1000` (V103) or `0x100` (M030). ch32rv reports that on CH32V103 neither erase nor program has any effect without it; CH32M030 was not on their bench, so its note is a warning rather than a measurement.

### `opa_cmp_registers.csv`

**The premises for comparator/OPA classes.** The base is in `memory_map.csv` and the input pads in `index/pinout.csv`, so what was missing is **the field layout** -- enable, input select, output, gain.

**A field whose position was measured takes the measured position** (`curated/register-fields-measured.json`). V205 `CMP_CTLR` `HYS1_H`/`HYS2_H` are bits 29/30 in the header and 19/29 in the RM figure (30 reserved); the ch32rv core wrote and read them back on a CH32V205RCT6 and only bits 19 and 29 kept their value (2026-11-19). `bits`/`mask` hold the measured position, the header's stays in basis as `!evt(...)(bits=...)`, and the row stays conflict because the documents still disagree.

**The block placement differs per family, and that is why this table is needed.**

| family | Placement |
|---|---|
| X035 / L103 / V006 | OPA block. `CTLR1` is OPA, `CTLR2` is CMP (same block) |
| M030 | `CMP_CTLR`/`CMP_STATR` inside the OPA block (sharing it with QII/ISP) |
| V205 / H417 | `OPA_CFGR1`/`CMP_CTLR`... all spelled out by name in the OPA block |
| V30x / V407 | The OPA block is a single `CR` |
| V003 | OPA is **bits 16-18 of `EXTEN_CTR`** (no block of its own) |

The `unit` column says **whether the register belongs to the OPA or the CMP**. The RM heading only says `OPA控制寄存器 2（OPA_CTLR2）` (it names the block only), so it is decided by majority vote over the field descriptions ("CMP3正端输入通道选择" versus "OPA2正向输入端选择"). For families where the RM writes no field at all for that block (`CR` of V30x/V407, H417), everything except `CMP_*` recognisable by name is taken as OPA.

The source is the EVT header structures (layout) and bit defines (`OPA_CTLR2_EN1 ((uint32_t)0x00000001)`), **cross-checked against the RM register tables**. Where bit positions agree it is confirmed (200 of 293 rows). **There are 5 disagreements**, with both readings kept in `basis` (F-44/F-45) -- CH32X035's `OPA_CTLR2_CMP_LOCK` is written as `0x2000` (bit13, the same as `PSEL3`) but the RM has bit31; **writing with the header's value breaks the CMP3 positive-input selection**. L103's `ITRIMN`/`ITRIMP` are 5 bits in the header and 6 bits in the RM; V205's `HYS1_H`/`HYS2_H` are bits 29/30 in the header and bits 19/29 in the RM.

`purpose` is assigned mechanically from the spelling of the field name (`EN`→enable, `PSEL`→positive input select, ...). Fields that do not declare one are empty. Enumerated values of multi-bit fields (`BKIN_CFG_0`/`_1`) are not fields and are not listed. Families without OPA/CMP bit defines (V20x, V103, X315) have no rows.

### `clock_enables.csv`

**family × peripheral → which bit of which RCC register.** What consumers used to hand-write per family as defines such as `CH32_RCC_APB1_TIM4`, completed for every peripheral.

The source is the EVT `ch32*_rcc.h` -- the constants passed to `RCC_<bus>PeriphClockCmd()` are the per-peripheral bits, and **the bus name states the register** (`RCC_AHBPeriph_USBPD`→`RCC->AHBPCENR`). The bus names differ per family (AHB/APB1/APB2, HB/PB1/PB2, HB/HB1/HB2). That `RCC_<bus>PeriphClockCmd` writes to `RCC-><bus>PCENR` was verified in the rcc.c of 8 families, with no exceptions.

Cross-checked against the RM register tables (`USBPDEN` in `RCC_HBPCENR`): **364 of 395 rows confirmed, 0 conflict**. The 31 reference rows are those whose RM field name did not match the EVT spelling (`ETH_MAC_Rx` etc.), not bit errors. GPIO is spelled `GPIOA` in EVT and `IOPAEN` in the RM, so it is looked up under an alias.

**rcc.h also keeps constants for peripherals the family does not have** (copied from another family's header): V20x `RCC_AHBPeriph_RNG`, `FSMC`, `SDIO`, `USBHS`, `DAC`, and V103 `FSMC`, `SDIO`, APB1 `USB` (CH32F103's USBD), `CAN1`, `CAN2`, `CEC` -- 11 rows. The shared RMs (`CH32FV2x_V3xRM`, `CH32xRM`) do not say which family a *PCENR bit applies to, so they agreed with the EVT and the rows were confirmed; the RM's RNG chapter says it applies to CH32F20x, CH32V30x and CH32V31x. A machine cannot tell these apart, so a person's judgement lives in `curated/clock-enables-absent.json` and those rows are dropped (2026-10-21, requested by ArduinoCore-CH32RV; generation stops if an entry leaves rcc.h or its block appears in the device header). Peripherals with no block in the device header that do exist -- H417 `BKP` (its own RM documents `BKPEN`), H417/V205 `PIOC` and V103 `USBFS` (the EVT has examples and a dedicated header) -- are kept. **V208's Ethernet clock is rightly absent here**: it is enabled through `EXTEN->EXTEN_CTR` `EXTEN_ETH_10M_EN` (bit 2), not RCC (EVT `ETH/NetLib/eth_driver.c`).

### `opa_cmp_selects.csv`

For each value of an OPA/CMP selector field, what it connects (a pad or an internal connection). Generated by `pipeline/extract/rm/extract_opa_cmp_selects.py`. Only the reference manual's field description gives the pad per value (`MODE1 ... 1: output via PA7; 0: output via PB1`), and **the datasheet pin table's numbering (`OPA_OUT1`/`OPA_OUT2`) does not match the value on some families** (V407 MODE1: 0 is PB1, 1 is PA7). `target` is a pad or an English token (`OPAn_OUT`, `DAC_OUT`, `PGA`, `OFF`, `GND`, `VREF`). Some editions leave out the `;` separators (L103 zh), so each value's description runs to the next value code, and some write a different number of digits than the field width (H417 en writes the 1-bit MODE2 as `00:`/`01:`). Confirmed when both editions name the same target. **H417 OPA2/OPA3 MODE is reversed between the zh and en editions** (zh: 0 = PE7/PA0, en: 0 = PB1/PA4), and **the silicon follows the zh edition**: the ch32rv core drove the OPA on a CH32H417QEU6 and read the output candidates by ADC (`curated/opa-cmp-selects-measured.json`, `measured:opa-drive(...)` in basis). The rows stay conflict because the documents still disagree.

### `timer_itr.csv`

Internal triggers between timers: which timer's TRGO drives a slave timer's ITR0 to ITR3 (`TIMx_SMCFGR.TS`). Generated by `pipeline/extract/rm/extract_timer_itr.py`. The manual's "TIMx internal trigger connection" / "GTPM internal trigger connection" tables are read in both editions; confirmed when they name the same master. The English edition leaves some of these tables without a caption or gives them another table's caption, so tables are picked by their header row ("Slave timer" and ITR columns), and a continuation on the next page is joined. A master written `TIM2_TRGO` becomes `TIM2`; several (`TIM8/USB/ETH`) are joined by `;`; empty, `0` and `-` cells mean nothing is connected and give no row. Families sharing a manual (V20x/V307) keep only the timers they have (`evidence/timers.csv`).

### `exti_lines.csv`

For each EXTI line, what drives it (a `GPIO` pin, `PVD`, `RTC_ALARM`, `AWU`, `<peripheral>_WAKEUP`) and the interrupt vector it raises. Generated by `pipeline/extract/rm/extract_exti_lines.py`. The reference manual's "EXTI interrupt mapping" table (zh and en) is checked against the EVT `*_exti.h` (`EXTI_Line16 ... Connected to the PVD Output`): confirmed when they name the same source, reference when only one does, conflict when they differ. **On a disagreement the source that has an interrupt vector in the family is kept** (V205 line 21 is LPTIM in the English manual and USBHS in EVT and the Chinese manual; V205 has no LPTIM). The manual can describe a line differently per variant (CH32FV2x_V3xRM line 20 is "USBHS wakeup (applied for CH32V30x_D8C ...) / USBFS wakeup (other product numbers)", line 21 exists only on V20x D8/D8W); the family's variant macros (`evt_variants`) then go in `condition` (empty when every variant applies). The EVT header does not split by variant, so it backs whichever variant row names the same source and does not dissent from the others. Two sources written with a slash (V30x line 18 "USBD/USBFSOTG") are joined with `;`. `vector` and `irq` come from `index/interrupts.csv` (pin lines use the shared `EXTI9_5`-style vectors). The conflicts include V407 lines 18 and 20 (the manual has 18 = USBHS1 and 20 = USBHS2, EVT's `ch32v4x7_exti.h` the reverse; the vector names in the manual, startup file and header follow the manual, and **so does the silicon**: the ch32rv core enabled only one vector per line and it was called (`curated/exti-lines-measured.json`, `measured:selfexti(...)` in basis); the rows stay conflict because the documents still disagree), X035 line 28 (manual "USB", EVT USBFS) and X315 line 20 (the English manual says RTC wakeup).

### `pvd_levels.csv`

The threshold of each PVD (voltage monitor) level. One row per datasheet, `PLS` value and direction (`rising`/`falling`). Generated by `pipeline/extract/datasheet/extract_pvd_levels.py`. The datasheet table "Reset and voltage monitor" is joined with its continuation fragments on later pages through `logical_id` and read as cells; `V_PVD` in `operating_conditions` reads page text under the frozen rules and drops the levels that continue on the next page (L103 has 5 of 8, CH32V007DS0 none). The same series can appear in two datasheets (V203 in CH32V203DS0 and in CH32V205DS0, which lists the V203 parts on the V205 die), so a part picks its row through `datasheet` in `index/parts.csv`. Confirmed when the zh and en editions agree. CH32V004DS0 and CH32M030DS0 have no level table (only the power-on/power-down thresholds), so they have no rows.

### `adc_dual_modes.csv`

ADC dual mode: the mode (ADC1 and ADC2 simultaneous or interleaved) that each value of `DUALMOD[3:0]` in `ADC_CTLR1` (`[19:16]`; set in ADC1, reserved in ADC2) selects. Generated by `pipeline/extract/rm/extract_adc_dual_modes.py` (added on 2026-11-19 at the ch32rv core's request). `mode` gives the meaning as English tokens joined by `+` in the manual's order (`0001` is `regular_simultaneous+injected_simultaneous`). The EVT ADC header's `ADC_Mode_*` is checked against the manual's field description: confirmed when they agree. The manual's description often runs onto the next page (on H417 values up to 0100 are on the earlier page), so `register_fields.extract` joins the continuation row at the head of the next page's table. Rows cover the families whose device header has the DUALMOD field (H417, V103, V20x, V307, V407, X315). The ADC headers of L103, V205 and others also list `ADC_Mode_*`, but those families have no DUALMOD (one ADC), so they have no rows. Dual mode needs a part with two ADCs.

### `dac_triggers.csv`

The external triggers that start a DAC conversion: what each value of `TSEL1` (channel 1, `[5:3]`) and `TSEL2` (channel 2, `[21:19]`) in `DAC_CTLR` selects (a timer TRGO, an EXTI line, or software). It applies when `TENx` is 1. Generated by `pipeline/extract/rm/extract_dac_triggers.py` (added on 2026-11-19 at the ch32rv core's request). The columns are the same as `adc_triggers`: `group` is `dac`, and `remap_field` and `remap_value` are always empty (no remap bit switches a DAC trigger). The EVT DAC header's `DAC_Trigger_*` (the mask is at the channel-1 position and includes `TEN1`; the value is the mask divided by the `TSEL1` position from `register_fields`; `DAC_Trigger_None` clears TEN and gives no row) is checked against the reference manual's field description (`000: TIM6 TRGO event; ...`): confirmed when they agree. The SPL shifts the define by 16 for channel 2, so `TSEL2` rows name the same define. Rows cover the families whose EVT has a DAC header: H417, V307 and V407 (capabilities also lists a DAC). The V103 manual (CH32xRM) and device header describe DAC registers, but the datasheet lists no DAC and EVT has no DAC driver, so V103 has no rows. Not every part has every master timer, so join `timers` when working from a part.

### `adc_triggers.csv`

The external triggers that start an ADC conversion: what each value of `EXTSEL` (regular channels) and `JEXTSEL` (injected channels) in `ADC_CTLR2` selects (a timer event, an EXTI line, an external pad, or software). It differs per family, and M030 uses 4 bits (`[19:16]`, `[14:11]`) in a different order. Generated by `pipeline/extract/rm/extract_adc_triggers.py`. The EVT ADC header's `ADC_ExternalTrigConv_*` / `ADC_ExternalTrigInjecConv_*` (the value is the mask divided by the field position from `register_fields`) is checked against the reference manual's field description (`000: CC1 event of timer 1; ...`): confirmed when they agree, conflict when the manual names a different event, reference when the manual's description does not give the value.

**An external trigger with two alternatives in one value** (`Ext_IT11_TIM8_TRGO` = EXTI11 or TIM8 TRGO, `Ext_PD3_PC2` = PD3 or PC2) is chosen by an AFIO remap bit (`AFIO_PCFR1.ADC1_ETRGREG_REMAP` and so on). Where the family's header has that bit, there is **one row per bit and value** (`remap_field`, `remap_value`; 0 is the first alternative, as the manual's "0: ... connected to PD3; 1: ... connected to PC2" says) and `trigger` holds just one event. Families with separate bits for ADC1 and ADC2 get rows for each bit.

**Header defines not taken as they are**: the V20x/V30x headers list STM32 ADC3 names (`T4_CC3`, `T8_CC2`, `T5_TRGO`, ...) at the same values, and V205 lists defines for a separate selector that splits value 6 into EXTI15/OPA/TKEY (`Ext_IT15_OPA` = 0, `TKEY` = 0x01000000). When a value has two or more defines, only the one the manual agrees with is taken, and a define with bits outside the field is not read. The current conflicts are V103 regular and injected value 6 (the header says EXTI11/TIM8_TRGO and EXTI15/TIM8_CC4, the manual only EXTI11 and EXTI15; V103 has no TIM8) and V205 injected value 6 (the English manual writes only EXTI15).

### `adc_internal.csv`

**The premises for a `temperatureRead()`-style API.** **Which ADC channel** the temperature sensor and the internal reference voltage are on differs per family, and some families have no temperature sensor (V003/V006/X035/X315 have a `vrefint` row only). **A family whose documents state no internal reference voltage still gets a `vrefint` row**, with empty values, `confidence=missing` and `basis=searched(<documents>)` (CH32M030 today), so "not in the documents" is distinguishable from "not extracted".

| Column | Meaning |
|---|---|
| `source` | `temperature_sensor` / `vrefint` / `vdd_half` |
| `channel` | ADC_IN number |
| `sample_time` / `sample_time_unit` | Sample time needed when reading. **The unit differs per family** (`us` or `adc_cycles` = number of ADC clock cycles), so both are kept without normalising. `sample_clock_mhz` is the condition when the unit is `us`. Where the table prints two values (V006 `3 240`, V003 `3 500`, V103 `0.107 17.1`), the second -- the largest, the recommended slow sampling -- is kept |
| `v25_mv` (min/max) | Temperature sensor output at 25℃ |
| `avg_slope_uv_c` (min/max) | Average slope (negative temperature coefficient. The datasheet uses mV/℃; here uV/℃) |
| `vrefint_mv` (min/max) | Internal reference voltage |
| `temp_range_c` / `temp_error_c` | Measurement range and error |
| `enable_register` / `enable_field` / `enable_bit` | The bit that must be set before the channel reads anything, from the RM's ADC field table: the field whose description starts "(temperature sensor and) internal voltage (V_REFINT) channel enable" -- `CTLR2.TSVREFE` bit 23 on most families (temperature sensor and VREFINT together), `CTLR2.VREFE` on X315 (VREFINT only). **Empty = the RM's ADC registers have no such bit** (X035/V003/V006: `CTLR2[31:23]` is Reserved in both editions). Added 2026-10-01 (R-35) |
| `enable_confidence` | The enable bit's own confidence: `confirmed` when both RM editions name the same field and bit, `reference` when only one could be read (V103: the English edition's CTLR2 table is not read). `basis` gains `rm-enable(<RM>:<lang>)` |

A `vrefint_mv` that is empty while `vrefint_mv_min`/`_max` are filled means the datasheet table has only the min and max columns (CH32V103).

**Calibrate before enabling the channel.** The RM of V20x/V30x and H417 notes under `ADC_CTLR1.BUFEN` (both editions): setting `TSVREFE` (or `TKENABLE`) turns the input buffer on and it cannot be turned off, so the ADC calibration (`RSTCAL`/`CAL`) must run before `TSVREFE` is set, with the buffer off. The L103 RM has the same `BUFEN`/`PGA` fields but not the note. Not a column: it is an ordering rule, not a value.

**No factory calibration value for the internal reference voltage is stated** in any datasheet or reference manual of the 12 families (searched 2026-10-01), so this table has no calibration-address column.

The sources are the datasheet prose ("温度传感器在内部被连接到IN16输入通道上") and the electrical characteristics tables (`温度传感器特性`, `内置参考电压`). The English edition has the same tables, so matching numbers give confirmed. **For V003 and X035 the datasheet does not give the channel number; the RM ADC chapter does** (`连接ADC_IN8通道` / `ADC_IN15`), so those are taken from the RM and noted in `basis`.

**conflict is the zh/en disagreement itself.** The Avg_Slope maximum of CH32V20x/V307 is zh 4.8 / en 4.7 mV/℃.

### `usbpd_plumbing.csv`

**The premises for extending PD to series other than X035.** What was missing was **the RCC enable bit** (the USBPD row of `clock_enables.csv`) and **the location of the PHY configuration bits**; the latter sits in a different place per family.

| family | PHY configuration bits |
|---|---|
| X035 | `USBPD_PHY_V33`(bit8) / `USBPD_IN_HVT`(bit9) in `AFIO->CTLR` |
| L103 / V205 | `USBPD_IN_HVT`(bit9) in `AFIO->CR` |
| X315 | `USBPDHVT`(bit0) / `USBPDRISE`(bit2:1) in `AFIO->CR` |
| H417 | `USBPD_CC_HVT`(bit20) in `AFIO->PCFR1` |
| M030 | `USBPD0/1_CC_REF` / `CC_HVT` / `LVE_T` in `EXTEN->EXTEN_CTLR0` (two PDs) |

**Only PD fields** are listed. The `UDP_*`/`UDM_*` (USB D+/D- pad control) in X035's `AFIO_CTLR` and M030's `EXTEN_CTLR1` are USB plumbing, not PD, so they are not included. One row is one PHY field; the RCC-side columns repeat on every row. The source is the EVT headers (the define name states the register, or, where it does not, the preceding banner "Bit definition for EXTEN_CTLR0 register"), with bit positions cross-checked against the RM register tables.

### `register_blocks.csv` / `registers.csv` / `register_fields.csv`

**The mechanically collectable part of the register map** (consumer's R-20; 2026-08-25). The source is the EVT device
headers (`ch32*.h`), the only machine-readable source covering all 12 families, with bit positions cross-checked
against the reference manual (zh) register tables. Following the convention that **EVT is referenced, not duplicated**,
the header definitions are not copied verbatim; only the facts decomposed into structure (block → type → register → field) are kept.

| Table | One row | What it tells |
|---|---|---|
| `register_blocks` | family × block (`USART1`), 679 rows | Type (`USART`), base address, layout key. From `#define USART1 ((USART_TypeDef *) USART1_BASE)`. **Blocks where the address of at least one register matches the RM zh edition's absolute address table are confirmed (562)**. One block (`UHSIF` of H417) has no type structure in the device header; its layout is empty |
| `registers` | family × type × register, 5,353 rows | Offset within the structure, width (8/16/32/64), array count. Nested structures (CAN's `sTxMailBox[0].TXMIR`) are flattened to offsets from the parent. Registers overlapping in a union (`CNT` and `CNT_32` of H417 TIM) are two rows at the same offset. `rm_address_check` is the check against the RM absolute address table (`ok:N` = number of matching instances, `mismatch:N`); `rm_reset` is the reset value from that table (may contain `x`, as in `0x0000xx83`) |
| `register_fields` | family × register × bit define, 33,320 rows (field 24,602, value 8,718) | Bit position (`hi:lo`), mask, kind (`field`, or a `value` within a field), EVT's one-line description, RM access/reset. **`define` is the EVT spelling as is** (`RCC_APB2PCENR_USART1EN`); `field` is a readable name with the type and register prefix dropped. 7,611 of the 24,602 fields match the RM bit position; 70 are conflict. A field measured on silicon (`curated/register-fields-measured.json`) carries the measured `bits`/`mask`, and each document that says otherwise stays in basis with `!` |
**`rm_access` and its own confidence** (added 2026-10-01). `rm_access` is the Chinese RM's access cell, spelled as printed. Every RM defines its terms on its first pages: `RO` read-only (changed by hardware), `RZ` read clears to 0, `WO` write-only, `WA` write-only in Safe mode, `WZ` write-only and auto-clears, `RW`, `RWA` readable and writable in Safe mode, `RW1` write 1 valid, `RW0` write 0 valid, `RW1Z` write 1 to clear. **16 fields print a term the manual does not define** (`W1` 7, `W0` 4, `RWO` 4, `R0` 1 -- mostly `0`/`O` swaps; e.g. L103 `FWAKE_FLAG` prints `RWO` while its description says "write 0 to clear"); they are kept as printed and pinned by name in `check_tables.KNOWN_ACCESS_MISPRINTS`. `rm_access_confidence`/`rm_access_basis` cross-check the term against the English RM: `confirmed` both editions agree (6,940), `conflict` they differ (24; `rm_access_basis` gives `!<RM>:en(=X)` and the row is listed in `index/conflicts.csv` with `field=rm_access`), `reference` the English field could not be read (721). The row's own `confidence`/`basis` still describe the bit position only. English access cells often carry stray description glyphs (`RW t`, `1 0 RW0 o a`); a cell counts only when it holds exactly one defined-or-misprinted term.

The derived **layout key** (family × type → hash of the structure's shape; families with the same key can share the same register definitions) is in the index's [`index/register_layouts.csv`](../index/README.md). The lookup that joins register × field and attaches absolute addresses is also in the index (`index/registers.csv`, `index/register_map.csv`).

**How to read it**:
- **Absolute address** = `register_blocks.base_address` + `registers.offset` (join on `type` within the same family).
  For `USART1->STATR`: blocks(USART1)=0x40013800 + registers(USART, STATR)=0x000
- **`register_fields.register` is the spelling of the header banner** (`Bit definition for RCC_APB2PCENR register`),
  the same form as the RM register tables (`RCC_APB2PCENR`). The mapping to a structure member is in the `member` column
  (`RCC.APB2PCENR`), **attached only where one can be**. Banners containing an instance number (`DMA_CNTR7` →
  `DMA_Channel.CNTR`) get one, but CAN mailboxes/filters (`CAN_TXMI0R`, `CAN_F30R2`) and
  define groups without a structure (H417's `SERDES_*`/`TKEY_*`, M030's `UART_*`/`CMP_*`) have an empty `member` (843 rows). **Rows are not dropped when it is empty**
  -- the bit position and mask are as the header says
- **`kind=value` is a value within a field.** `RCC_PLLMULL_3` is a value of `PLLMULL`. `of_field` is the parent, `value` is its value
  (`mask >> lo`). Counting only `kind=field` gives the number of fields. **A value that sets every bit of its field**
  (`…_FULLREMAP` = 0b11, `RCC_HPRE_DIV512` = 15) is read as a value too -- its mask equals the parent's, so only when
  a narrower value of the same parent exists. Names ending in bare digits (`MODE0_1`) follow the bit-number convention and are excluded
- **A `field` with empty `bits`** is one whose mask is not contiguous (a few). Look at the mask
- **D-5 (type versions) is `index/register_layouts.layout`.** A breakdown such as "I2C has 4 types" comes out of grouping by
  `layout` per `type`. The key is a hash, so **it carries no meaning; it only says same or different**.
  It changes if even one definition on the header side changes (an edition bump can change it for the same silicon)
- **Cross-checking against the RM covers only names whose spelling matched.** The `x`/`y` in the RM's `GPIOx_CFGLR`, `IDRy` are compared with the digits dropped.
  Matched and same bit position → `confirmed`; different → `conflict` (`!rm:<manual>(bits=hi:lo)` in `basis`);
  no same name in the RM → `reference`. **`reference` is not an error; it is awaiting corroboration**, and `value` rows are outside the check,
  so they are always `reference`
- `conflict` is a genuine disagreement (e.g. CH32V003's `GPIO_LCKR.LCKK` is EVT bit8 / RM bit16;
  `ADC_RDATAR.DATA` is EVT 32bit / RM 16bit). No side is favoured
- **Corroboration of absolute addresses**: of the 8,369 rows in the tables at the start of each RM zh chapter (`R32_PWR_CTLR | 0x40007000 | description | reset value`),
  **5,110 rows match EVT block base + offset, 4 rows mismatch** (the 4 conflicts in `registers` =
  H417 CAN2's `FMCFGR`/`FSCFGR`/`FAFIFOR`/`FWR`, which are +4 in the RM. CAN1 matches). The remaining 2,937 rows are names that
  cannot be tied to a header structure (`BMC_*`, `ESIG_*`, `PFIC_*`, V20x's `CAN1_TTCNT`, etc.: types outside the device header,
  or registers not in the header). Registers the RM writes under a 32-bit name such as `R32_USBPD_STATUS` are
  checked against the 32-bit member EVT overlays in a union (`USBPD_STATUS`@0x08), not the 8-bit `STATUS`@0x09

**Not held**: the RM field descriptions (Chinese; too many rows, so not included. Obtainable with `extract_registers.py`).
D-7 (DMA channel → peripheral) is `dma_requests.csv`.

### `dma_requests.csv`

**Which peripheral's request connects to which DMA channel** (consumer's R-20 D-7). Not in the EVT headers;
only the "DMAx各通道外设映射表" (DMAx per-channel peripheral mapping table) in the DMA chapter of the reference manual has this information. The zh and en editions are read separately and matched on
(family, variant, dma, channel, request); agreement of both editions gives `confirmed`, one edition only gives `reference`.
All 650 rows are confirmed (~~73 reference rows for CH32V407~~ -- its English RM arrived on 2026-09-04, so both editions now agree).
**Spelling is as in the documents** (`request`: the zh edition's spelling, keeping the `*` of `TIM1_UP*` and X315's `_0`/`_1`; where the en edition spells it differently, `request_en`). The reading of the marks (`remap`) and the vocabulary-normalised `peripheral` are in the index's [`index/dma.csv`](../index/README.md).

| Column | Meaning |
|---|---|
| `variant` | Groups with a different DMA configuration within the same RM (CH32V20x/V30x). EVT macro names (`CH32V20x_D6` etc., `|`-separated). Empty otherwise |
| `dma` / `channel` | `DMA1`/`DMA2` and the 1-based channel number. **Empty for H417** (see below) |
| `request_id` | **H417 only.** DMAMUX request input number (1 to 123; the value written to `CHANNELx_MUX` is the number minus 1). Channels are not fixed; this request can be assigned to any channel |
| `request` / `request_en` | Document spelling. The `*` mark (V205/V20x/V30x: requests whose route is selected by `EXTEN_CTLR1`; the same request appears on both DMA1 and DMA2) is sometimes given only by the zh edition, in which case `request_en` holds the en spelling. X315's `_0`/`_1` are the default/remap side selected by `EXTEN_CTR` |
| `note` | Footnote marks (V006's `（1）（2）` = the TIM3 assignment differs between CH32M007 and V006/V007), notes on typos in the documents (V407's `13C`, H417's `I3X_RX`: spelling kept, "as printed") |

**How to read it**:
- "Which channel is USART1_TX on?" → look up `request=USART1_TX` (or peripheral=USART1) in the index `index/dma.csv`. When looking it up in this table, note that `request` may carry a mark. One request can appear on several channels (V205's `*`-marked ones, X315's `_0`/`_1`)
- Where one cell lists several requests (`TIM1_CH4` and `TIM1_TRIG`), the rows are split. The document's implication that **several requests on the same channel = cannot be used simultaneously** stands as is
- For CH32V20x/V30x, filter by `variant`. V20x_D6 is 1 DMA, 8ch; V20x_D8/D8W is 1 DMA, 8ch; V30x_D8/D8C is DMA1 7ch + DMA2 11ch
- H417 uses DMAMUX, and this table is its "request number table". Assignment to channels is done at run time by writing to `DMAMUX`

The tables come in 5 shapes (a one-page grid / continued on the next page without headings / channel 8 onwards in a separate table / 2 DMAs + `*` marks + cells
spanning pages / DMAMUX number table), all read with one reading method. A request wrapped inside a cell (`USART2_T`⏎`X_1`) is joined into one name, and one whose wrap is **cut by the page break** (`USART1_T` on the last row of one page, `X_0` on the first row of the uncaptioned continuation) is joined too, by writing the continuation's fragment back onto the row above. The reading rules and the documents' quirks are written
at the top of `pipeline/extract/rm/extract_dma_requests.py` (the bundle-reading extractor that
replaced the frozen `tools/build_dma_requests.py` on 2026-09-09 after a byte-identical run).
**A table starting at `Channel 8` is not the start of a new DMA but the continuation of the grid before it** -- CH32V407RM places table titles below the tables, so `Figure 11-3 DMA2 ...` followed DMA1's ch8-13 table and eight rows (ADC1 ch12, ADC2 ch13, USART9/10, I3C, ARGB) were read as DMA2 (fixed 2026-10-27; the header has DMA1 up to ch13 and DMA2 up to ch11; ArduinoCore-CH32RV ran ADC1 on DMA1 ch12 on hardware). `check_tables` checks that each (DMA, channel) exists as `DMAx_ChannelN` in the header.

### `pin_functions.csv` is **per pinout**, not a per-part-number function list

The datasheet pin table says so (`CH32V20x_30xDS0` states it right before the table):

> 注意，下表中的引脚功能描述针对的是**所有功能，不涉及具体型号产品**。不同型号之间外设资源有差异

Part numbers sharing the same pinout read the same pad rows, so `pin_functions.csv` (and `index/pinout.csv`) is **the union of the functions that silicon can provide**. CH32V303CBT6 has only 3 USARTs, but the pin table lists up to `UART8_TX`. **Which part number actually has what is counted per part number by the comparison table** (`product_attributes.csv`). Individual exceptions are named by footnotes (note 17: "CH32V303CBT6和CH32V303RBT6芯片均不支持TIM8").

If a consumer builds per-part-number function lists, **combine the two**. `tools/check_counts.py` cross-checks them and reports the counts:

```
pairs cross-checked 391  agree 352  more on the pin side (superset from a shared pinout) 30  fewer on the pin side 9
  - counted by the comparison table but on no pin at all: 0 pairs
```

"More on the pin side" is the shared-pinout share; "fewer on the pin side" are instances not brought out on that package (`CMP2`, `LPTIM1`, whose inputs may be internal only). **That "on no pin at all" is 0** is the guarantee that every peripheral the comparison table counts can be looked up from pins.

**`CH32V006K8U6` reads the `CH32V006K8U7` column.** It is the one catalogued part the datasheet's
comparison and ordering tables never print (worklist F-76), yet its pins are stated: the pin-definition
table is captioned `CH32V006 pin definitions (except CH32V006F4U6)`, which scopes it to the whole
series minus one named part, and the QFN32 per-package column simply happens to be headed by the
105C grade. Where a heading is written without the grade digit (`CH32V006E8R`) both grades already
read it; this is the same situation with the heading spelt in full. `resolve()` takes that column
only when exactly one heading's own part number has this part's package and the caption does not
exclude it -- the rows it produces are byte-identical to `CH32V006K8U7`'s.

### `remap_fields.csv` / `remap_routes.csv`

Definitions of the AFIO route selectors and the value → route mapping. A `remap-N` in pin_functions.csv is resolved by following remap_routes (selector × value → signal/pad) → remap_fields (which bits of which register). The source is candidates/ (a join of EVT headers + RM register tables + RM remap grid + datasheet pin tables), and **`confidence` says whether two documents agree**: `confirmed` where the datasheet's pin table and the reference manual both state the route (4,354 rows), `reference` where only one does (483). The manual may state it as a grid or inside a register-field description; which of the two does not change the count, because disagreement here is between documents rather than between a manual's editions -- no route in the corpus is stated differently by a manual's Chinese and English editions. Rows whose value was taken from the grid against the pin table stay `reference`: the pin table puts the signal on that pad but does not say that value (`CH32V103`'s TIM3 writes `_1` on both PB4 and PC6, and the manual places them at 2 and 3). `remap_fields.csv` deliberately carries no per-row confidence: its row is a composite whose columns have different provenance -- `bits`/`register`/`field` are the union of the EVT header and the manual (a register only one names is a gap in the other, not a conflict), `valid_values` is a lower bound drawn from six sources, and `reset_value` comes from the manual alone. One confidence for the row would read as "two documents agree" about the lower bound too. What is pinned instead is the `bits` a consumer writes: if the header and the manual give the same register different bits, the row becomes `conflict` with the manual's reading in `basis` as `!rm-register-table(bits=...)`. Across the corpus that happens **0 times** (27 cases are the manual spelling a register differently and 16 are the manual completing bits the header lacks; both are handled). One row is `conflict`: where the RM's remap grid and the datasheet's pin table give the same pad a different selector value, the pin table's value is kept and the grid's is written into `basis` as `!rm-remap-grid(value=N)`, the same `!<source>(<column>=<value>)` DSL every other table uses. Today that is `CH32M030`'s `ADC_ETR`: the manual's Table 6-15 puts `ADC_ETRGIN_RM=0` (default) on PB6 and `=1` on PA14, while the pin table has PA14 as the default and PB6 as `ADC_ETR_1`. Both editions of each document agree with themselves, so this is a disagreement between documents, not between translations. `index/conflicts.csv` carries it with the grid's value in `alternative`. The H41x/X315 line uses AF numbers rather than remap and is out of scope (held by `af-N` in pin_functions).

Three columns need care when reading.

**The `:xx` tag names the manual editions that stated the route.** It used to be a hardcoded `:en` on every row even though both editions are read, so routes only the Chinese edition states claimed `en` (503 description-derived routes, and 29 grid-derived routes are English-only). Rows with no manual source carry no tag.

**`bits` holds a register name per bit** -- `PCFR1:2;PCFR2:19;PCFR2:20`, listing `<register>:<bit>` separated by `;` from the LSB of the value upwards. Most selectors fit in one register, but on CH32L103 / CH32M103 / CH32V20x / CH32V30x / CH32V4x7 **selectors straddle PCFR1 and PCFR2**. Writing PCFR1 alone selects a different route without any error, so this is the qualification that keeps the upper half from being dropped. The `register` column summarises the same thing as `PCFR1|PCFR2`.

**`signal` is the original spelling as is**; the same role is written `USART1_TX` / `UART_TX` / `TX1` / `UTX` depending on the document. The vocabulary-normalised `peripheral`/`role` are in the index's [`index/routes.csv`](../index/README.md) (rows where no rule applies have both empty there).

**`UART` and `USART` are folded into one.** WCH's naming wavers even within one series: CH32V307's pin table says `UART5_TX` while the AFIO field is `USART5_REMAP`, and CH32M030's pin table says `UART_TX` while the field is `UART1_REMAP`. Without folding, a signal cannot find its own selector (in practice USART5 to 8 of CH32V303/V307/V317 were lost wholesale). The EVT headers of all 12 families were checked and **no family has AFIO fields for both UARTn and USARTn**, so they never denote different peripherals on the same silicon. The index's `peripheral` column becomes the normalised `USART5`, but the `field` column of `remap_fields.csv` and the `selector` id (assigned identifier) keep the original spelling (`UART1_REMAP` / `afio-uart1-remap`).

**Rows with `value=0` are the default route.** They expand the `default` column of the datasheet pin table as value 0, with `basis` `candidates(datasheet-pin-table-default:en)`. Since they sit in the same table as the post-remap routes, there is no need to go back to pin_functions.csv to find the default position.

**`valid_values` is a lower bound.** It is the union of three documents -- the values the RM remap grid lists, the values the datasheet pin table shows as actually having a route, and the values the EVT header enumerates as constants. The grid writes "don't care" digits as `x`, so it can overshoot (CH32X035's `USART4_RM=1xx` expands to 4 values); conversely, values no document mentions are dropped. **A value that is not enumerated is not necessarily unusable**, but every enumerated value is attested by some document. Every route appearing in `remap_routes.csv` is included here.

What `tools/check_tables.py` checks reading the tables alone: `bits` is in `register:bit` form, has no duplicates, and agrees with the `register` column; `valid_values` fits within the width of `bits`; `reset_value` is among `valid_values`; **every `remap_routes.value` is among `remap_fields.valid_values`**.

### `pin_conditions.csv`

Where a signal's pad depends on **which peripherals are enabled**, not on an AFIO remap field.

`index/pinout.csv` lists two `default` pads for the same signal in 34 (series, signal) pairs
across 6 series -- `SDIO_D0` on both `PC8` and `PB14`, `I2S3_MCK` on both `PC7` and `PA8`.
Neither is a remap you select by writing `AFIO->PCFR1`: the reference manual prints a grid whose
columns are RCC clock-enable bits and a few register bits outside AFIO, and the pad follows
whichever column holds. This table is that grid, one row per `(series, signal, condition, pad)`.

**How to read a condition.** `condition` is the manual's own conjunction, `&`-separated, each
term `NAME=0` or `NAME=1` (`SDIOEN=1&ETHMACEN=1`). A row applies when every term holds, and
**the row with the most terms wins** -- `SDIOEN=1&ETHMACEN=1` is contained in `SDIOEN=1`, so when
both hold the pad is the one the longer condition names. The grid states the other side too, so
the choice is decidable inside this table without going back to the manual.

**Only signals whose pad moves are listed.** A grid also lines up the signals whose pad is the
same in every column (8 of the 10 SDIO lines); that says the pad does not move, which
`pinout.csv` already says. For a signal not listed here, read the pad from `pinout.csv` as usual.

**Terms are not all AFIO-free.** CH32V407's DVP and SDIO grids mix an AFIO selector with the
enable bits (`DVPEN=1&DVP_RM=0` next to `DVPEN=1&USBHS1EN=1&RB_UD_RST_SIE=0` and `DVP_RM=1`).
Those AFIO-only columns also appear in `remap_routes.csv`; they are repeated here because the
interaction -- which of the two wins when both are set -- is what `remap_routes.csv` cannot say.

**An empty `pad` means the document says the signal is unavailable under that condition**
(`SPI3_NSS` under `SPI3EN=1&ETHMACEN=1`, printed as `Invaild` in the English manual). It never
means the cell could not be read: unreadable cells produce no row.

**Every row is backed by that series' pin table.** A reference manual covers a whole family, so
its grid would otherwise claim SDIO and DVP for CH32V203/V208, which have neither. A signal is
published for a series only when `pin_functions.csv` carries every pad the grid names for it --
all of them or none, so a listed signal always keeps at least two conditions to choose between.

**The datasheet says the same thing in prose, and is read as a second source.** Its notes run
`the default mapping of SDIO_D0 and SDIO_D1 is automatically changed to PB14 and PB15`, with the
bits in the first half of the same sentence (`bit[14]ETHMACEN=1 and bit[10]SDIOEN=1`; `CH32V407DS0`'s
English edition writes `bit [14] (ETHMACEN) and bit [10] (SDIOEN) ... are both set to 1`). A note
is added to `basis` as `ds:<lang>(...)` only when the signal, the pad **and the set of condition
terms** all match -- the order of the terms differs between documents, so they are compared as
sets. Three notes (`I2S3_SD`, `I2S3_MCK`, `SPI3_MOSI`) state the condition as prose rather than
bits ("if 10M Ethernet and I2S3 are used at the same time") and so corroborate nothing.

**`errata` names the lot-number qualification, when there is one.** Only the datasheet says that
the automatic change applies to some lots and not others, and `errata.csv` already holds those
ranges in one normalised spelling, so this column carries that row's `id` rather than repeating
the range. Which errata row is decided the same way `scan_errata` decides it -- the errata's
`match` regex against `<mirror-relative path> <note>` -- and then narrowed to errata rows whose
`series` names this row's series. A row with a note but no `errata` `id` has no lot qualification:
the document states none. `CH32V407DS0`'s notes give no lot range, and `CH32V317` has its own pin table
(Table 3-2) with its own notes, which state the automatic change with no lot range either -- only
the notes belonging to the `CH32V303/305/307` pin table (Table 3-1) and to the model-agnostic
alternate-function table (Table 3-4, prefaced "not specific to any model") carry one.

### `clock_configs.csv` / `clock_prescalers.csv` / `clock_sources.csv` / `clock_symbols.csv` / `clock_init.csv` / `evt_variants.csv`

The clock configurations EVT provides in `system_ch32*.c`. One function = one configuration, and the body is nothing but a sequence of register writes, so the oscillator, the frequency of each clock domain, bus dividers, PLL settings, flash latency and registers outside RCC are read out of it (`pipeline/build/extract_clock_tree.py` → `pipeline/build/build_clock.py`). **No PDF and no compiler are needed; it is read statically.**

Four columns need care when reading.

**`domains` lists `name=Hz` separated by `;`** -- `SYSCLK=400000000;CoreCLK[V5F]=400000000;CoreCLK[V3F]=100000000`. Most families have only `SYSCLK`, but **CH32V407 has SYSCLK and HCLK separate**, **CH32X315 has the three tiers SYSCLK/CoreCLK/HCLK**, and **CH32H417 is dual-core, so CoreCLK is per core**. A single-tier model `SYSCLK = HCLK` cannot represent these 3 families. Configurations whose name does not state a frequency (`SetSysClockToHSE` = tied directly to the crystal) are left **empty**, because the crystal frequency is a board attribute, not a chip attribute.

**`SYSCLK=` is always the real SYSCLK.** The N in the EVT's `SetSysClockToN` is **HCLK (after HPRE)**, so a configuration whose HPRE is not 1 is written `SYSCLK=N*hpre;HCLK=N` -- CH32M030's `SetSysClockTo72_HSI` takes the fixed HSI x18 = 144 MHz PLL through HPRE/2, giving `SYSCLK=144000000;HCLK=72000000`; X035's 8-24 MHz divide the 48 MHz HSI and V003/V006's 8 MHz is 24 MHz /3 (until 2026-10-22 these read `SYSCLK=72000000`, and ArduinoCore-CH32RV ran an M030 at 144 MHz and it stopped).

**`condition` is a compile-time branch.** CH32V307's 144MHz writes `RCC_PLLMULL18` under `#ifdef CH32V30x_D8` and `RCC_PLLMULL18_EXTEN` under `#else`. **One function, two facts**, so the rows are split per branch and `condition` says which.

**`outside_rcc` is the registers touched outside RCC.** CH32L103/V103/V205/V20x/V30x touch `EXTEN` when running the PLL from HSI (`EXTEN->EXTEN_CTR |= EXTEN_PLL_HSI_PRE`). **Only CH32V205 calls this register `CTLR0`.** It cannot be built under a "just look at RCC" model.

**`evt_copies` is "how many copies write this configuration".** EVT distributes `system_ch32*.c` per example, and **the copies are not identical** (CH32H417 has 12 kinds among 390). `162/168` is the mainstream, `4/168` is dedicated to specific examples. All are listed without discarding, leaving the judgement to the consumer.

Watch `ppre1`. CH32V20x/V30x have `ppre1=2` at every HSI-derived frequency, so **`PCLK1 = HCLK/2`**. Writing USART(BRR), I2C(FREQ/CKCFGR) or SPI(BR) under the assumption `PCLK1 = F_CPU` breaks the moment the PLL is used.

**`fpre` is the V3F-side (HCLK) prescaler of CH32H417/X315.** H417's 400M configuration has `fpre=4`, giving V3F 100M (matching `CoreCLK[V3F]` in `domains`). **`SYMBOL=0` in `pll`** means the configuration clears that field alone and writes no value to it -- CH32H417 clears `RCC_SYSPLL_SEL` to put the PLL on SYSPLL and opens it with `RCC_SYSPLL_GATE` (V407 has the gate too). The older families' pattern of clearing several fields together and then writing values is not read as `=0` (2026-10-21, requested by ArduinoCore-CH32RV; H417's multiplier `RCC_PLLMUL16` had been missed because it is not spelled `PLLMULL`).

A row with an empty `flash_latency` means **that configuration does not write latency**. The range written also differs among the families that write it: V003 0 to 1, V006/V103/L103/X035 0 to 2, M030 0 to 3, V205 0 to 4.

**`flash_sck_div` is not wait cycles but the flash clock divider.** The FLASH_ACTLR of CH32X315 and CH32H417 has no `LATENCY[n:0]`; `SCK_CFG[1:0]` selects **how HCLK is divided**. Since the symbol name is `FLASH_ACTLR_LATENCY_HCLK_DIV4`, putting it in `flash_latency` would be read as "4 waits"; the units differ, so the column was split (`check_tables.py` rejects rows that have both). **CH32X315 is HCLK/1, /2, /4, /8; CH32H417 is HCLK/2.** Raising to 240MHz with the default left as is fails, so this is a fact that cannot be left out.

**CH32V407 has the same "flash access clock = HCLK/n" in a different place** -- `SCKMOD[1:0]` of `FLASH_CTLR` (RM: `00` = HCLK, `01` = /2, `10` = /4): 1 at 120MHz, 2 at 240/350/400MHz, 4 at 480MHz, in `flash_sck_div`. Before changing SCKMOD it writes the keys (`0x45670123`, `0xCDEF89AB`) to `FLASH->KEYR` and `MODEKEYR` twice each, and afterwards `FLASH->CTLR |= 0x00008080`. These are literal writes with no symbol, so **the `flash_writes` column keeps them in order** (CH32X315 does the same in `SystemInit`, steps 10-15 of `clock_init`). V407's `pll` also carries CFGR2's `RCC_SYSPLLSRC_PLL` and `RCC_SYSPLLDIVn` (DIV2 at 120MHz, DIV1 otherwise) -- 2026-10-27, requested by ArduinoCore-CH32RV; the underscore-less spelling had been missed.

**CH32X315 drives the system clock from the USBHS/USBSS PLL** -- `pll` carries, in the EVT's write order, CFGR2's source and reference (`RCC_USBHSPLLSRCC_HSI`, `RCC_USBHSPLLREFSEL_20MHz`), CFGR0's `RCC_PLLSRC_USBHSPLL_480M` and `RCC_PLLDIV2`, and `RCC_PLLGATE=0` before the switch (480M/625M use `RCC_PLLSRC_HS` plus `RCC_PLLHS_SRC_*`). `RCC_USBHSPLLON` (start) and `RCC_USBHSPLLRDY` (ready) are not settings, so they stay out of `pll` and appear in `clock_symbols` with their role (as `RCC_PLLON` does elsewhere). Whether a `SYMBOL=0` field is written is decided by overlapping bits, not by name -- H417's 480M clears `RCC_SYSPLL_SEL` and then writes `RCC_SYSPLL_USBHS` into the same field, so it is not `=0` (until 2026-10-27 it was wrongly shown as `RCC_SYSPLL_SEL=0`).

**X315's CPU runs on CoreCLK (after HPRE); HCLK is the bus divided further by FPRE** (RM clock tree p.15: the HPRE output goes "to Core/memory", then FPRE /1, /2 gives HCLK). **The documents disagree on SysTick's clock** -- the figure takes "/8 to Core System timer" from the core side before FPRE, while the STK register table (p.84) gives STCLK as "1: HCLK, 0: HCLK/8". The two are equal where CoreCLK = HCLK.

**V407's CPU runs on HCLK.** The clock tree figure in the datasheet and RM labels the HB prescaler output "to HB bus/core/memory/DMA" (DS en p.9 / zh p.6, RM en p.19 / zh p.17). Every EVT configuration has `HCLK = SYSCLK/2`, and **the 480MHz configuration's 240MHz HCLK exceeds the comparison table's CPU limit `Max: 200MHz`** -- the EVT offers it; the documents do not guarantee it.

These 2 families **also write it differently** -- instead of touching the register directly, they copy it to a local variable, fix it, and write it back (`FLASH_Temp = FLASH->ACTLR; FLASH_Temp &= ~FLASH_ACTLR_SCK_CFG; ...`). Looking only at `BLOCK->REGISTER op= value` misses the whole thing, and this was the cause of the error "X315 does not write latency".

**These 3 tables alone are keyed by family, not by series.** The clock tree is a property of the silicon, and an EVT clone covers one silicon (`families.csv` holds which series it covers). Keyed by series, CH32V20x's 19 configurations would be duplicated to V203 and V208, and where two family dirs touch the same series (V203 has SKUs built from both CH32V20x and CH32V205) it **would pick up the tree of a different silicon**.

`clock_sources.csv` is "which clock can feed" USB, RTC, ADC, I2S, RNG, ETH etc.: pairs of the `RCC_*CLKSource_*` constants in `<fam>_rcc.h` and the register field they go to (`RCC_*CLKConfig` in `<fam>_rcc.c`). `condition` is needed here too -- for CH32V20x, **the value 0x300 of `RCC_RTCCLKSource_*` is `HSE/512` on D8/D8W and `HSE/128` otherwise**. The same value means something different, so dropping the branch puts the RTC off by 4×. USB's `PLLCLK_Div5` is also D8/D8W only. CH32X035 has no choices at all, consistent with its USB PHY needing no clock selection.

**`clock_symbols.csv` resolves the symbols of `pll` and `outside_rcc` to numbers.** These 2 columns alone hold **symbol names**, not values (`RCC_PLLMULL18`, `EXTEN_PLL_HSI_PRE`). The value cannot be derived from the name -- on CH32V307, `RCC_PLLMULL18` is `0x003C0000` and `RCC_PLLMULL18_EXTEN` is `0x00000000`: **the same "×18" is a different value** (`RCC_PLLMULL15` is `0x00340000`, the `_EXTEN` version `0x00380000`; the offset is not constant either). One row is (family, symbol); `value` is **the shifted decimal** (same convention as `clock_prescalers.value`), `register` is the destination as `BLOCK->REGISTER`, and `address` is that register's **absolute address**.

The address is included because the register name does not determine the location. EVT writes it as **a chain of base constants** such as `#define EXTEN_BASE (HBPERIPH_BASE + 0x3800)`, and the spelling differs by family (`HBPERIPH_BASE` versus `AHBPERIPH_BASE`). **Only CH32V205 calls the EXTEN register `CTLR0`, and CH32X315 places EXTEN at `0x400220C0`** (the others at `BASE+0x3800`). `pipeline/build/extract_addresses.py` resolves the base chain and the struct member offsets (counting reserved arrays too).

**`evt_variants.csv` is part number → compile-time macro.** The `condition` column refers to macros such as `CH32V20x_D8W` and `CH32V30x_D8`, but which part numbers fall under which is **written only in the comments** of the EVT device header. Three families are affected, and the `default` column says the default (what the header enables from the start):

| family | macro | Part numbers |
|---|---|---|
| CH32V20x | `CH32V20x_D6` (default) | F6/F8/G6/G8/K8/C6/C8 of CH32V203 (11 part numbers) |
| CH32V20x | `CH32V20x_D8` | CH32V203RBT6 only |
| CH32V20x | `CH32V20x_D8W` | the 4 part numbers of CH32V208 |
| CH32V307 | `CH32V30x_D8` | the 5 part numbers of CH32V303 |
| CH32V307 | `CH32V30x_D8C` (default) | the 9 part numbers of CH32V305/V307/V317 |
| CH32V006 | `CH32V002` / `CH32V004` / `CH32V005` / `CH32V006` (default) / `CH32V007_M007` | 26 part numbers by prefix match on the part number |

**A project that sets no macro silently builds with the default variant.** Building CH32V203RBT6 as D6 leaves HSE_VALUE at 24MHz (correctly 32MHz) and gives a different set of peripherals, in ways that do not show up in the tables.

**The `role` column of `clock_symbols.csv` says what the symbol is.** It is decided from observation -- `&= ~X` gives `mask`, `|= X` gives `value`, `while(REG & X)` gives `poll`. The breakdown of the 438 rows is value 226 / mask 177 / poll 35.

Masks are needed because **the setters are all read-modify-write**. Values alone cannot be written. However, **the vendor's own code sometimes ORs without clearing the field** (CH32V20x writes `RCC->CFGR0 |= RCC_HPRE_DIV1` relying on the reset value), so observing the source alone does not yield a complete set of masks. The shortfall is recognised from the shape of the header -- "the name is a prefix, at a `_` boundary, of two or more other symbols, and the value is a single contiguous run of bits". This matches exactly `RCC_HPRE` (versus `RCC_HPRE_DIV1..DIV512`), `RCC_SW` (versus `RCC_SW_HSI/HSE/PLL`) and `FLASH_ACTLR_LATENCY`, and does not match single bits such as `RCC_HSEON`. The register location is taken from the header's banner comment (`/*** Bit definition for RCC_CFGR0 register ***/`) -- because the name does not say that `RCC_ADCPRE` belongs to CFGR0.

The source is distinguished by `basis`: **`evt(device-header+system_ch32*.c)` is what the configuration code actually wrote (309 rows); `evt(device-header)` is merely defined in the header (129 rows)**.

**`confidence=conflict` is a symbol whose header contradicts itself within one line.** There are 5. The representative is `FLASH_ACTLR_LATENCY`: on CH32V003/V006/V103/X035 the value is `0x03` (2 bits wide) while the comment says `LATENCY[2:0]` (3 bits wide). The mask you can write changes depending on whether you trust the name or the number, and the narrower one cannot write latency 4. Both readings are kept in `basis` (`+!evt(device-header-comment:FLASH_ACTLR_LATENCY[2:0])`). **The mask width itself also differs by family**: `0x03` on V003/V006/V103/L103/X035, `0x07` on V20x/V307/M030, `0x0F` on V205.

The comparison is by **width**, not by position. The convention is that comments give bit numbers *within the field*, so `RCC_SWS[1:0]` does not contradict the mask `0xC` (2 bits placed at 3:2). Comparing by position would flag every family as contradictory.

**`clock_init.csv` is the procedure of `SystemInit` and of every configuration function.** Only this table has an order (`step` column, from 0 within each function), because the order is a **transcription of the order the EVT writes**, not a policy -- `RCC->CTLR |= 1` in `SystemInit` must come before clearing SW or there is no clock left to run on, and a CH32X315 configuration switches only in the order USBHS PLL source and reference → `USBHSPLLON` → wait for ready → PLLSRC/PLLDIV → flash SCK → lower PLLGATE → SW. `function` joins `clock_configs.config` (transcribed from the retained copy, the mainstream one by `evt_copies`). Until 2026-10-27 the switching order was left out as "policy"; a consumer that wants to drive the chip the way the EVT does needs the transcription, so it is now kept **as the fact of the EVT's order** (requested by ArduinoCore-CH32RV). Timeout policy, and whether another order would also work, are not stated here. Driver calls (L103's `RCC_HSI_LP_Cmd(ENABLE)`) are not register writes and are not steps; only the HSI trim inside a function (`RCC_AdjustHSICalibrationValue`) appears, as `trim`, where it is called.

This table is needed because `SystemInit` is **written in raw hex, not symbols** (`RCC->CFGR0 &= 0xF8FF0000`). Symbol-based extraction sees nothing of it. `action` is one of 5: `set` (`|=`), `clear` (`&=`), `write` (`=`), `poll` (`while`) and `trim`, and **the `value` of `clear` is the AND mask as in the original** (the bits kept, not the bits dropped). A mask written as a number is kept as is; `&= ~X`, common in the configuration functions, is `~X` over 32 bits (X without the `~` would be the bits dropped -- the opposite meaning).

**The HSI factory trim** is also included as `action=trim` rows. 3 families read the factory value from a fixed address and calibrate with it. Skipping it leaves HSI out of spec.

| family | Read from | Address | Mask | Condition | Written to | Appears in function |
|---|---|---|---|---|---|---|
| CH32V003 | `CFG0_PLL_TRIM` | `0x1FFFF7D4` | `0x1F` | `!= 0xFF` | `RCC->CTLR` | `SetSysClockTo_48MHZ_HSI` |
| CH32L103 | `HSI_LP_TRIM_BASE` | `0x1FFFF72A` | `0x1F` | -- | `RCC->CTLR` | `SetSysClockToHSI_LP` |
| CH32V205 | `HSI_LP_TRIM_BASE` | `0x1FFFF72A` | `0x1F` | -- | `RCC->CTLR` | `SetSysClockToHSI_LP` |

**The symbol names differ by family** (`CFG0_PLL_TRIM` and `HSI_LP_TRIM_BASE`). CH32V003 also unconditionally writes the default `0x10` in `SystemInit` and later overwrites it if the factory value is not `0xFF` -- so **unprogrammed parts stay at the default**. On CH32L103 and CH32V205 it is only inside the low-power HSI configuration function, not always.

The sources are `evt(system_ch32*.c)`, `evt(rcc-header+rcc-driver)`, `evt(device-header+system_ch32*.c)`, `evt(device-header)`, `evt(system_ch32*.c+device-header)` and `evt(device-header-comment)`; being a single document, **every row is reference except the conflicts**. The reference manual describes the same fields, so making it the second reading is the path to confirmation.

### `debug_data.csv`

**Hart-side addresses of the debug module's data0/data1 registers** (consumer request R-27: the
addresses SDI print -- printf through the DMDATA0/1 mailbox -- writes to). One row per family.
**The address differs per die**: the V2 families (V003/V00x) use `0xE00000F4`, the V4 families
(L103/M103, V20x, V30x, X035) `0xE0000380`, most V3 families (M030, V205, V407, X315) and both H417 cores `0xE0000340`,
but V103 (V3A) `0xE0000380`. The core generation does not decide it, hence per family.

Three sources; a row where they agree is `confirmed`:

| basis | Meaning |
|---|---|
| `evt(<debug.c>)` | `#define DEBUG_DATA0_ADDRESS ((volatile uint32_t*)0x…)` in each EVT's debug.c (the SDI_Printf implementation). All debug.c files of a family must agree (`+N more`) |
| `manual:qingke-vN(dataaddr=0x380)` | The hartinfo table in the QingKe processor manual's debug chapter. **V2 (`0x0f4`) and V4 (`0x380`) are fixed values**; V3 and V5 print `0xXXX` ("subject to what is actually read out"), recorded as `dataaddr=read hartinfo` and not counted as a source |
| `hartinfo:wch-linke(...)` | HARTINFO read through WCH-LinkE (`curated/debug-data-measured.json`). The basis retains the date and scope: legacy V003, V103, V203, X035, L103 observations; 2026-10-10 M030, V407 and H417 observations |

CH32H417 has no define in its EVT (no SDI_Printf example) and the V5/V3 manuals do not fix the value,
so its two-core measurement supplies `0xE0000340` / `0xE0000344` as `reference`.
Both hartsel 0 and 1 returned HARTINFO `0x00212340` in two independent sessions.
M030 and V407 measurements agree with their EVT defines, making those rows `confirmed`.
`dm_data1_addr` is always `dm_data0_addr + 4` (checked by `check_tables`). Built by `pipeline/extract/manual/extract_debug_data.py`.

### `debug_wiring.csv`

**The WCH-Link manual's evidence for the debug wiring** (1-wire SWIO vs 2-wire
SWDIO+SWCLK; consumer request R-29). One row per series (26 rows; M103 is not in
the manual -- its wire count comes from the datasheet section heading). The source
is `WCH-LinkUserManual.PDF` (zh 2.8 / en 2.7, mirrored in WCH-common), two places,
and a row is `confirmed` when the editions agree:

- the **wiring table** (chip models / SWDIO / SWCLK) -> `swdio_pad`, `swclk_pad`;
  a `-` in the SWCLK column (V003, CH641) means 1-wire only, `swclk_pad` empty
- the **dual-support note** ("... support both 1-wire (SWDIO) and 2-wire (SWDIO-SWCLK) ...") -> `dual_support=yes`

Extracted on the new path (`pipeline/extract/manual/extract_debug_wiring.py`,
structured-bundle input; the zh edition's page-spanning table is joined through
the L1 layer first). Chip-group tokens map to series through an exhaustive
dictionary; an unknown CH32 token fails the build. **Two rows disagree with the
pin tables** (V002/V004: the manual lumps the V00x group as dual-support, but
their pin tables have no SWCLK and the datasheet headings say 1-wire) -- the
evidence keeps the manual's claim as printed; the adjudication lives in
`index/debug_interfaces` (heading wins, the manual's dissent recorded in basis).

### `option_bytes.csv`

**The write layout of the user option bytes region** (consumer request R-30:
structured `target option get/set` and factory-restore flows need each byte's
meaning, the placement of the inverse-code bytes, and the write unit). One row
per byte, per family, from the RM option-bytes chapter's "User option bytes
information structure" table -- all 11 reference manuals carry it under that
caption (measured 2026-09-01). Extracted on the new path
(`pipeline/extract/rm/extract_option_bytes.py`, structured-bundle input;
page-spanning fragments joined through L1).

- `address` / `offset`: the byte's absolute address and its distance from the
  OB base (the region's lowest address). `check_tables` cross-checks the base
  against the `OB` block of `register_blocks.csv` -- the RM table against the
  EVT header, two independent sources
- `byte`: the byte's name as printed (RDPR / USER / Data0 / WRPR0 / Reserved ...)
- `complement_address`: where the inverse-code byte (`nRDPR` ...) sits; empty
  for bytes the table leaves unpaired (Reserved words)
- `write_unit`: how the region is programmed, classified from the control bit
  the "user option bytes programming" procedure names -- `half-word (OBPG)`
  (V003 style) or `fast page, 32-bit buffer writes (FTPG)` (L103/M030 style);
  `; complement auto-computed` is appended when the RM states the FPEC derives
  the high byte itself. The classification failing to match exactly one pattern
  stops the build

Rows are `confirmed` when the zh and en editions agree. ~~CH32V407 stays `reference`~~
-- **its English RM arrived on 2026-09-04, so all 98 rows are `confirmed`**.

### `option_byte_fields.csv`

**Bit assignments and RM-stated reset values of the option bytes** (the
uncaptioned "Name/Byte" table that follows the structure table). One row per
stated field or byte group: `byte` (RDPR / USER / Data0-Data1 / WRPR0-WRPR3),
`bits`, `field`, `default`, and on the WRPR group row `wrpr_bit_protects` --
what one WRPR bit write-protects, from the group's description ("N sectors of
SIZE", plain "4KB", or the DBMODE-conditional sector size; a description
matching none of the three stops the build). The reset values are kept **at
the granularity the RM states** -- a full factory byte string would be a derivation, so composing
one is left to the consumer (who also holds factory-fresh dumps to compare).
Editions are compared on the **sequence of value tokens** in the reset cell
(the prose around them differs by language, and stray punctuation drifts into
the cell in the text layer); identifiers and values keep the source spelling
with whitespace and dashes folded. zh/en discrepancies backed by third
evidence are adjudicated (2026-09-02): X315's bit is `USBHSDLEN` (the EVT's
`ch32x3x5_flash.h` agrees with zh, not en's `USBFSDLEN`), FV2x/V3x's SRAM-split
field is `RAM_CODE_MOD` (the OBR readout side agrees; the en edition leaves it
unnamed), X035's reset value is `xxxb` (`rule:bit-width` -- [7:5] is 3 bits) --
each confirmed with the other edition's dissent kept in basis. Discrepancies
without third evidence stay `conflict` (the IWDG_SW/IWDGSW spelling, which
flips per document, and X315's WRPR granularity).

**How WCH's EVT writes each field** -- `option`, `evt_argument`, `evt_values`. A writer that wants to
say "turn the IWDG to software mode" needs the field and the polarity, and EVT's
`FLASH_UserOptionByteConfig` (`Peripheral/src/*_flash.c`) is the API that states both: its
parameter list names the options the family takes, its doc comment lists the constants per
parameter, and `inc/*_flash.h` gives each constant's value. A parameter is tied to the USER field
its constants **vary** in -- CH32V407's `OB_RAM_CODE_MOD0/1` (0x80/0xC0) both set the reserved
bit7 to its reset value 1 and choose with bit6 alone. A parameter whose varying bits straddle two
fields, or match none, stops the build. The header's declaration is not read: CH32M030's header
declares `FLASH_UserOptionByteConfig(uint16_t OB_IWDG, uint16_t OB_STOP, ...)` while the .c that runs
takes STOP, STDBY, RST, RST_PIN, OV_CFG -- only the parameter names differ (same count and types),
the header has no `OB_IWDG_*` constant, and the reference manual's USER bit0 is reserved, so it is
not a disagreement about the chip. On the WRPR rows `1=protected` follows
`FLASH_EnableWriteProtection`, which writes the complement of its argument: in the stored byte a 0
bit is protected.

### `device_id_addresses.csv`

**Where the 32-bit chip identifier is read from, per family** (consumer request
R-28: chip-ID based target detection). The primary source is the EVT's
`DBGMCU_GetCHIPID()` -- the literal address in `*_dbgmcu.c`, or the `CHIPID`
macro resolved through the device header's `CHIPID_BASE` (L103/V205). All 12
families have a row, **including the ones third-party databases lack** (V205 /
V407 / X315 at `0x1ffff704`, and M030 at its own `0x1ffff384`). `check_tables`
cross-checks the address against `memory_map.csv`'s CHIPID region where one
exists, and against every `device_ids.csv` row's `id_addr`.

### `esig.csv`

**Where to read the flash size and the 96-bit unique ID** (request R-35: `getFlashChipSize()`, chip ID). One row per (family, register) for the reference manual's electronic-signature chapter: `FLACAP` (16-bit, flash capacity in KiB) and `UNIID1`..`UNIID3` (three 32-bit words, `UNIID1` lowest). These are factory-programmed read-only words with no EVT struct, so they are not in `registers`/`register_map`. The width comes from the `R16_`/`R32_` prefix, the unit from the field description (`以Kbyte为单位` / `in unit of Kbyte`). Both RM editions are read: same address and width = `confirmed` (all 48 rows today). **CH32M030's block starts at `0x1ffff3a0`**; every other family at `0x1ffff7e0`. `check_tables` requires the four rows for every family, `FLACAP` at 16 bit in KiB, and the UID words 4 bytes apart. **Measured: only `UNIID1`|`UNIID2` are unique** -- `UNIID3` reads all ones or the same value on different chips (erratum `esig-uniid3-not-unique`, 2026-10-01).

### `device_ids.csv`

**The 32-bit device_id per part number.** `pipeline/build/build_device_ids.py` reads only
the official EVT `DBGMCU_GetCHIPID` ChipID List. EVT names match exactly or omit only
the trailing temperature grade (1/6/7); package suffixes are never guessed. Source
commit, file, documented name and ID are recorded in `basis`. Disagreeing IDs stop
generation, and an EVT entry that lists several IDs for one part (CH32V203F6P) is
not listed. Until 2026-10-14 the third-party ch32-rs/ch32-data was imported as well;
it was dropped so the data does not depend on an external site (67 of its 72 rows
match the EVT; three parts without EVT support and four duplicate V003 rows went away).

Documented entries are `reference`; matching memory and AttachChip measurements
from `curated/device-ids-measured.json` make a row `confirmed`, with
`id_source=memory`. This verifies identity, not flash programming -- only rows with a consumer's record of a matching erase, program and readback on that part (`programmed` in `curated/flash-measured.json`) say "flash programming verified" in `note` and add `flash:<who>(...)` to `basis` (2026-10-22: ch32rv, CH32M030G8R7 and CH32V407WEU6 over an OEP probe, 1-wire SWIO; 2026-12-09: ArduinoCore-CH32RV, 12 parts erased and programmed from a sketch and read back over the probe). The record also applies to rows whose ID was not measured. The same records appear in the `basis` of the matching families' rows of `flash_program_method` as `measured:<who>(...)`.
`dont_care_bits` remains `[7:4]`.
102 of the 108 catalog parts have an ID; the missing parts are CH32M007K8U7,
CH32V103C6T6, CH32V103C8U6, CH32V203C6U6, CH32V203F6P6 and CH32X035D8U6 (no ID in the EVT, or ambiguous because it gives several).
**Keep one row per part.** The consumer ch32rv keys on the part number (a second row
silently overwrites the first, and a chip reporting the other ID would be rejected);
tell ch32rv before listing several IDs for one part (agreed 2026-10-14). No ID is inferred from a sibling package.

### `link_firmware.csv`

The list of debugger firmware distributed by WCH. Generated by `pipeline/build/build_link_firmware.py`, which
reads `WCH-LinkUtility.ZIP` (or the same directory bundled with MounRiver Studio).
**The `.bin` files themselves are not placed in this repository** -- that would be redistribution; only
sha256, size and source URL are listed.

**This table can say "your Link is old"** (2026-08-29, F-11 resolved). The `wcfg_version` column is
WCH's own number (`CH32V307Ver=42` etc. in `wchlink.wcfg`); its correspondence to the `major.minor`
the device reports over USB is **`wcfg = major*10 + minor`** (major is 2 on every unit observed).
`reported_version` is that number decoded, and `measured_version` is what `tools/read_link_version.py`
read from a real device. **A row where the two disagree is marked `conflict`**; today they all agree
(only the two device kinds on hand are filled in, the other eight rows are empty). The derivation and
the measurements are in [docs/link-firmware-survey.ja.md](../docs/link-firmware-survey.ja.md) (Japanese).
"Is my local file the same as what is being distributed now" is answered by **sha256**.

The MCU assignment is not a guess but derived from the first instruction (`02` = 8051 `LJMP`,
`6f` = RISC-V `jal`). The 10 files in the Windows ZIP and in the Linux MounRiver Studio
**match completely, down to sha256**, so Windows is not needed to update.

### `systick.csv`

SysTick register layout. Extracted mechanically from `SysTick_Type` in `core_riscv.h`
(`pipeline/build/build_systick.py`). **There are 4 layouts, and only CH32V103 has `CMP` in a different position**
-- the other 11 families have `CMP@0x10`, but on CH32V103 `0x10` is `CMPHR` (upper 32 bits) and
the lower half of the compare value is at `0x0C`. The `write_bits` column says "writable only in 8-bit units".
CH32H417 has two `SysTick`s (dual-core, so one per core). The bit definitions exist only in the reference manual,
so they were placed in [register-map-survey](../docs/register-map-survey.ja.md#先出し1-systickr-24追補3のe-1) (Japanese).

### `pin_alternate.csv`

**Where to write the AF number.** The destination of the N in `route = af-N` (5,452 rows) of `pin_functions.csv`,
one row per (family, pad). `pipeline/build/build_pin_alternate.py`.

The 3 families CH32V205, CH32X315 and CH32H417 are **the generation without AFIO remap**;
they select routes with a 4-bit AF number per pin. This table is the counterpart of `remap_fields.csv`
for the remaining 9 families.

| Generation | Route selection | Table |
|---|---|---|
| remap (9 families) | Route number in the per-peripheral field of `AFIO->PCFR1` | `remap_fields.csv` / `remap_routes.csv` |
| AF (3 families) | AF number in the per-pin 4 bits of `AFIO->GPIOx_AFLR`/`AFHR` | This table + `pin_functions.route = af-N` |

`pin 0-7` is `AFLR`, `pin 8-15` is `AFHR`, 4 bits each from the bottom. This rule is not hard-coded;
it was verified by reading `~(0xF << (tmp << 2))` and `GPIO_PinSource >= 0x08` in EVT's `GPIO_PinAFConfig()`.
**The addresses differ per family** -- on CH32H417 the AF registers follow `PCFR1` directly in AFIO,
so `GPIOA_AFLR` is `0x40010004`; on CH32V205 and CH32X315, `ECR`/`EXTICR`/`CR` come first,
so they start at `0x40010020`. The same address points to a different register depending on the family
(`GPIOD_AFHR` of CH32H417 and `GPIOA_AFLR` of CH32V205).

`check_tables.py` checks **that the destination exists for every `af-N` row**.
This prevents route information from dead-ending; without it, V205's PWM had been wiped out wholesale
on the consumer side (F-10/F-12 in docs/worklist.ja.md (Japanese)).

### `memory_configs.csv`

The combination table for **parts whose FLASH/SRAM boundary moves with the 用户选择字 (user option bytes)**.
One row per (part number, code). `flash_bytes`/`sram_bytes` in `products.csv` state only the one pair the datasheet
comparison table lists, so the fact that it can be reassigned cannot be read from there (`pipeline/extract/rm/extract_memory.py`).

The scope is **19 parts / 3 families** -- CH32V20x's `_D8`/`_D8W` (V203RB, V208),
CH32V30x's C parts (V303RC/VC, V307RC/VC/WC, V317VC/WC), CH32V407/V467.
CH32X315's `Link.ld` comment says it is variable, but **that is false**
(a leftover copy from V407: the header has no `RAM_CODE_MOD`, and 480K is fixed as 192K zero-wait +
288K non-zero-wait).

**There is nothing that can be called "the shipped pair".** RM 32.4.6 writes the reset value of `RAM_CODE_MOD` as `x`
and notes "USER and RDPRT are loaded from the 用户选择字 area after a system reset" --
the option bytes decide, and the RM does not state their shipped value. Nor does EVT decide.
Each example links a different pair (counting only the pairs in the code table):

```
CH32V20x   128K+64K ×14  144K+48K ×1
CH32V307   256K+64K ×17  192K+128K ×8  288K+32K ×2
CH32V407   576K+136K ×7  512K+200K ×1
```

So the column does not call itself "default" but **is named after its source** -- `datasheet_value` is
**the pair the datasheet comparison table lists** (the row corresponding to `sram_bytes` in `products.csv`) and
means nothing more. **Whoever produces a linker script for a variable part must write the option bytes
to match their own script**, rather than hard-coding one pair.

`condition` is a constraint attached to that code only (`110` is only for parts whose 批号倒数第六位 (sixth digit from the end of the batch number) is non-zero).
The write destination and the read source are held in separate columns -- `option_byte_bits` is
the position within the USER byte at `0x1FFFF800` (write side), `obr_bits` the position within `FLASH_OBR`
(read side).

**The CH32V20x and CH32V30x rows are `conflict`.** The Chinese RM writes `RAM_CODE_MOD[2:0]` as `[9:7]`, the English one
writes `SRAM_CODE_MODE` as `[9:8]`, and the EVT header has the same 2-bit mask as the latter.
Since there are 5 combinations, 3 bits are required (with 2 bits `110` and `111` would be the same value),
so the Chinese edition is right; both are kept in `basis`.

**The CH32V407 rows are `confirmed` by measurement** (2026-12-09). The RM puts the bit at `[8:8]` of `FLASH_OBR`, the EVT header at `[9:9]`. On a CH32V407WEU6 the reading speed changes at 512K (3.5 clocks a word below, 19.4 above: the end of the zero-wait area), and the same part reads `FLASH_OBR` as `0x03fffefe` (bit 8 = 0, bit 9 = 1). Read at the RM's position that is 512K of CODE, at the EVT's position 576K, so the RM's position, which matches the measured end, is taken; the EVT position stays in `basis` as `!evt(...)`. The measurements are in `zero_wait` of `curated/flash-measured.json`; a row turns `confirmed` only when exactly one of the two positions gives the measured size (`extract_memory.settle_by_zero_wait`).

### `interrupts.csv`

The interrupt vector table. One row per (family, number, condition). **The source is not the reference manual but
the EVT device header**, whose `IRQn_Type` enumeration carries number, name and one-line description all together.
Being the very definition that gets compiled, it is more reliable than reading the RM table.

It is checked against **the EVT startup file's vector table** (the run of `.word ADC1_2_IRQHandler` entries): a row is `confirmed` when the startup file has an entry at that number (since 2026-11-17; before that every row was `reference`). The startup file's handler symbol is kept in `handler`, which can differ from the enumerator name (V30x number 34 is `ADC` in the enumeration and `ADC1_2_IRQHandler` in the startup file). A per-variant startup file (`startup_ch32v30x_D8.S`) belongs to the macro with the same suffix, and **numbers the header leaves out of a variant block are added from the startup file** (V30x `_D8` number 58 `USBWakeUp` is only in the header's D8C block, but `startup_ch32v30x_D8.S` and the RM table have it; `reference`).

`kind` separates `exception` (RISC-V processor exceptions) from `irq` (PFIC peripheral interrupts).
**The boundary number differs per family** -- most start at 16, but CH32H41x starts at **32**,
and 16 to 28 are IPC (inter-core communication) and HSEM (two cores, so the processor-side range is wider).
Hard-coding the number would misassign 5 of them, so the header's own banners
(`RISC-V Processor Exceptions Numbers` / `RISC-V specific Interrupt Numbers`) are
read. The check takes the form "every exception number is smaller than every interrupt number".

**The same number may denote a different peripheral.** Number 61 of CH32V20x is `UART4` under `_D6` and
`ETH` under `_D8`/`_D8W`. The `condition` column holds that condition, and `evt_variants.csv` holds
which part numbers set that macro (followed the same way as `clock_configs.condition`).

### `memory_map.csv`

The map of the address space. One row per (family, kind, region). Taken **from the `*_BASE` constants of the EVT
device header, not from the figure in DS chapter 1.2**. Resolution of relative chains
(`EXTEN_BASE = HBPERIPH_BASE + 0x3800`) is in `pipeline/build/extract_addresses.py`.

`kind` has 4 values:

```
memory       FLASH, SRAM, OB (用户选择字), PIOC_SRAM (the PIOC code RAM; from PIOC_SRAM_BASE in the EVT PIOC header)
bus          PERIPH_BASE / APB1PERIPH_BASE / AHBPERIPH_BASE ── the bundling side
peripheral   TIM2_BASE, GPIOA_BASE … individual peripherals
link-origin  the start address the EVT linker script actually uses
```

**FLASH has two addresses.** The header's `FLASH_BASE` is `0x08000000` on CH32V307, while
the EVT linker script uses `ORIGIN = 0x00000000`. Both are real windows, and
**the one a linker-script producer needs is the latter**, so both are held as separate rows.
IAP examples write an ORIGIN shifted by the size of the bootloader, so `link-origin` takes
**the most common value** (= the start of the region).

`FLASH_R` is the FLASH control register (`0x40022000`), not storage, so it is `peripheral`.

### `features.csv`

The list of peripherals the series covered by a datasheet have. One row per (series group, section number).

**It cannot be built from the comparison table.** The comparison table only has "columns that differ within the series",
so peripherals common to the series have no column at all -- CH32V307 has only 6 attributes, with no row for USBHS or
Ethernet (it actually has both). **"No attribute = no feature" is
wrong.** The functional description chapter is a different thing: it lists the peripherals the product has as section headings.

**The chapter number cannot be hard-coded.** CH32L103 is `1.4`, CH32V103 is `1.5`, CH32V20x/V30x is
`2.5`. The chapter is found by its title (`Functional Description` / `功能概述`).

**Section numbers are language-independent**, so the zh/en correspondence can be taken without guessing ... but **that is no
guarantee**. For CH32V208, 18 of 23 sections correspond, while the English edition nests the communication peripherals as `2.5.15.1〜6`
and the Chinese edition numbers the same ones flat as `2.5.19〜`, so the rest do not line up
(11 `reference` rows). **Whether that section is absent from one edition or merely numbered differently cannot be
decided from this table** -- it takes matching the titles, so generation does not assert it and reports
the counts of matches and one-edition-only rows.

**Granularity is `series`.** One family can have several datasheets
(CH32V006 has 4: V002/V004/V006/V007), and **section numbers are unique only within one document**,
so with family as the primary key the `1.4.17` of different documents would collide.

The programming interface (worklist A8) also appears here -- `1-wire Serial Debug Interface (SDI)`
(CH32V002/V003/V004/V006/V007) and `2-wire SDI Serial Debug Interface`
(CH32L103, V103, V203, V30x, X035) stand as section headings.

### `figures.csv`

**Which datasheet page carries a part's drawing.** One row per `(part_number, kind)`; `kind` is
`pinout` today. The generated READMEs turn this into `#page=N` links, so a reader following the
package table lands on the drawing instead of the front cover.

**`page_zh` and `page_en` are separate columns because the two editions paginate differently**
(`CH32V103R8T6`'s pinout is page 11 in Chinese and page 13 in English). That is not a disagreement,
so this table never carries `conflict`: `confirmed` means both editions draw it, `reference` that
only one does. Every one of the 104 part numbers with a figure is `confirmed` today (the one remaining catalogued part, `CH32V006K8U6`, has no row, for the reason below).

**One drawing can stand for several part numbers.** The heading above a drawing is not always a
whole part number: it may be masked (`CH32V103Cx` covers C6T6, C8T6 and C8U6), drop the
temperature-grade digit (`CH32V006E8R` for `...E8R6`), or join several with slashes
(`CH32V303RxT6/CH32V303RCT7`). Each expands to the catalogued part numbers it matches, one row
each, all pointing at the same page.

**The page is the one the heading sits on**, found by walking the pinout chapter
(`2.1 Pinouts` / `2.1 引脚排列`) in reading order. A drawing that sits above the next section's
heading still belongs to the chapter -- `CH32V003`'s SOP8 drawing is at the top of the page whose
rest is `2.2 Pin Description`.

What `tools/check_tables.py` checks: the part number is catalogued and `document` is that part's
datasheet; pages are positive integers and at least one edition is filled; `confidence` matches
how many editions filled; the `p.N` in `basis` agrees with the columns; and **every part number the
datasheet's own tables list has a `pinout` row**.

That last qualifier exists for `CH32V006K8U6`, the one catalogued part no datasheet lists (worklist
F-76). Its pins are stated -- the pin-definition table is captioned for the whole series
(`CH32V006 pin definitions (except CH32V006F4U6)`) -- but the drawing above the QFN32 pinout is
headed `CH32V006K8U7` and nothing else, so **no drawing is claimed for it here**. Read the K8U7 page;
the two differ only in temperature grade.

### `eval_boards.csv`

Evaluation board documents and schematics. **Bundled with EVT rather than distributed by WCH separately**, so they are not in `documents.csv`
(the document catalog with download URLs). `kind` separates 5 kinds:

```
board          per-part-number board (SCHPCB/<part number>-R<revision>/)        78
board-variant  derived board for a different purpose (-UHSIF- / -USB)            3
board-manual:en / :zh   per-family manual              12 / 12
schematic-pdf  per-family schematic PDF                      12
```

**`board` is the most useful** -- it answers "is there an evaluation board for my part number, and which revision".

**Board names are spelled differently from part numbers, and 27 of the 80 boards miss on a plain match** (dropped temperature-grade
digit `CH32V203CCT`, shared with the CH32F line `CH32F&V208C`, `_` as separator, `x` wildcard
`CH32V4x7RET`, derived board `-UHSIF-`). The same kind of problem as `listed_as`, but boards are **built per package**,
so matching several part numbers is normal, and up to 3 trailing characters need completing (`CH32V208C` → `CBU6`).
The requirements differ from `resolve_full_names` for the comparison table (up to 2 characters, wants to converge on one), so the rule is separate.

The 3 boards that cannot be decided have an empty `parts` -- `CH32V006K8U6` and `CH32V203K6T6` are part numbers not in the catalogue,
`CH32X035USBPD_CH211` is a reference board including a companion chip. Forcing them onto a nearby part number would be a lie.

`path` is the location within the mirror. **It is excluded from the CJK check** --
`EVT/PUB/CH32V30x评估板说明书.pdf` is a real file with a Chinese name, and translating it would leave nothing
at the target. It is an identifier, not a "display value".

### `errata.csv`

One row per erratum (lot-dependent behaviour, hardware cautions). The source is `curated/errata.csv` (hand-edited); the `condition` column holds which lots/part numbers it applies to. **Rows with the page in both language datasheets recorded (source_zh/source_en) are confirmed**; one side only is reference.

**A bench measurement can corroborate a row the documents state**: the `measured` column of curated/errata.csv (`<date> (<record>)`) joins the basis as `measured:<date>(<record>)` without changing the confidence, which the documents decide. What a measurement adds beyond the documents' statement goes in a row of its own, sourced `measured` (`x035-adc-unavailable-reads-previous`: on the lots where ADC channels 3/7/11/15 are unavailable, IN3 and IN7 return the previous channel's value). **A measurement that contradicts the description** goes in the `dissent` column (`<date> (<record>) | <what it showed>`): the row becomes `conflict` and the basis names it as `!measured:<date>(<record>)(description=<what it showed>)`. `x035-adc-ch-i2c-unavailable` is such a row: the datasheet says the I2C function is unavailable on that lot, but a CH32X035F8U6 showing the lot's ADC symptoms passed hardware I2C on route 2 (PC16/PC17). The lot is identified by the ADC symptoms the row itself describes, because the package marking cannot be read.

Since errata can grow with future datasheet revisions, `pipeline/extract/scan_errata.py` scans all datasheets, matches against the known ones (identified by the regular expressions in the `match` column of curated/errata.csv), and reports any unknown text as `NEW` (exit code 1). When NEW appears, add a row to curated/errata.csv and re-run to confirm NEW: 0.

**The scan also fails when a known row loses its basis** -- a row that cites a document whose `match` no longer finds anything. Two kinds of row are exempt because the current text is *supposed* to be absent: bench measurements (`basis` `measured:…`) and rows pinned to a **past edition** (`basis` `CH32H417DS0.PDF@V1.8:zh(p.4)`). The latter exist because WCH sometimes deletes a note in a later revision without saying the limitation is gone: CH32H417DS0 V1.3-V1.8 stated that lots whose 5th digit is 0 lack GPHA/Ethernet/SerDes/CAN and that the blue-marked parts of the clock tree do not apply to them; **V1.9 dropped both notes**. Chips from those lots are still in the field, so the rows stay, citing the edition that said it.

Rows citing an application manual (`CH32H417RM.PDF p.374` -- the four `h41x-*-lot3` rows, "5th digit of lot number < 3") are checked only by the full `--rm` scan.

### `absolute_maximum_ratings.csv`

**Absolute maximum ratings** -- the limits beyond which the part is damaged. This is a
**different fact from the recommended operating range** in `operating_conditions.csv`, so it
is a separate table. Both have the `symbol` `V_DD` with a `min` and a `max`, but they mean
opposite things, and mixed together they cannot be told apart (when they were mixed once, the
supply voltage in `index/parts.csv` for `CH32L103` turned from `1.8..3.6V` into `-0.3..4.0V`).
Generated by `pipeline/extract/datasheet/extract_absolute_maximum.py`.

Only the datasheet's absolute-maximum table is read (`表3-1 绝对最大值参数表` /
`Table 3-1 Absolute maximum ratings`; the chapter number is 3-1 in some documents and 4-1 in
others). Measured over the whole corpus: **33 tables in 33 editions, one per document, and all
16 documents that have both editions are 1/1 symmetric.** The table's shape differs from
`operating_conditions`: there is **no `condition` header and no `typ` column** -- the condition
is written in an unnamed column, and some editions do not even have that column. Hence no
`typ` column here.

Symbols, values and prose are read the same way as in `operating_rows.py` (subscript repair,
and the check that the unit matches the quantity the symbol's stem claims, `UNIT_FOR`).

**Not collected**:

- **rows whose symbol does not name a physical quantity** (60 of the 310 rows in the English
  editions): `∑I_INJ(PIN)` (total injected current over all I/Os), the `|△V_DD_x|` family
  (voltage differences between like supply pins), and spellings broken by a `△` that landed on
  a line of its own
- **rows only the Chinese edition has** (12): the displayed text is taken from the English
  edition by design

### `operating_conditions.csv`

**The electrical characteristics chapter, per series** -- clocks, supply voltages, oscillators,
ADC, flash, I/O levels and reset timing. Generated by
`pipeline/extract/datasheet/build_operating_conditions.py` (the new structured path:
the frozen extraction logic on bundle input, plus the consumption-current and
wake-up-time rows; the base rows come from `pipeline/extract/datasheet/operating_rows.py`,
the port of the frozen `tools/build_operating.py`, which was retired on 2026-09-09).
The combining layer cleans the `parameter`/`condition` text of the base rows without
touching the frozen logic: split subscripts are rejoined (`V DD` -> `VDD`), fullwidth
punctuation in the description columns is normalized, and a cell cut by a page break
(`Accuracy of HSI oscillator (after` + `calibration)` on the next page) is completed from
the bundle's merged table grid when exactly one continuation closes the parenthesis. **A word broken by a line-end hyphen** (`high-`⏎`speed`) is joined; a space is kept only when the left side is all capitals (the minus of `V_REF-`) or the right side is a conjunction (the suspended hyphen of `low-`⏎`and`) -- rules in `pipeline/common/wrap_rules.py`.

**Which rows are taken is not decided by a list of symbols.** A symbol names its physical
quantity in its stem (`V_*` a voltage, `I_*` a current, `t_*` a time), so a row is taken when
its unit matches the quantity its stem claims (`UNIT_FOR`). A datasheet's notation is fixed, so
this survives a new family better than a list would. `T_S_*` (an ADC sampling time, not a
temperature), `t_RET` (years) and `N_END` (times) are stated ahead of the general rules.

Values may be a formula rather than a number: an I/O threshold is written against the supply
(`0.29*VDD-0.07`, `0.41*(VDD-1.8)+1.3`), and a bound may be another symbol (`F_HCLK`, `VREF+`).

**Not collected** (the reasons are in the tool's docstring):

- **supply current under a stated condition** -- `I_DD` is tabulated with the operating
  condition (`F_HCLK = 48MHz`, `开启`) in the column the parser reads as `min`, so the value is
  not a value. A table-shape problem, not a symbol problem
- **formulas whose subscript became `*` in the text layer** (`0.45*V+*0.41`, which is
  `0.45*V_DD+0.41`). A sibling row makes it obvious to a person, but that is a guess, so the
  row is dropped rather than filled in
- **rows where two symbols were folded into one** (`t_/t_r(SCK)_f(SCK)`): the values cannot be
  assigned to either symbol

Clocks and operating voltages per series.

- **`F_MAIN`**: the **系统主频 (system main frequency)** advertised in the feature list on page 1 of the datasheet. This is the frequency the product is marketed with
- `F_HCLK`/`F_PCLK*`/`F_CORE*`: **the maximum** from the "general operating conditions" table in the electrical characteristics chapter. A separate fact from F_MAIN, and the values disagree (CH32V003: 48MHz in the text, 50MHz maximum in the electrical characteristics). The Clock column of the README prefers F_MAIN and falls back to F_HCLK / F_CORE only for the series that lack it (CH32X035, CH32H41x)
- `V_DD`: operating voltage. There are condition rows such as with ADC in use, with USB in use
- **`F_USBCLK` / `F_HCLK(USB)`** (added 2026-08-22): USB clock requirements. They are in the body text rather than a table, so they are taken from prose.
  **48MHz is not the story for every family** -- CH32V407/V467 and CH32X305/X315, which have USBHS/USBSS, have dedicated PLLs
  (`USBHS_PLL` 320/480MHz, `USBSS_PLL` 125/357/625MHz) and do not use a 48MHz USBCLK.
  No rows appear for these 2 families. `F_HCLK(USB)` is **the enumeration of CPU frequencies allowed while USB is in use**,
  stated directly by the documents (V103: 48/72; L103: 48/72/96; V20x, V30x: 48/96/144).
  **A discrete set cannot be expressed as min/max**, so there is one row per allowed value (value in `typ`)
- **`typ` column** (added 2026-08-21): oscillators are specified as "**nominal value + accuracy**" and have no min/max. The spread of `F_HSI` is on the ±% side in `ACC_HSI`, and the frequency itself appears only in `typ`. While this column was missing, `F_HSI` was a row with empty min/max, and **SYSCLK could not be computed because the PLL input was undetermined**. Some tables have a typical-value column in only one of the two languages, so they are cross-checked only when both have a value, and the Chinese edition fills in where the English is empty (numbers are language-independent)

  **HSI is not 8MHz. There are 5 values across families.**

  | HSI nominal | family |
  |---|---|
  | **8 MHz** | CH32L103/M103, V103, V203/V205/V208, V303 to V317 |
  | **20 MHz** | CH32V407/V467, X305/X315 |
  | **24 MHz** | CH32V002 to V007, M007, V003 |
  | **25 MHz** | CH32H415/H416/H417 |
  | **48 MHz** | CH32X033/X035 |

  The low-power-mode HSI is a separate row too (**1MHz** on CH32L103/M103 and V203/V205; 30 to 58kHz on CH32V00x with `HSI_LP=1`). `F_LSI` also has min/typ/max, and **CH32V203 has 25/32/45kHz only for `applied for V203RBT6`**, differing from the other part numbers (25/39/60kHz) -- which matches the only part number `evt_variants.csv` assigns to `CH32V20x_D8`
- **Oscillators** (added 2026-08-21): `F_HSI`/`F_LSI` and `ACC_HSI`/`ACC_LSI` (**accuracy**; the `condition` column holds the temperature range, one row per range), `F_HSE_ext`/`F_LSE_ext` (**allowed range of an external clock**. E.g. CH32L103 3 to 25MHz, CH32M030 4 to 25MHz, CH32V00x 3 to 32MHz, CH32H41x 5 to 32MHz), `F_OSC_IN`/`F_XI` (crystal), `DuCy_*` (duty cycle)
- **PLL** (same): min/max of `F_PLL_IN`/`F_PLL_OUT`/`F_VCO`. E.g. CH32L103 input 3 to 25MHz, output 18 to 96MHz; CH32H41x output 100 to 600MHz
- **`f_ADC`** (same): the ADC clock maximum. **It differs greatly by family, and it also depends on the supply voltage.** Only this symbol starts in lower case, following the original's notation

  | family | ADC clock maximum |
  |---|---|
  | CH32V003 | **6 / 12 / 24 MHz** (V_DD 2.8 to / 3.2 to / 4.5 to 5.5V) |
  | CH32X033/X035 | **6 / 8 MHz** (V_DD < 3.2V / ≥ 3.2V) |
  | CH32V103/V203/V208/V303 to V317 | 14 MHz |
  | CH32M030 | 18 MHz |
  | CH32V407/V467 | 30 MHz |
  | CH32L103/M103/M007/V002/V004 to V007 | 48 MHz |
  | CH32V205 | 64 MHz (zh and en disagree; the zh edition says 96 MHz → conflict) |
  | CH32H41x/X305/X315 | 80 MHz |

  When `SYSCLK` is raised, the ADC divider must be re-selected, and this is the criterion. Note that **X035 is 6 to 8MHz, nearly an order of magnitude stricter than the other families**

Some rows have the maximum written as another symbol -- the `max` of `F_PCLK1` as `F_HCLK`. Not a number, but it is the very fact "PCLK1 does not exceed HCLK", so it is taken.

The display text comes from the English edition; min/typ/max/unit are confirmed when the two language editions agree. The series column is expanded through the datasheet → products join (`;`-separated).

The oscillator and ADC tables are on separate pages from the main table (6 kinds: HSI/LSI/external high-speed/external low-speed/crystal/ADC), and the extractor **walks all pages rather than stopping after finding one target table**. Moreover, **tables span pages, and the continuation page has no header row** (the ADC clock maximum row of CH32V003 is only on the page after the caption). If the column count is the same, the previous column layout is inherited for reading. As a side effect, other `F_*` on the same page (`F_prog` = flash programming clock, `F_max(IO)out` = maximum IO output frequency) also come in, but all of them are real frequency limits. Table inheritance (continuation rows with an empty symbol cell) is right for multi-condition rows but picks up the wrong symbol when a different parameter follows, so rows are rejected by **the fit of symbol, unit and value** (e.g. a row where an `F_*` carries a duty-cycle `%`). Rejected rows are listed at run time.

Of the rest of the electrical characteristics chapter, absolute maximum ratings are in `absolute_maximum_ratings.csv`, and current consumption, flash endurance (`t_RET`, `N_END`) and wake-up times are in this table. What is still missing is listed under "Not collected" above (survey notes in docs/extraction-survey.ja.md (Japanese)).

### `evt_examples.csv`

The list of examples bundled with EVT. Generated by `pipeline/build/build_evt_examples.py`. There are three bases: the two editions of the EVT catalog (`EVT/<name>_List_EN.txt` and its Chinese edition; the Chinese edition is GBK) and **the unpacked EVT tree itself**.

**confirmed means the example exists in the tree and at least one catalog edition lists it.** The two catalog editions are copies by the same author, so their agreement does not show that an example exists (in the 2026-11-13 revision both editions listed `WUIGUI`, which does not exist, and `AIoCHub`, which had been removed). reference rows are of two kinds, both facts on the document side:

- **Rows only in the catalog** (no `evt:tree` in basis): example names absent from the tree, spelling variations (`SDRAM-16bit` vs `SDRAM_16bit` on disk), removed examples.
- **Rows only in the tree** (basis is just `evt:tree`): examples not covered by any catalog entry. An example on disk is a directory with a `.wvproj`; when it is split per core (`V3F`/`V5F`, as on H417), its parent is taken. This catches groups the catalog names without listing their contents (GPIO on CH32L103, for example) and groups absent from the catalog (USBHS and others). Their description and `source` are empty.

**A catalog entry whose directory has no `.wvproj` anywhere beneath it is not kept as an example** (since 2026-11-18): documentation, schematic and library folders (`WCH-GUI-FLASH/DOC`, `Udisk_Lib`, `DOC_SCH_PCB`, `Tool_Manual`), folders holding only a text pointer elsewhere (`CherryUSB`, `DMA_MEM2PERIP`), and folders inside a project (PIOC `Asm`). An entry with no directory is judged by name (`DOC`, `*_Lib`). Both rows of a spelling pair remain (they cannot be matched mechanically). Groups absent from the catalog are also reported to stderr at generation time. Descriptions are taken from the English edition only; rows with a description only in the Chinese edition are left empty. The example count in each mirror README counts only rows present in the tree.

## Confirmation is "an overall judgement of the bases"

The confidence and basis columns follow the data columns in every table (in `index/columns.csv` their `role` is `provenance`). They are not split into a separate file so that data and metadata cannot drift apart structurally.

| `*_confidence` | Judgement |
|---|---|
| `confirmed` | Two or more independent bases agree, **or a person checked the content and recorded the basis** |
| `reference` | Only one basis, with neither corroboration nor contradiction. A reference value |
| `conflict` | Bases contradict each other. **Needs human judgement** |
| (empty) | The value is empty, so there is nothing to be confident about (the column's `empty` in `index/columns.csv` says why) |

**`conflict` is recorded per row, but the `!` marker in `basis` says which column is disputed.** `!evt-comment(fast_program_bytes=256)` on the CH32V103 row of `flash_geometry.csv` means the disagreement is about `fast_program_bytes` alone -- the other columns of that row are not in dispute. A consumer that fails closed on `conflict` should read the `!` marker before dropping a whole row.

**Confirmation is not limited to automation.** A throwaway script presents the relevant passages, a person cross-checks both language editions, and if confirmed, the basis is recorded in `curated/`. Core and ISA are done this way (`curated/series-facts.json`, checked 2026-08-18).

## Kinds of basis (basis notation)

| basis | Content | Treatment |
|---|---|---|
| `products:zh/en`, `ordering:zh/en` | Comparison table, ordering table. zh is the original, en the translation | Normal basis |
| `pin-table` | Lead count and GPIO count from the pin definition table (from candidates/) | **soft**: agreement pushes confidence up; disagreement is only recorded as `?pin-table` (the table extraction may drop rows) |
| `package-pdf:zh/en` | Body size and pitch from the table of contents of PACKAGE.PDF (package outline drawings) | Normal basis. Variant suffixes such as `QFN48X7_A` are looked up by the base name |
| `rule:pn-letter` | Second-to-last character of the part number = package type (T=LQFP etc.; 84+8 cases, no exceptions) | Check. A contradiction is conflict (`!` notation) |
| `rule:pn-temp-grade` | Last digit of the part number = temperature grade (6 = -40 to 85℃, 7 = -40 to 105℃; 32 cases stated, no exceptions) | Basis and check for temperature. Where the comparison table lists only the maximum, it goes to the check as `products:zh(max)`. Trailing 1 and 3 are out of scope |
| `rule:package-name` | The number in the package name = lead count | Basis and check for pin_count |
| `rule:part-number-structure` | The series is determined by the part number structure | Basis for series |
| `manual:…` | A basis a person checked and recorded (curated/) | Treated as confirmed |
| `measured:…` | A value read from real hardware by another repository, cited by document path and part number (`measured:ch32rv(docs/data-requests/measured/erased-read-2026-09-06.md, CH32V103R8T6)`) | Normal basis, but used **only where no WCH source states the value at all**. The columns that hold the RM's own wording stay empty; only the normalised column is filled |

**Rule not adopted**: the capacity code in the part number (8 = 64K etc.). Because the comparison table lists the maximum configuration for the V30x/H41x line, 24 of 92 cases disagree, so it does not hold as a rule.

## Notation differences absorbed

Unit words (`8-channel`↔`8路`), full-width symbols, temperature → two numbers, capacity → bytes (including removal of footnote `(2)`), dimensions sharing the package cell (`LQFP64M(10*10)`), wildcard columns (`C6x6`), expansion of abbreviated part numbers. **Without absorbing these, real differences get buried.**

## Known items to check

- **Package of CH32V004F6U1**: was a conflict between zh `QFN20L` / en `QFN20`, but a revision of the en datasheet corrected it to `QFN20L`, and regeneration resolved it by itself to confirmed with 4 bases agreeing in both languages (checked 2026-08-19)
- **CH32V203CCT6**: the 256K part listed in V205DS0. Counted as series=V203, but the design may be of the V205 (青稞V3B) line. Individual core description not yet checked
- **Core of CH32H415/H416**: reference, inferred from the H417 description (V5F+V3F dual core)

## Row order and column order

The rules are fixed so that regeneration or mid-file insertion keeps diffs local.

- **Row order**: in every table, simple ascending order of the row's identifier. families = `family`, series = `series`, products = `(part_number, family, datasheet)`. Since part_number alone does not guarantee uniqueness in products (the same part number may appear in several datasheets), rows are ordered by the identifier tuple
- **Column order**: important values from the left (identifier → specs → package details → source). Then the `*_confidence` block and the `*_basis` block in the same order
- **pins tables**: the row identifier is (part_number, pin, pad) / (part_number, pad, signal, route), in ascending order. The source `table` and `datasheet` are after the confidence and basis columns (meta side) as data for verification

## Images (currently unused)

The generated READMEs do not reference images. A mechanism to cut figures out of the datasheets was
prepared (`pipeline/extract/images/extract_images.py` / `tools/check_images.py`), but since the tuning of the cut-out
quality is not finished, the output is not placed in the mirror. Instead of pinout
figures, the README outputs a package → part number → datasheet correspondence table.

What was learned from the cut-outs (premises for resuming):

- Figure captions differ per datasheet in both placement and notation. Placement: above, below, inside, or side by side on one line (4 ways); notation: full part number, masked (`CH32V103Cx`), temperature grade omitted (`CH32V007K8U`), slash-joined (`CH32V303RxT6/CH32V303RCT7`) (4 ways)
- Text rotated 90 degrees has PDF coordinates that differ from the actual rendering, so the extent cannot be determined by coordinate calculation alone. The edges of the rendered image must be inspected and the area widened again
- Even for the same pinout there is a separate figure per part number, so the representative part number in the file name and the part number in the figure can differ (6 of 82)
- Some editions, such as CH32V407DS0, have pin numbers overlapping the footer rule

The series block diagrams (`system_*.png`) are not in the original datasheets; they come from WCH's product pages. 10 of the 27 series are hand-made, and 17 series are missing. `tools/build_system_figures.py` can generate the equivalent information from tables/ as SVG, but since the appearance is different, adoption is on hold.

## Generation

**The front door is `uv run pipeline/publish/regenerate.py --full`** — it runs
everything below in dependency order on structured-bundle input and finishes
with the checks (**about 12 minutes**; `regenerate.py` without `--full` is the fast
new-path-only variant). The list below is for regenerating one table at a time.
**Since 2026-09-10 no generator reads a PDF directly**, so each can be run as
it stands (every reader takes structured bundles; the only things that open a
PDF are the converter that builds the bundles and the figure renderer). Each
tool decides its output location in `pipeline/common/paths.py` (`--out <dir>` is an
override for testing). In order from the top.

```sh
uv run pipeline/build/build_all.py --jobs 1               # .cache/candidates/ (extraction candidates per part number; from bundles)
uv run pipeline/build/build_tables.py                    # catalog: families/series/products/packages/cores/documents  evidence: product_attributes/errata
uv run pipeline/extract/datasheet/extract_pin_tables.py                # pins/pin_functions (from bundles; takes a few minutes)
uv run pipeline/build/build_remap.py                     # remap_fields/remap_routes (from candidates)
uv run pipeline/extract/datasheet/build_operating_conditions.py  # operating_conditions (new path, bundle input; frozen base rows + A11 rows)
uv run pipeline/extract/datasheet/extract_absolute_maximum.py  # absolute_maximum_ratings (the absolute-maximum table only; a different fact from operating_conditions)
uv run pipeline/build/build_evt_examples.py              # evt_examples (from the EVT tree and catalog)
uv run pipeline/build/build_clock.py                     # clock_configs/clock_prescalers/clock_sources/clock_symbols/clock_init (from EVT)
uv run pipeline/build/build_systick.py                   # systick (from EVT's core_riscv.h)
uv run pipeline/build/build_pin_alternate.py             # pin_alternate (from EVT's AFIO structure and GPIO driver)
uv run pipeline/extract/rm/extract_memory.py         # memory_configs (the RM's code table + EVT's Link.ld, read from the bundles; seconds)
uv run pipeline/build/build_interrupts.py                # interrupts (from EVT's IRQn_Type enumeration and the startup vector table)
uv run pipeline/build/build_memory_map.py                # memory_map (from EVT's *_BASE and Link.ld ORIGIN)
uv run pipeline/extract/datasheet/extract_features.py   # features (datasheet functional-description headings, read from the bundles; seconds)
uv run pipeline/extract/rm/extract_timers.py         # timers (the RM's TIMx_CNT headings, read from the bundles; seconds)
uv run pipeline/extract/rm/extract_flash_geometry.py # flash_geometry (EVT flash driver + the RM's flash chapter, read from the bundles; seconds)
uv run pipeline/extract/rm/extract_opa_cmp_registers.py   # opa_cmp_registers (EVT headers + RM register tables, from bundles. Reads the whole RM; minutes)
uv run pipeline/extract/rm/extract_clock_enables.py       # clock_enables (EVT rcc.h + RM register tables, from bundles. Reads the whole RM; minutes)
uv run pipeline/extract/rm/extract_adc_triggers.py         # adc_triggers (EVT ADC header and the manual's EXTSEL/JEXTSEL descriptions; after register_fields)
uv run pipeline/extract/rm/extract_dac_triggers.py         # dac_triggers (EVT DAC header and the manual's TSEL1/TSEL2 descriptions; after register_fields)
uv run pipeline/extract/rm/extract_adc_dual_modes.py       # adc_dual_modes (EVT ADC header and the manual's DUALMOD descriptions; after register_fields)
uv run pipeline/extract/rm/extract_exti_lines.py           # exti_lines (the manual's EXTI interrupt mapping and EVT *_exti.h; after interrupts)
uv run pipeline/extract/rm/extract_opa_cmp_selects.py      # opa_cmp_selects (the manual's OPA/CMP field descriptions)
uv run pipeline/extract/rm/extract_timer_itr.py            # timer_itr (the manual's TIMx/GTPM internal trigger connection; after timers)
uv run pipeline/extract/datasheet/extract_pvd_levels.py    # pvd_levels (the datasheet's reset and voltage monitor table)
uv run pipeline/extract/datasheet/extract_adc_internal.py  # adc_internal (prose and electrical characteristics tables of both datasheet editions, read from the bundles; seconds)
uv run pipeline/extract/rm/extract_usbpd_plumbing.py      # usbpd_plumbing (after clock_enables. EVT headers + RM, from bundles)
uv run pipeline/extract/rm/extract_registers.py  # register_blocks/registers/register_fields + index/register_layouts (EVT headers + whole RM, from bundles; about 16 minutes). No cache -- a stale --rm-cache once rolled the canonical back to a pre-revision RM reading
uv run pipeline/extract/rm/extract_flash_program_method.py # flash_program_method (after register_fields, for ctlr_bit_names. EVT flash driver + RM flash chapter, from bundles)
uv run pipeline/extract/rm/extract_dma_requests.py   # dma_requests (DMA chapter grids of the RM zh/en, read from the bundles; seconds)
uv run pipeline/build/build_eval_boards.py               # eval_boards (from EVT's PUB/)
uv run pipeline/build/build_feature_tags.py              # index/features (from features + the comparison table. No PDF needed)
uv run pipeline/build/build_capabilities.py              # index/capabilities (from product_attributes. No PDF needed; before build_index, whose manifest hashes it)
uv run pipeline/build/build_conflicts.py                 # index/conflicts (every conflict mark in catalog/ and evidence/. No PDF needed; likewise before build_index)
uv run pipeline/build/build_sources.py                   # catalog/sources (editions of the mirror that was read. **Run as part of the full generation**)
uv run pipeline/build/build_evt_variants.py              # evt_variants (from the EVT device headers)
uv run pipeline/build/build_link_firmware.py             # link_firmware (from WCH's distribution)
uv run pipeline/extract/manual/extract_debug_data.py  # debug_data (defines in EVT debug.c + the QingKe manuals' hartinfo tables, read from the bundles; seconds)
uv run pipeline/extract/manual/extract_debug_wiring.py  # debug_wiring (WCH-Link manual wiring table + dual-support note; new path, bundle input)
uv run pipeline/extract/rm/extract_option_bytes.py  # option_bytes + option_byte_fields (RM option-bytes chapter; new path, bundle input)
uv run pipeline/build/build_device_ids.py                # device_id_addresses + device_ids (EVT DBGMCU_GetCHIPID and ChipID List)
uv run pipeline/extract/rm/extract_esig.py      # esig (the RM's electronic-signature table, both editions, from the bundles; seconds)
uv run pipeline/build/build_index.py                     # **index**: index/parts, pinout, routes, registers, register_map, dma, timers + manifest (seconds)
uv run pipeline/build/build_readme.py                    # generated/readme/*.md (README for each family)
uv run pipeline/extract/images/run_extract_images.py  # image/ in each repo (frozen tool via the source-hash gate; takes a few minutes)
uv run tools/check_images.py [--missing|--prune] # list of required images and check
uv run tools/check_tables.py                    # reference joins of all tables, index ⊆ evidence, manifest
uv run tools/check_counts.py                    # peripheral counts of the comparison table vs pin instance counts
uv run tools/check_docs.py                      # row counts and hole states claimed by the documents vs the tables
node tools/check_viewer.js                      # what pins.html shows (its script evaluated without a DOM)
uv run pipeline/extract/scan_errata.py                     # incremental errata check (exit code 1 on NEW)
uv run pipeline/build/build_tables.py --family CH32V006  # one family only
```
