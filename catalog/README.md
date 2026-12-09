# Catalog (catalog/)

[日本語](README.ja.md)

The tables that decide **what exists and what it is called** ([docs/data-layout.ja.md](../docs/data-layout.ja.md) (Japanese)).
The four key tables (`families`, `series`, `packages`, `cores`) are public, so they live in `index/`. `products` lives here and
is published as part of `index/parts.csv`; the tables of documents, mirrors and upstream tools (`documents`, `sources`,
`toolchains`) live here too.
Every other table joins on the names defined here -- family, series, part number, package, core, document, and mirror version. Adding or renaming a name propagates to every table, so it is done by
recording it in the [worklist](../docs/worklist.ja.md) (Japanese).

`products.csv` holds, in addition to identification (part number, series, family, package, the datasheet it is listed in),
the main specifications (flash, SRAM, GPIO count, temperature) obtained by cross-checking the comparison table against the
ordering table, **with per-column confidence and basis**. Consumers read it through [`index/parts.csv`](../index/README.md),
which carries every column of it.

`toolchains.csv` alone is not a key for the other tables: it records **the versions of the upstream tools** and joins nothing.

`pipeline/build/build_tables.py` generates products/packages/series/families/cores, `pipeline/build/build_documents.py`
generates documents, `pipeline/build/build_sources.py` generates sources, and `pipeline/build/build_toolchains.py` generates toolchains. For how to read confidence and basis, see
"Confirmation is an overall judgement of the bases" and "Kinds of basis" in [evidence/README.md](../evidence/README.md).

### `families.csv` -- top level

One row per family. Which series it contains, and which datasheets, reference manuals and EVTs apply. The document mapping is taken from `manifests/documents.json`, which is synchronised daily. Start here for the overall picture.

### `series.csv`

One row per series (CH32V006, CH32V203, ...). Holds the core and ISA, and only the values shared by every package under it. Values that vary by package are left empty, with an empty confidence, and go down to products.csv (**empty here does not mean unknown**: the Series table of the generated README lists every value the parts have instead, as `128K/256K`; 2026-08-27). **Series and datasheets are not one-to-one** (CH32V203CCT6 is listed in CH32V205DS0).

### `products.csv`

One row per orderable part number. Holds only product-specific values such as flash, GPIO count and temperature; **dimensions are looked up in packages.csv by package name**. `listed_as` is the abbreviation used in the comparison table (`CH32V208CB` -> `CH32V208CBU6`; the wildcard `C6x6` -> C6T6/C6U6).

**One part is here that no datasheet lists: `CH32V006K8U6`** (worklist F-76). WCH ships it -- the official
`CH32V006K8U6-EVT-R0` board, the EVT project files (`EVT/EXAM/APPLICATION/WUI/wui_demo.wvproj` and `.template`
declare `MCU=CH32V006K8U6`, and it is the only CH32V005/V006/V007 part number the whole EVT tree names), the EVT
device header comment, and probe-rs 0.32.0's target list -- but the comparison table and the ordering table print
only the 105C grade `K8U7`. Its row carries what said so: `part_number_basis` is `evt:project+silicon:wch-linke`
(the consumer measured chip ID `0x00600600`, flash 63488 and the UID on the board; see `curated/parts-measured.json`),
and the remaining columns come from **`rule:pn-temp-grade-sibling`** -- the part number differing only in the final
temperature-grade digit. Measured across the catalog, all five sibling pairs whose two digits are both grades agree
on every other column; the one pair that does not (`CH32M030C8U3`/`C8U7`) has `3`, which is a package variant and
not a grade, so the rule requires both digits to be grades. A row is never created from silicon alone: some WCH
document must name the part first.

The sibling's comparison-table attributes are copied too (`evidence/product_attributes`, basis
`rule:pn-temp-grade-sibling`, confidence `reference`), so `index/capabilities` and the peripheral columns of
`index/parts` can say "no USB" for these parts instead of nothing. The datasheets support this: CH32L103's notes say
the K8U7 "shares identical performance characteristics except for a broader operating temperature range" with the
K8U6 (the table leaving CAN FD blank for K8U7 is a cell omission).

