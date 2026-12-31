#!/usr/bin/env python3
"""Normalise the pin-definition tables into product-level pins.csv / pin_functions.csv.

The bottom of the hierarchy families -> series -> products -> pins. Rows are
keyed by part_number, so they join products.csv (and through it series and
families) relationally -- the datasheet and table a row came from are kept only
as provenance, after the data columns.

    pins.csv           part_number, pin, pad: which pad sits on which lead
    pin_functions.csv  part_number, pad, signal, route: what the pad carries

A datasheet states each pinout once for a scope of products it names in the
caption ("CH32V103x8x6", "CH32V006 ... 除CH32V006F4U6以外", "TSSOP20(F8)"), so
one table's rows fan out to every product it covers. The resolution mirrors
what pipeline/build/build_all.py does for candidates: the product's column is found by
part number, then by package, and captions arbitrate when one package appears
in several tables.

Each language edition is read on its own and the readings compared; matching
absorbs the editions' drift in table numbering, column spelling and shared
columns. A fact both editions state is confirmed, one edition alone is
reference, and the same lead carrying different pads is a conflict.

読み手は `pipeline/extract/bundle_pages.py`（sha 照合つき。凍結 `tools/build_pins.py` の
移植＝退役 第10号）。表の解析は `pipeline/extract/datasheet/extract_pins.py`
（凍結 `tools/extract_pins.py` の移植）。datasheet は目録（`index/products.csv` の
`datasheet` 欄）で引き、bundle 名は `<stem>.<lang>`。

列の手当て（`curated/pin-table-columns.json`）は凍結 `build_all.curated_columns()` が
読んでいたのと同じファイルを直接読む——`build_all` を import すると PDF 直読みの
凍結tool を新経路に引き込むことになるので、JSON を読むだけの3行はこちらに持つ。

Usage:
    uv run pipeline/extract/datasheet/extract_pin_tables.py --out tables [--family CH32V003]
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "pipeline" / "common"))
sys.path.insert(0, str(REPO / "pipeline" / "build"))
sys.path.insert(0, str(REPO / "pipeline" / "extract"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bundle_pages  # noqa: E402
import extract_pins  # noqa: E402
import paths  # noqa: E402

MIRRORS = Path("/home/mt/dev_wch")
# 凍結 `build_all.curated_columns()` と同じファイル（列の手当て。人が書いた台帳）。
CURATED_COLUMNS = REPO / "curated" / "pin-table-columns.json"


def curated_columns() -> dict:
    if not CURATED_COLUMNS.exists():
        return {}
    return json.loads(CURATED_COLUMNS.read_text(encoding="utf-8"))

PIN_COLUMNS = ["part_number", "pin", "pad", "kind", "type", "confidence", "basis", "table", "datasheet"]
FUNCTION_COLUMNS = ["part_number", "pad", "signal", "route", "confidence", "basis", "table", "datasheet"]

SERIES_TOKEN = re.compile(r"CH32[A-Z0-9x]+")
FOOTNOTE = re.compile(r"[（(]\d+[)）]")


def pin_key(value) -> tuple:
    """Leads sort numerically; non-numeric pins (the exposed pad) sort after."""
    try:
        return (0, int(value), "")
    except (TypeError, ValueError):
        return (1, 0, str(value))


def table_number(label: str) -> str:
    return re.sub(r"[^0-9-]", "", label)


def canon_variant(name: str) -> str:
    """One spelling for one column: QFN48×7 and QFN48X7, QFN28(6) and QFN28."""
    return FOOTNOTE.sub("", name.replace("×", "X")).strip().upper()


# **機能列の役目を版面の見出しどおりに直す台帳**（`curated/pin-table-columns.json` の
# `function_column`）。見出しが列の役目を決めるので、版が見出しを取り違えると同じセルが
# 版ごとに違う route になる——`CH32H417DS0` の `Table 2-1-3`（CH32H415）は機能列が1つしか
# 無く、中文版は `引脚功能（2）`（＝pin function）、英語版は `Remapping function(3)` と刷る。
# **セルの中身は両版で1字も違わない**（`ADC_IN0/OPA3_OUT0/TIM2_CH1_ETR(AF1)/…`）。
# 同じ文書の 2-1-1・2-1-2 は同じ内容を `引脚功能(2)`／`Pin function(2)` の列に置き、
# 脚注も (2) が pin function・(3) が重映射なので、**英語版の見出しが誤り**と裁定した
# （2026-09-15。両版の版面を pypdfium2 で描画して確認）。直さないと H415 の
# アナログ系45機能が en 側だけ route 無しになり、両版が食い違う行として並ぶ。
# 全corpus実測: 機能列が `remap` だけの pin 表は**この1表だけ**（64表中）。
def retitle_function_column(layout: dict, override: dict, bundle: str,
                            label: str) -> None:
    """台帳が言うなら、1つしかない機能列の役目を付け替える。"""
    role = override.get("function_column")
    if not role:
        return
    others = [k for k in ("default", "remap") if k in layout]
    if role in layout:
        # 既にその役目の列が在る＝台帳が要らない表。**黙って通さない**——台帳の
        # 書き間違い（別の表を名指した、資料が直った）はここで言う。
        print(f"{bundle} {label}: function_column={role} は既に在る"
              f"（機能列 {others}）——台帳の行が要らなくなっていないか",
              file=sys.stderr)
        return
    if len(others) != 1:
        print(f"{bundle} {label}: function_column={role} は当たらなかった"
              f"（機能列 {others}）", file=sys.stderr)
        return
    layout[role] = layout.pop(others[0])


def read_edition(bundle: str, document: str) -> tuple[dict, dict, dict]:
    """One edition's pin tables.

    Returns (columns, functions, titles):
        columns:   {(tkey, canon variant): {"table", "variant", "pins": {(pin, pad): kind}}}
        functions: {(tkey, pad): {(signal, route)}}
        titles:    {tkey: (printed table number, caption title)}
    tkey names the table by the series in its caption (with an ordinal, one
    series can have several pin tables) so the editions pair despite numbering.
    """
    columns: dict = {}
    functions: dict = collections.defaultdict(set)
    titles: dict = {}
    overrides = curated_columns().get(document, {})
    ordinal: collections.Counter = collections.Counter()
    # 表は先に全部読む。**名前の語彙は datasheet 単位**で、番号表でしか綴られない
    # 名前と説明表でしか綴られない名前があるため（extract_pins.resplit）。
    parsed: list[tuple[str, str, list, list, dict]] = []
    pages = list(bundle_pages.pages(bundle))
    caps = extract_pins.captions(pages)
    seen: set[str] = set()
    for i, (label, title, _) in enumerate(caps):
        if not any(t in title.lower() for t in extract_pins.PIN_TABLE_TITLE) \
                or label in seen:
            continue
        seen.add(label)
        stop = extract_pins.next_caption(caps, i)
        rows, variants, layout = extract_pins.find_pin_tables(pages, label, stop)
        fixed = overrides.get(label, {}).get("columns")
        if fixed:
            # The curated list is authoritative; the parser only found where
            # the columns are, not always what they are called.
            variants = fixed + variants[len(fixed):]
        retitle_function_column(layout, overrides.get(label, {}), bundle, label)
        parsed.append((label, title, rows, variants, layout))
    # **pad 欄を先に直す。** 折り返しを読み落とした `PC14-` を同じ版の他の表の
    # 綴りへ寄せる（`extract_pins.complete_truncated_pads`）。機能は pad をキーに
    # 帰属させるので、語彙と機能を作る前にやる必要がある。
    for note in extract_pins.complete_truncated_pads(
            [(r, lay) for _, _, r, _, lay in parsed]):
        print(f"{document}: {note}", file=sys.stderr)
    spelled = extract_pins.datasheet_names([(r, lay) for _, _, r, _, lay in parsed])
    for label, title, rows, variants, layout in parsed:
        m = re.search(r"CH32[A-Z0-9]+", title)
        token = m.group(0) if m else table_number(label)
        tkey = (token, ordinal[token])
        ordinal[token] += 1
        titles[tkey] = (table_number(label), title)
        for variant in variants:
            if not variant or variant == "-":
                continue
            try:
                pins, _ = extract_pins.pins_for(rows, variants, layout, variant,
                                                spelled)
            except Exception:  # noqa: BLE001
                continue
            # A heading may stack the packages that share one numbering
            # column ("LQFP48/QFN48X7"); the other edition may give each its
            # own column, so it is registered once per package it names.
            for component in (v.strip() for v in variant.split("/")):
                if not component:
                    continue
                cell = columns.setdefault((tkey, canon_variant(component)),
                                          {"table": table_number(label),
                                           "variant": component, "pins": {}})
                for p in pins:
                    # Both the normalised kind and the datasheet's own type
                    # notation ("I/O/A", "I/O/FT"), which carries the 5V
                    # tolerance and analogue capability the kind flattens.
                    cell["pins"][(p["number"], p["pad"])] = (
                        p.get("kind") or "", p.get("_pin_type", ""))
                # **機能は封装の列ごとに帰属させる。** 同じ pad が封装別の行に
                # 分かれることがあり（CH32X035 の PC3 は QSOP28/TSSOP20 の行に
                # だけ `RST` を持つ）、(表, pad) で union すると **その封装に
                # 無い機能が全封装に付く**（worklist の F-40。原典検証で発覚）。
                # `pins_for` は封装ごとに正しい行だけを返しているので、
                # ここで潰さなければよい。
                for p in pins:
                    for f in p.get("functions", []):
                        functions[(tkey, canon_variant(component), p["pad"])].add(
                            (f.get("signal") or "", f.get("route") or ""))
    return columns, dict(functions), titles


def unavailable_usarts(text: str) -> dict[str, set[str]]:
    """Explicit, unconditional USART exclusions for a fully named part.

    Shared pin-mux tables also print signals for peripherals that a part's
    resource-table notes exclude. Do not infer exclusions from a unit count.

    >>> unavailable_usarts('CH32V407KEU6 芯片不支持 USART4、USART6、USART10。') == {'CH32V407KEU6': {'USART4', 'USART6', 'USART10'}}
    True
    >>> unavailable_usarts('CH32V407KEU6 芯片支持 USART4、USART6、USART10。')
    {}
    >>> unavailable_usarts('CH32V407 芯片不支持 USART4。')
    {}
    """
    pattern = (r"\b(CH32[A-Z]\d{3}[A-Z][A-Z0-9][A-Z][A-Z0-9])\s*芯片不支持\s*"
               r"(USART\d+(?:\s*[、,，]\s*USART\d+)*)\s*[。.]")
    excluded: dict[str, set[str]] = collections.defaultdict(set)
    for part, peripherals in re.findall(pattern, text):
        excluded[part].update(re.findall(r"USART\d+", peripherals))
    return dict(excluded)


def reset_pins(text: str) -> list[tuple[str, str]]:
    """データシートの注が言う、型番ごとのリセット端子 [(名前の頭, pad)]。

    CH32V006 の pin 表は NRST を PA7・PC5・PD7 の3本に並べるが、注は「リセット端子は
    品種ごとに1本」と言う（2026-11-06、[core]・[oep] の実機確認つきの指摘）。名前の末尾の
    温度グレード（K8U**7**）は外す——グレードで配置は変わらず、K8U6 も PA7 がリセット
    として効き、PD7 は普通の GPIO だった（oep-bench dccc684）。「其余」の項は `*` を付けた
    series の頭で返し、先に名前の挙がった型番より後に効く。

    >>> reset_pins("注5：对于CH32V006K8U7芯片，PA7为复位引脚；对于CH32V006E8R和CH32V005E6R6芯片，PC5为复位引脚；对于其余CH32V006和CH32V005芯片，PD7为复位引脚。")
    [('CH32V006K8U', 'PA7'), ('CH32V006E8R', 'PC5'), ('CH32V005E6R', 'PC5'), ('CH32V006*', 'PD7'), ('CH32V005*', 'PD7')]
    >>> reset_pins("Note 5: For CH32V006K8U7 chip, PA7 is the reset pin; for CH32V006E8R and CH32V005E6R6 chips, PC5 is\\nthe reset pin; for the rest of CH32V006 and CH32V005 chips, PD7 is the reset pin.")
    [('CH32V006K8U', 'PA7'), ('CH32V006E8R', 'PC5'), ('CH32V005E6R', 'PC5'), ('CH32V006*', 'PD7'), ('CH32V005*', 'PD7')]
    >>> reset_pins("PD7、PA7 和 PC5 作为复位引脚时，默认开启上拉电阻")
    []
    """
    out: list[tuple[str, str]] = []
    name = r"CH32[A-Z]\d{3}[A-Z0-9]*"
    found = re.findall(rf"对于(其余)?({name}(?:和{name})*)芯片，(P[A-Z]\d+)为复位引脚",
                       re.sub(r"\s+", "", text))
    found += [(rest, names.replace(" and ", "和"), pad) for rest, names, pad in re.findall(
        rf"[Ff]or (the rest of )?({name}(?: and {name})*) chips?, (P[A-Z]\d+) is the reset pin",
        re.sub(r"\s+", " ", text))]
    for rest, names, pad in found:
        for name in names.split("和"):
            if rest:
                out.append((name + "*", pad))
            else:
                out.append((re.sub(r"(?<=[A-Z])[167]$", "", name), pad))
    return out


def reset_pad_for(part: str, rules: list[tuple[str, str]]) -> str | None:
    """名前の挙がった項を先に、「其余」の項を後に当てる。

    >>> rules = [('CH32V006K8U', 'PA7'), ('CH32V006E8R', 'PC5'), ('CH32V006*', 'PD7')]
    >>> [reset_pad_for(p, rules) for p in ('CH32V006K8U6', 'CH32V006E8R7', 'CH32V006F8P7', 'CH32V007E8R6')]
    ['PA7', 'PC5', 'PD7', None]
    """
    for name, pad in rules:
        if not name.endswith("*") and part.startswith(name):
            return pad
    for name, pad in rules:
        if name.endswith("*") and part.startswith(name[:-1]):
            return pad
    return None


def expand_grades(columns: dict, functions: dict, other: dict) -> None:
    """温度の桁を省いた見出しを、もう片方の版が書き分けた型番へ広げる（その場で書き換える）。

    `V007E8R` は `V007E8R6` と `V007E8R7` の両方を指す（番号は同じ）。片方の版だけが
    書き分けると鍵が合わず、同じ列どうしが照合されない。もう片方の版に同じ見出しが
    無く、桁を足した見出しがあるときだけ広げる。

    >>> t = ("CH32V007", 0)
    >>> cols = {(t, "V007E8R"): {"variant": "V007E8R"}}; fns = {(t, "V007E8R", "PA1"): {("TIM", "")}}
    >>> expand_grades(cols, fns, {(t, "V007E8R6"): {}, (t, "V007E8R7"): {}})
    >>> sorted(k[1] for k in cols), sorted(k[1] for k in fns)
    (['V007E8R6', 'V007E8R7'], ['V007E8R6', 'V007E8R7'])
    """
    for tkey, name in list(columns):
        if (tkey, name) in other or not re.fullmatch(r"(?:CH32)?[A-Z]\d{3}[A-Z][0-9A-Z][A-Z]", name):
            continue
        graded = [k for k in other if k[0] == tkey and re.fullmatch(re.escape(name) + r"\d", k[1])
                  and k not in columns]
        if not graded:
            continue
        cell = columns.pop((tkey, name))
        pads = [(k[2], functions.pop(k)) for k in list(functions) if k[:2] == (tkey, name)]
        for key in graded:
            columns[key] = {**cell, "variant": key[1], "pins": dict(cell.get("pins", {}))}
            for pad, found in pads:
                functions[(*key, pad)] = set(found)


def pair_leftovers(zh: dict, en: dict) -> dict[tuple, tuple]:
    """Pair unique full part names across captions, then package leftovers.

    A full part name survives an edition splitting one table by series. A
    package name does not identify that scope, so it pairs only within a table.
    CH32V208's zh heading says LQFP64M where the en image says LQFP64; with every
    other column already paired, the two leftovers can only be each other.

    >>> zh_key = (("CH32V467", 0), "CH32V467RET6")
    >>> en_key = (("CH32V407", 0), "CH32V467RET6")
    >>> pair_leftovers({zh_key: {}}, {en_key: {}}) == {en_key: zh_key}
    True
    >>> pair_leftovers({(("A", 0), "QFN32"): {}}, {(("B", 0), "QFN32"): {}})
    {}
    >>> pair_leftovers({zh_key: {}, (("OTHER", 0), zh_key[1]): {}}, {en_key: {}})
    {}
    """
    remap: dict[tuple, tuple] = {}
    # A revised edition can split a combined pin table by series. A full
    # part number still identifies its column across that caption change;
    # package names alone cannot establish the same scope.
    unpaired_zh, unpaired_en = zh.keys() - en.keys(), en.keys() - zh.keys()
    for variant in {key[1] for key in unpaired_zh} & {key[1] for key in unpaired_en}:
        if not re.fullmatch(r"CH32[A-Z]\d{3}[A-Z][A-Z0-9][A-Z][A-Z0-9]", variant):
            continue
        left = [key for key in unpaired_zh if key[1] == variant]
        right = [key for key in unpaired_en if key[1] == variant]
        if len(left) == len(right) == 1:
            remap[right[0]] = left[0]
    by_table_zh = collections.defaultdict(list)
    by_table_en = collections.defaultdict(list)
    for tkey, cvar in (zh.keys() - en.keys()) - set(remap.values()):
        by_table_zh[tkey].append(cvar)
    for tkey, cvar in (en.keys() - zh.keys()) - set(remap):
        by_table_en[tkey].append(cvar)
    for tkey in by_table_zh.keys() & by_table_en.keys():
        if len(by_table_zh[tkey]) == 1 and len(by_table_en[tkey]) == 1:
            remap[(tkey, by_table_en[tkey][0])] = (tkey, by_table_zh[tkey][0])
    return remap


def merge_cells(zh: dict, en: dict, remap: dict | None = None) -> dict:
    """Cross-edition judgement per (tkey, cvar): {(pin, pad): (kind, conf, basis)}."""
    for old, new in (pair_leftovers(zh, en) if remap is None else remap).items():
        en[new] = en.pop(old)
        if old[1] != new[1]:
            en[new]["renamed_from"] = en[new]["variant"]
    merged: dict = {}
    for key in sorted(set(zh) | set(en)):
        zh_cell, en_cell = zh.get(key, {}), en.get(key, {})
        zh_pins, en_pins = zh_cell.get("pins", {}), en_cell.get("pins", {})
        renamed = en_cell.get("renamed_from")
        en_tag = f"pin-table:en({renamed})" if renamed else "pin-table:en"
        zh_by_pin = collections.defaultdict(set)
        en_by_pin = collections.defaultdict(set)
        for (pin, pad) in zh_pins:
            zh_by_pin[pin].add(pad)
        for (pin, pad) in en_pins:
            en_by_pin[pin].add(pad)
        cell = {"table": zh_cell.get("table") or en_cell.get("table"),
                "variant": zh_cell.get("variant") or en_cell.get("variant"),
                "pins": {}}
        for (pin, pad) in set(zh_pins) | set(en_pins):
            in_zh, in_en = (pin, pad) in zh_pins, (pin, pad) in en_pins
            if in_zh and in_en:
                conf, basis = "confirmed", f"pin-table:zh+{en_tag}"
            elif in_zh and pin in en_by_pin and not (en_by_pin[pin] & zh_by_pin[pin]):
                other = ",".join(sorted(en_by_pin[pin]))
                conf, basis = "conflict", f"pin-table:zh+!pin-table:en(pad={other})"
            elif in_en and pin in zh_by_pin and not (zh_by_pin[pin] & en_by_pin[pin]):
                continue  # the zh side of this contradiction carries the row
            elif in_zh:
                conf, basis = "reference", "pin-table:zh"
            else:
                conf, basis = "reference", en_tag
            kind, raw = zh_pins.get((pin, pad)) or en_pins.get((pin, pad), ("", ""))
            cell["pins"][(pin, pad)] = (kind, raw, conf, basis)
        merged[key] = cell
    return merged


def pair_dissent(only_zh: set, only_en: set) -> list[tuple[tuple, tuple, str]]:
    """片版だけの機能を対にする——**同じ pad で両版が違うことを言っている**組。

    **signal を先に合わせる。** 機能の identity は名前のほうで、AF 番号はその値だから
    ——`CH32H417DS0` の中文版 V1.9 は `PE14` の `LTDC_CLK` を AF13→AF14、`SDRAM_A3` を
    AF14→AF15 と**それぞれ1つずつ繰り上げた**（挿入ではない。両版のセルを読んで確認）。
    route を先に見ると、zh の `LTDC_CLK(AF14)` が en の `SDRAM_A3(AF14)` と当たって
    「AF14 の機能名が変わった」という**在りもしない食い違い**になる。
    名前で当たらないものだけ route で当てる（`PB13` の af-11 は zh `QSPI2_SIOX2`・
    en `QSPI2_SIOX0` で、名前では当たらない）。

    >>> pair_dissent({("LTDC_CLK", "af-14")}, {("LTDC_CLK", "af-13")})
    [(('LTDC_CLK', 'af-14'), ('LTDC_CLK', 'af-13'), 'route')]
    >>> pair_dissent({("QSPI2_SIOX2", "af-11")}, {("QSPI2_SIOX0", "af-11")})
    [(('QSPI2_SIOX2', 'af-11'), ('QSPI2_SIOX0', 'af-11'), 'signal')]
    >>> pair_dissent({("A", "af-1")}, {("B", "af-2")})
    []
    """
    pairs = []
    left_zh, left_en = set(only_zh), set(only_en)
    for index, field in ((0, "route"), (1, "signal")):
        for fn in sorted(left_zh):
            same = [o for o in left_en if o[index] == fn[index]]
            # **1つに決まるときだけ採る。** 候補が複数なら、どちらの行の話かを
            # 決める根拠が無い（推測になる）ので片版の `reference` のまま残す。
            if len(same) != 1:
                continue
            left_zh.discard(fn)
            left_en.discard(same[0])
            pairs.append((fn, same[0], field))
    return pairs


def merge_function_sets(zh: dict, en: dict) -> dict:
    """Cross-edition judgement per (tkey, cvar, pad): {(signal, route): (conf, basis)}."""
    merged: dict = {}
    for key in set(zh) | set(en):
        zh_set, en_set = zh.get(key, set()), en.get(key, set())
        entry = {}
        for fn in zh_set & en_set:
            entry[fn] = ("confirmed", "pin-table:zh+pin-table:en")
        # **同じ pad で両版が違うことを言っている組は `conflict`。** 出すのは原典
        # （中文版）の読みで、英語版の言い分は `basis` に `!` 付きで残す——資料が
        # 食い違っているので、どちらかを黙って捨てない。全corpus実測（2026-09-15）:
        # 27組で全部 `CH32H417DS0`（英語版がまだ改版されていないため）。中文版が
        # 正しいことは版面で裏が取れる——英語版のままだと `QSPI2_SIOX0` が `PB11` と
        # `PB13` の**両方**に af-11 で載る（zh なら PB11〜PB14 が SIOX0〜3 の連番）。
        only_zh, only_en = zh_set - en_set, en_set - zh_set
        paired_en = set()
        for fn, other, field in pair_dissent(only_zh, only_en):
            said = other[0] if field == "signal" else other[1]
            entry[fn] = ("conflict",
                         f"pin-table:zh+!pin-table:en({field}={said})")
            only_zh = only_zh - {fn}
            paired_en.add(other)
        for fn in only_zh:
            entry[fn] = ("reference", "pin-table:zh")
        for fn in only_en - paired_en:
            entry[fn] = ("reference", "pin-table:en")
        merged[key] = entry
    return merged


def variant_package(variant: str, catalogued: list[tuple[str, str]]) -> str | None:
    """The package of the part number a column heading names, or None if unclear.

    A heading is the tail of a part number (`V006K8U7`), sometimes with the
    temperature grade dropped so it stands for both (`V006E8R`). Both grades of
    one variant share a package, so an ambiguous heading still yields one answer.
    """
    packages = {pkg for part, pkg in catalogued
                if part.upper().endswith(variant)
                or part.rstrip("0123456789").upper().endswith(variant)}
    return packages.pop() if len(packages) == 1 else None


def resolve(part: str, package: str, cells: dict, titles: dict,
            catalogued: list[tuple[str, str]] = ()) -> tuple | None:
    """The (tkey, cvar) column that defines this product's pins.

    The same ladder build_all.choose_column climbs: a column named after the part
    itself wins; otherwise the package name finds the column and the captions
    arbitrate when several tables print that package.

    A last rung catches the part the datasheet's own tables never name -- today
    only `CH32V006K8U6`, which WCH ships and declares in the EVT but left out of
    the comparison table (worklist F-76). Its table is captioned for the whole
    series (`CH32V006引脚定义（除CH32V006F4U6以外）`), so the pins are stated; only
    the per-package column happens to be headed by the 105C grade `V006K8U7`.
    The rung looks up the package of each heading's own part number and takes the
    column when exactly one matches and the caption does not exclude this part.
    """
    bare = part[4:] if part.startswith("CH32") else part
    for key, cell in cells.items():
        v = cell["variant"].upper()
        if v == part or part.endswith(v) or part.rstrip("0123456789").endswith(v) \
                or (len(bare) >= 5 and bare in v):
            return key
    want = canon_variant(package) if package else None
    matches = [k for k in cells if want and k[1] == want]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        allowed = [k for k in matches if extract_pins.scope_allows(part, titles.get(k[0], []))]
        if len(allowed) == 1:
            return allowed[0]
        undecided = [k for k in matches
                     if extract_pins.scope_allows(part, titles.get(k[0], [])) is None]
        if len(undecided) == 1:
            return undecided[0]
    # 見出しが封装ではなく代表の型番で名乗る表では、上の段は空振りする。
    # **その見出しの型番の封装**で引き直す。表題がこの型番を除外していないことが条件。
    by_heading = [k for k, cell in cells.items()
                  if variant_package(cell["variant"].upper(), catalogued) == package
                  and extract_pins.scope_allows(part, titles.get(k[0], [])) is not False]
    if len(by_heading) == 1:
        return by_heading[0]
    return None


def load_products(family_filter: str | None) -> dict:
    """products.csv rows grouped by (family, datasheet): [(part, package)]."""
    grouped: dict = collections.defaultdict(list)
    with paths.table("products").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if family_filter and row["family"] != family_filter:
                continue
            grouped[(row["family"], row["datasheet"])].append(
                (row["part_number"], row["package"]))
    return grouped


def write_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def apply_grid_corrections(fn_rows: list[dict]) -> list[dict]:
    """RM の格子が pin 表の remap 値と食い違う行に、格子の値を basis で並べる。

    **値は書き換えない。** この表は証拠（資料が何と書いているか）なので、pin 表の
    値を残し、`conflict` にして basis に `!rm-remap-grid(route=remap-N)` を並べる。
    格子を採るのは索引の側（`index/pinout.csv`。pipeline/build/build_index.py）。

    CH32V103 の pin 表は `TIM3_CH1_1` を PB4 と PC6 の**両方**に書くが、RM の
    格子（表10-12）は PB4=2・PC6=3 で、値1はそもそも定義されていない
    ——`TIM3_REMAP=1` と書いてもどちらの pad にも出ない（worklist の F-27）。
    `build_candidate` は格子が同じ (signal, pad) を別の値で名指しするときだけ
    格子を採り、candidates/ に `_value_from_grid` の印と pin 表の元の値を残す。

    このツールは PDF を直接読むのでその判断を持っていない。**candidates を
    読んで同じ訂正を適用する**（candidates が無い型番はそのまま——生成順は
    build_all → build_pins。tables/README.ja.md の実行手順）。訂正した行は
    両出所の食い違いなので confidence を conflict にし、basis に両論を残す。
    """
    corrections: dict[str, dict] = {}

    def table_for(part: str) -> dict:
        if part not in corrections:
            found: dict = {}
            path = paths.CANDIDATES / f"{part.lower()}.json"
            if path.exists():
                data = json.loads(path.read_text(encoding="utf-8"))
                for pin in data.get("pins", []):
                    for fn in pin.get("functions", []):
                        if fn.get("_suffix_not_value"):
                            # 接尾辞が値でない datasheet（CH32V103DS0）。pin 表は「remap して
                            # いる」としか言わないので食い違いではない。格子が置く値を並べる。
                            routes = fn.get("_grid_routes_all") or []
                            if routes != [fn["_pin_table_route"]]:
                                found[(pin["pad"], fn["signal"], fn["_pin_table_route"])] = (
                                    "also", ";".join(routes))
                        elif fn.get("_value_from_grid"):
                            # 格子が値を2つ以上に置くことがある（V103 の PB10 TIM2_CH3 は
                            # 値2と3）。`;` で並べる（build_index が1行ずつに開く）。
                            found[(pin["pad"], fn["signal"],
                                   f"remap-{fn['_value_in_pin_table']}")] = ";".join(
                                fn.get("_grid_routes") or [fn["route"]])
            corrections[part] = found
        return corrections[part]

    flagged = 0
    for row in fn_rows:
        route = table_for(row["part_number"]).get(
            (row["pad"], row["signal"], row["route"]))
        if isinstance(route, tuple):
            row["basis"] = f"{row['basis']}+rm-remap-grid(route={route[1]})"
            continue
        if route:
            row["confidence"] = "conflict"
            row["basis"] = f"{row['basis']}+!rm-remap-grid(route={route})"
            flagged += 1
    if flagged:
        print(f"RMの格子と remap 値が食い違う行（値は pin 表のまま）: {flagged} 行", file=sys.stderr)
    return fn_rows


def apply_measured(fn_rows: list[dict], facts: list[dict]) -> None:
    """curated/pin-functions-measured.json の実測を、版が食い違う行の basis に足す。

    **値も確度も変えない**（資料の食い違いは残る）。当たる行が無ければ止まる——資料が
    改版されて食い違いが解けたら、その項目は役目を終えている。

    >>> row = {"datasheet": "A.PDF", "pad": "PC1", "signal": "S", "route": "af-6",
    ...        "confidence": "conflict", "basis": "pin-table:zh+!pin-table:en(route=af-7)"}
    >>> fact = {"datasheet": "A.PDF", "pad": "PC1", "signal": "S", "route": "af-6", "part": "P",
    ...         "method": "af-sweep", "date": "2026-12-31", "record": "R"}
    >>> apply_measured([row], [fact]); row["basis"]
    'pin-table:zh+measured:2026-12-31(P;af-sweep;R)+!pin-table:en(route=af-7)'
    >>> apply_measured([], [fact])
    Traceback (most recent call last):
    SystemExit: pin-functions-measured.json: A.PDF PC1 S af-6 に当たる conflict の行が無い
    """
    for fact in facts:
        key = [fact[c] for c in ("datasheet", "pad", "signal", "route")]
        hits = [r for r in fn_rows if r["confidence"] == "conflict"
                and [r[c] for c in ("datasheet", "pad", "signal", "route")] == key]
        if not hits:
            raise SystemExit(f"pin-functions-measured.json: {' '.join(key)} に当たる conflict の行が無い")
        term = f"measured:{fact['date']}({fact['part']};{fact['method']};{fact['record']})"
        for row in hits:
            head, mark, dissent = row["basis"].partition("+!")
            row["basis"] = f"{head}+{term}{mark}{dissent}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=None, help="override the output directory (tests)")
    ap.add_argument("--family")
    args = ap.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)

    products = load_products(args.family)
    pin_rows: list[dict] = []
    fn_rows: list[dict] = []
    unresolved: list[str] = []
    for (family, datasheet) in sorted(products):
        editions = {}
        excluded: dict[str, set[str]] = collections.defaultdict(set)
        scope_basis: dict[str, list[str]] = collections.defaultdict(list)
        resets: dict[str, list[tuple[str, str, int]]] = collections.defaultdict(list)
        for lang in ("zh", "en"):
            bundle = f"{Path(datasheet).stem}.{lang}"
            has = (bundle_pages.BUNDLES / bundle / "manifest.json").exists()
            try:
                editions[lang] = (read_edition(bundle, datasheet) if has
                                  else ({}, {}, {}))
            except Exception as exc:  # noqa: BLE001
                print(f"{family}/{datasheet} {lang}: 読めません {exc}", file=sys.stderr)
                editions[lang] = ({}, {}, {})
            if has:
                # リセット端子の注は pin 表の下にあるので、全ページを読む。
                for page, text in bundle_pages.texts(bundle):
                    if (rules := reset_pins(text)):
                        resets[lang].append((rules, page))
                for page, text in bundle_pages.texts(bundle, 10):
                    for part, peripherals in unavailable_usarts(text).items():
                        excluded[part].update(peripherals)
                        names = ",".join(sorted(peripherals, key=lambda unit: int(unit[5:])))
                        scope_basis[part].append(
                            f"resource-scope:{datasheet}:{lang}(p.{page};unsupported={names})")
        # 列の対応（zh LQFP64M ↔ en LQFP64）は封装ごとの機能にも同じに効く。
        expand_grades(*editions["zh"][:2], editions["en"][0])
        expand_grades(*editions["en"][:2], editions["zh"][0])
        remap = pair_leftovers(editions["zh"][0], editions["en"][0])
        en_functions = {
            (*remap.get((key[0], key[1]), (key[0], key[1])), key[2]): value
            for key, value in editions["en"][1].items()}
        cells = merge_cells(editions["zh"][0], editions["en"][0], remap)
        functions = merge_function_sets(editions["zh"][1], en_functions)
        titles: dict = collections.defaultdict(list)
        for _, _, ed_titles in editions.values():
            for tkey, (_, title) in ed_titles.items():
                titles[tkey].append(title)
        names = {tkey: number for ed in editions.values()
                 for tkey, (number, _) in ed[2].items()}
        for part, package in sorted(products[(family, datasheet)]):
            key = resolve(part, package, cells, titles,
                          products[(family, datasheet)])
            if key is None:
                unresolved.append(f"{part} ({family}/{datasheet} package={package})")
                continue
            cell = cells[key]
            pads = set()
            for (pin, pad), (kind, raw, conf, basis) in cell["pins"].items():
                pads.add(pad)
                pin_rows.append({
                    "part_number": part, "pin": pin, "pad": pad,
                    "kind": kind, "type": raw,
                    "confidence": conf, "basis": basis,
                    "table": cell["table"], "datasheet": datasheet,
                })
            # 注が言う型番のリセット端子（両版の注が同じ pad を言うときだけ使う）。
            reset_pad, reset_basis = None, []
            found = {lang: {reset_pad_for(part, rules) for rules, _ in resets[lang]} - {None}
                     for lang in ("zh", "en")}
            if found["zh"] or found["en"]:
                if len(found["zh"] | found["en"]) != 1:
                    raise SystemExit(f"{part}: 注のリセット端子が版や注で食い違う {found}")
                reset_pad = next(iter(found["zh"] | found["en"]))
                reset_basis = [f"resource-scope:{datasheet}:{lang}(p.{page};reset_pin={reset_pad})"
                               for lang in ("zh", "en")
                               for rules, page in resets[lang][:1]
                               if reset_pad_for(part, rules)]
            for pad in pads:
                for (signal, route), (conf, basis) in \
                        functions.get((key[0], key[1], pad), {}).items():
                    if signal.split("_", 1)[0] in excluded[part]:
                        continue
                    if reset_pad and signal == "RST":
                        if pad != reset_pad:
                            continue
                        basis = "+".join([basis, *reset_basis])
                    fn_rows.append({
                        "part_number": part, "pad": pad,
                        "signal": signal, "route": route,
                        "confidence": conf,
                        "basis": "+".join([basis, *scope_basis[part]]),
                        "table": names.get(key[0], ""), "datasheet": datasheet,
                    })
        print(f"{family}/{datasheet}: pins {len(pin_rows)} / functions {len(fn_rows)} 累計",
              file=sys.stderr)

    fn_rows = apply_grid_corrections(fn_rows)
    facts = json.loads((paths.CURATED / "pin-functions-measured.json").read_text(encoding="utf-8"))
    read = {datasheet for _, datasheet in products}
    apply_measured(fn_rows, [f for f in facts["measured"] if f["datasheet"] in read])
    pin_rows.sort(key=lambda r: (r["part_number"], pin_key(r["pin"]), r["pad"]))
    fn_rows.sort(key=lambda r: (r["part_number"], r["pad"], r["signal"], r["route"]))
    for name, rows, columns in (("pins", pin_rows, PIN_COLUMNS),
                                ("pin_functions", fn_rows, FUNCTION_COLUMNS)):
        dest = paths.table(name, args.out)
        write_csv(dest, rows, columns)
        counts = collections.Counter(r["confidence"] for r in rows)
        print(f"{dest}: {len(rows)} 行 {dict(counts)}", file=sys.stderr)
    if unresolved:
        print(f"pin表に対応付けできなかった型番 {len(unresolved)} 件:", file=sys.stderr)
        for u in unresolved:
            print(f"  - {u}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