**One exception, by the user's decision: `CH32V006F8U6`** (2026-12-08). No WCH document names it -- the
datasheet and WCH's product list print only `F8U7`, and the EVT writes the grade-less `CH32V006F8U`
(`CH32V006F8U-0x006206x0`) -- but it is sold under that name (WeAct Studio's "CH32V006F8U6 CoreBoard") and the
user chose not to have it written as `F8U7`. The bench chip reads chip ID `0x00620620`, which fits the EVT's F8U
ID. Its row is built like `K8U6`, from the sibling `F8U7` (`rule:pn-temp-grade-sibling`, temperature from the
grade digit), and `part_number_basis` says who named it: `listing:weact+manual:user+silicon:wch-linke`. The
decision and its reason are recorded in `curated/parts-declared.json`; a further exception goes there too, and only
on the user's explicit decision.

`flash_bytes` is **the region that executes with zero wait** (the amount that goes into `FLASH` in the linker script).
The CH32V303/305/307 datasheets have "Code FLASH（字节）480K" and "Flash（字节）256K" in
separate columns; the former is the whole program flash on the die, the latter is the zero-wait region.
When two columns map to the same field, **the more specific spelling is promoted** and
the loser is dropped into `product_attributes.csv` (480K is also a fact, so it is not deleted).
For parts that can be repartitioned, see `memory_configs.csv`.

**`flash_bytes` for CH32X305/X315 is 192K.** The comparison table has only one column, 480K, and
the split is in the footnote prose ("480KB闪存包含192KB的零等待程序运行区域").
Since the sentence states both the total and the zero-wait amount, the zero-wait side is taken from it
(480K remains in `product_attributes.csv` as `code_flash_bytes`).
All seven `Link.ld` files in the EVT are also based on 192K. CH32H41x does not fit this pattern --
the comparison-table column calls itself "非零等待Code FLASH", and **there is no FLASH that runs with zero wait**
(the zero-wait code region is in the ITCM on the SRAM side).

`sram_bytes`, conversely, **was underestimated**. The CH32H41x datasheet does not put the total in the table
but splits it into three rows: ITCM 128K, DTCM 256K, and a shared region of 512K. The total of 896KB
matches the body text stating a built-in SRAM total of 896 KB (F-15). The three rows are
kept in `product_attributes.csv`.

### `packages.csv`

The **master table**, one row per package name. Body size, pin pitch and lead count are attributes of the package, so they are normalised here and not carried in products. The basis is the aggregate of the ordering-table entries of every product, plus the tables of contents in both languages of PACKAGE.PDF (the package dimension drawings, mirrored in `WCH-common`), plus the digits in the package name. If a package of the same name claims different dimensions across families, it shows up as a conflict (currently 0). Every value is currently `confirmed`; for QFN12, QFN20L, QFN26C3 and QSOP24 no product table states the lead count, so it rests on the package name's digits agreeing with the pin definition table (`rule:package-name+pin-table`).

### `cores.csv`

One row per QingKe core. Holds the core's ISA specification (from the overview table in the core manual, confirmed in both languages) and which manual it is described in. The ISA in series.csv is the statement of the chip-side datasheet and expresses how the chip chose the optional implementation parts of the core (such as [M][B] on V3B), so it is a separate fact from the ISA in cores.csv.

### `documents.csv`

One row per document. Since a name like `CH32L103DS0.PDF` alone does not tell where it is, it holds **the original page (.html), the download URL and the mirror (GitHub raw) URL for Chinese and English respectively**, plus the version number. It is a complete catalog that also lists excluded documents with a `status`. Because the EVT (ZIP) archive itself is not placed on the mirror, the mirror URL points to the extracted tree.

### `sources.csv`

**Which version of the originals was read to generate this.** One row per family.

This repository does not hold the originals itself; it reads the PDFs and EVTs of
**separate git repositories (mirrors)** at `/home/mt/dev_wch/<FAMILY>/`. The mirrors are re-fetched from WCH
and committed/pushed by GitHub Actions every day at 15:07 UTC, so **the input moves on its own**.
Without recording the version, there is no way to tell whether a difference in the generated output was caused by

1. a change to the extraction code
2. an update to the mirror
3. someone forgetting to regenerate

`pipeline/build/build_all.py` produces no diff no matter how many times it is run when the input and the code are the same
(measured), so **as long as the version is recorded, a diff can be narrowed down to 1 or 3**.

**The generation time is not included.** Including it would change the rows on every run, and the very test
"a diff means something is wrong" would become unusable. Only the commit hash and the date carried by
that commit itself are recorded -- neither moves on re-execution.

`dirty` is a flag that the mirror had uncommitted changes; for rows where it is set,
**the commit hash does not describe what was read**. `tools/check_tables.py` fails on it.

This table is run as part of the series of runs that rebuild `evidence/`. It may be run after synchronising the mirrors,
either before or after generation, but **do not synchronise in the middle of generation**.


### `toolchains.csv` -- versions of the upstream tools

One row per file that MounRiver currently calls the latest: the IDE (MounRiver Studio), the RISC-V
toolchain (`MRS_Toolchain_*`) and the vendor chip-support packs -- the tools needed to build
ArduinoCore-CH32RV. `.github/workflows/toolchains.yml` refetches it weekly.

The versions are published only on <https://www.mounriver.com/download>, but that page is a Vue SPA
whose content comes from a public JSON API (`https://api.mounriver.com/mountriver/api/version/…`).
The docstring of `pipeline/build/build_toolchains.py` records which endpoint returns what.

| column | meaning |
|---|---|
| `kind` | `toolchain` (`MRS_Toolchain_*`) / `ide` / `ide-community` / `components` (vendor chip-support pack) |
| `edition` | For the IDE, the product line (`mrs1` / `mrs2` / `community`); for `components`, the **vendor** (`wch` and others). Empty for `toolchain` |
| `os` / `arch` | `windows`, `linux`, `macos` / `x86`, `x64`, `arm64`. The vocabulary is normalised here, not upstream's spelling (`MAC`, `X64`). Where upstream states no bits, it is taken from **the word in the file name** (empty when neither states it) |
| `version` | Upstream's version number. For `components` alone it is a running index (`verIndex`); the date of the artefact itself is in the file name |
| `file` | The distributed file name (`MRS_Toolchain_Linux_X64_V240.tar.xz`) |
| `size_bytes` | The size actually served (checked with a HEAD at generation time) |
| `released` | The date upstream lists |
| `download_api` | **The API that returns a URL.** Calling it yields a download URL valid at that moment |

**It holds no direct download URL.** Upstream's URLs are signed and **bound to the requesting IP**
(`?sign=…&from=<IP>`), so a URL copied into the table answers 403 from any other host. The table
carries the URL-returning API instead. A consumer does this:

```sh
curl -s "$(grep MRS_Toolchain_Linux catalog/toolchains.csv | cut -d, -f9)" | python3 -c 'import json,sys; print(json.load(sys.stdin)["result"])'
```

Confidence comes from two sources, the listing and the file store. `confirmed` = the listed file is
actually served (the signed URL resolves and HEAD answers 200; where upstream states a size, it
matches), `conflict` = the size served differs from the one listed, `reference` = listing only
(`--no-verify`).

**Older versions are not in the table** (it holds only what is current). For the IDE, upstream's
archive is printed by `uv run pipeline/build/build_toolchains.py --history`. For the toolchain, upstream's API
does not keep one.

Note this is a different thing from what the [worklist](../docs/worklist.ja.md) (Japanese) excludes --
the **per-chip support status** of toolchains. That would have to be transcribed by a person with no
way to detect staleness. This is upstream's own list of versions, refetched by machine every week,
and the run goes red when upstream breaks.


## Join keys across all tables

`tools/check_tables.py` mechanically checks that every reference can be joined. Single-column references (`check()` in that file):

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

References over several columns, and references that read a value inside a column:

```
pin_functions.(part_number, pad)                    → pins.(part_number, pad)
pinout.(part_number, pad, pin)                      → pins.(part_number, pad, pin)
pinout.(part_number, pad, route, signal)            → pin_functions.(the same 4-tuple; some rows take route from the RM grid instead)
pin_functions(route=af-N).(part_number, pad)        → pin_alternate.(family, pad)
remap_routes.(series, selector)                     → remap_fields.(series, selector)
remap_routes.value                                  → remap_fields.valid_values
register_blocks.(family, type) / registers.(family, type) → register_layouts.(family, type)
option_bytes (the OB block)                         → register_blocks.(family, block)
option_byte_fields.family                           → option_bytes.family
link_firmware_issues.(device, mcu)                  → link_firmware.(device, mcu)
clock_configs.(family, hpre|ppre1|ppre2)            → clock_prescalers.(family, field, divider)
clock_configs.(family, each symbol of pll|outside_rcc) → clock_symbols.(family, symbol)
clock_init.(family, function)                       → clock_configs (the configurations)
macro in clock_configs.condition / clock_sources.condition / interrupts.condition → evt_variants.(family, macro)
variant in dma_requests                             → evt_variants.(family, macro)
```

The derived index tables must also be contained in the evidence they come from (`pinout` and the conflicts are above or in `index/README.md`):

```
index/routes                                        → remap_routes
index/register_map.(family, block)                  → register_blocks
index/register_map.(family, type, register)         → registers
index/dma                                           → dma_requests
index/capabilities                                  → product_attributes
```

`tools/check_docs.py` checks that every `check()` reference in `tools/check_tables.py` appears in the first list, in both languages, so a new reference cannot be left out of this page.

The generator of each table is listed in `COLUMN_SOURCES` in `tools/check_tables.py` (the module that fixes the table's columns); `check_tables.py` also checks that every one of them runs in the order of `pipeline/publish/regenerate.py`. The run order is in [pipeline/README.md](../pipeline/README.md).
