#!/usr/bin/env python3
"""Build normalised tables whose every value carries its evidence.

"Confirmed" is not a property of any single reading but a judgement over the
evidence as a whole. Each value records which sources state it -- the Chinese
edition (the original), the English edition (its translation), the comparison
table, the ordering table, and structural rules of the part number itself --
and the confidence is derived from that list:

    confirmed   independent pieces of evidence agree
    reference   stated once, nothing corroborates or contradicts it
    conflict    the evidence disagrees; a person must settle it
    missing     nothing states it

So a value stated in only one edition can still be confirmed when a rule backs
it (the second-to-last character of a part number names its package with no
known exception), and a value printed in both editions is confirmed because a
translation error would have broken the agreement. The *_basis column keeps the
list itself, so what a value rests on is never implicit.

Usage:
    uv run pipeline/build/build_tables.py --out tables [--family CH32V006]
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import build_documents  # noqa: E402
# 凍結 `tools/extract_ordering.py`・`extract_products.py` は退役した（第12号）。
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipeline" / "extract" / "datasheet"))
import extract_ordering  # noqa: E402
# 凍結 `tools/extract_package_dims.py` は退役した（第11号）。読み手は新経路の
# `pipeline/extract/package/extract_package_dims.py`——`extract()` は原本PDFのパスを
# 受けて bundle 名に直すので、呼び方は変えなくてよい（原本は開かない）。
sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "pipeline" / "extract" / "package"))
import extract_package_dims  # noqa: E402
import extract_products  # noqa: E402
from crosscheck_languages import canonical_value  # noqa: E402

MIRRORS = Path("/home/mt/dev_wch")
REPO = Path(__file__).resolve().parents[2]
import paths  # noqa: E402
CANDIDATES = paths.CANDIDATES
SERIES_FACTS = REPO / "curated" / "series-facts.json"
CORE_FACTS = REPO / "curated" / "core-facts.json"
DOCUMENTS = REPO / "manifests" / "documents.json"
# WCH's package-drawing document: an independent statement of body size and pin
# pitch per package name, read separately from each language edition.
PACKAGE_PDF = {lang: MIRRORS / "WCH-common" / f"datasheet_{lang}" / "PACKAGE.PDF"
               for lang in ("zh", "en")}


def load_package_dims() -> dict[str, dict[str, dict]]:
    dims: dict[str, dict[str, dict]] = {}
    for lang, path in PACKAGE_PDF.items():
        if path.exists():
            dims[lang] = {e["package"]: e for e in extract_package_dims.extract(path)}
    return dims


def package_dim_evidence(dims: dict, package: str | None, key: str) -> list[tuple[str, str]]:
    """What PACKAGE.PDF states for this package, per language edition.

    A trailing variant suffix names the same outline: QFN48X7_A looks up QFN48X7.
    """
    if not package:
        return []
    names = (package, package.split("_")[0])
    out = []
    for lang in ("zh", "en"):
        entry = next((dims.get(lang, {}).get(n) for n in names if n in dims.get(lang, {})), None)
        if entry and entry.get(key):
            out.append((f"package-pdf:{lang}", entry[key]))
    return out

# Datasheet labels, in both languages, that mean the same measurement. Each family
# words these differently -- "Flash memory", "Code FLASH（字节）", "闪存" -- so the
# comparison needs a name of its own rather than the document's.
CANONICAL = {
    # 具体的な綴りほど先に来る（CANONICAL_ORDER が長さ順に並べ替える）。
    # 「非零等待」は「零等待」を内側に持つので、**より長い非零等待側が先に
    # 当たらないと CH32H41x の列が零等待と読まれる**。
    "flash_bytes": ("flash", "闪存", "codeflash",
                    "零等待codeflash", "非零等待codeflash",
                    "zerowaitcodeflash", "nonzerowaitcodeflash"),
    "sram_bytes": ("sram", "ram", "零等待sram"),
    "pin_count": ("pinno", "pincount", "pinnumber", "chippinnumber", "芯片引脚数", "引脚数"),
    # 英語版は `General- purpose I/O` と書く（PDF の折り返しでハイフンが割れる）。
    # これが同義語表に無いと、**中文版の `通用IO` だけが列に昇格して英語版の行は
    # 属性に残り**、比較表に `GPIO` と `General-purpose I/O` が同じ値で2行並ぶ
    # （F-58）。`gpio` より長いので CANONICAL_ORDER ではこちらが先に当たる。
    "gpio_count": ("gpio", "gpioportnumber", "gpioportcount", "numberofgpios",
                   "generalpurposeio", "gpio端口数", "通用io"),
    "package": ("packageform", "package", "封装形式", "封装"),
    "temperature": ("operatingtemperature", "maximumworkingtemperature",
                    "maxoperatingambienttemperature", "工作温度", "最大工作环境温度",
                    "工作环境温度"),
}
# A longer label wins, so "gpioportnumber" is not swallowed by "gpio". Within one
# field the keywords are listed most-specific-first, and that order decides which
# column gets promoted when a table has two that mean nearly the same thing.
# CH32V303/305/307 print both:
#
#     Code FLASH（字节） 480K   the whole program flash on the die
#     Flash（字节）      256K   the zero-wait execution area, R_0WAIT
#
# and the second one is what bounds a linker script's FLASH at 0x00000000, so
# `flash` outranks `codeflash`. The loser is not dropped -- it falls through to
# product_attributes.csv, because 480K is a fact about the part too.
CANONICAL_ORDER = sorted(
    ((field, kw) for field, kws in CANONICAL.items() for kw in kws),
    key=lambda x: -len(x[1]),
)
# Where two columns of one table canonicalise onto the same field, the keyword
# listed here wins the field and the other stays an attribute. Length cannot
# decide it: "codeflash" is the longer spelling but the wider quantity. Nothing
# outside this map changes -- the first match in column order still wins, which
# is what keeps CH32V208's "GPIO power supply" (a false match on "gpio") from
# taking gpio_count away from "GPIO port count".
# 中文版は同じ2列を「Code FLASH（字节）480K」と「闪存（字节）256K」と書く。
# 両方の綴りを入れないと片言語だけ直って zh/en が conflict になる。
# CH32X305/X315 は列が1つ（480K）しかなく、零等待の192Kは脚注の散文にある。
# `extract_products` がそれを `零等待Code FLASH（字节）` として注ぎ足すので、
# ここで綴りの勝ち負けを決める（480K は product_attributes へ落ちる）。
PREFER = {"flash_bytes": frozenset({"flash", "闪存",
                                    "零等待codeflash", "zerowaitcodeflash"})}

SIZE = re.compile(r"^(\d+)\s*([KMG])?B?$", re.IGNORECASE)
# A temperature range is worded freely around the same two numbers -- "Industrial
# grade -40℃~85℃", "-40~85°C", "工业级-40℃~85℃" -- so only the numbers are compared.
TEMPERATURE = re.compile(r"(-?\d+)\s*[℃°CcＣ]*\s*[~〜～\-–—到至]+\s*(-?\d+)")
# The Chinese edition writes the multiplication sign full width: QFN48×7 / QFN48X7.
WIDE = str.maketrans({"×": "X", "－": "-", "～": "~", "，": ",", "（": "(", "）": ")"})

# The second-to-last character of a full part number names the package family.
# Checked against all 84 ordering entries and the 8 hand-made records, no exception.
PACKAGE_LETTER = {"T": "LQFP", "U": "QFN", "P": "TSSOP", "M": "SOP", "R": "QSOP"}
# The final digit names the temperature grade. Checked against all 32 stated
# temperatures with no exception; other digits (1, 3) mark package variants and
# carry no temperature claim.
TEMP_GRADE = {"6": "-40..85C", "7": "-40..105C"}
MAX_ONLY = re.compile(r"^(-?\d+)\s*[℃°CcＣ]*$")
FULL_PART = re.compile(r"^CH32[A-Z]\d{3}[A-Z][0-9A-Z][A-Z]\d$")
SERIES = re.compile(r"^(CH32[A-Z]\d{3})")
# The lead count a package name itself states: LQFP100 -> 100, QFN48X7_A -> 48.
PACKAGE_PINS = re.compile(r"^[A-Z]+(\d+)")
# The comparison table inlines the body size that the ordering table states
# separately: "LQFP64M(10*10)" against "LQFP64M" + "10*10mm". The same fact,
# packaged differently, must not read as a conflict.
DIMENSION = re.compile(r"^(.*?)\s*\((\d+(?:\.\d+)?[X*]\d+(?:\.\d+)?)(?:MM|mm)?\)$")


def split_package(value: str | None) -> tuple[str | None, str | None]:
    if not value:
        return None, None
    m = DIMENSION.match(value)
    return (m.group(1), m.group(2)) if m else (value, None)


def size_canon(value) -> str:
    """Dimensions compare numerically: 3.0*3.0mm and 3*3 state the same size."""
    text = str(value).upper().replace("MM", "").replace("X", "*")
    parts = []
    for part in text.split("*"):
        try:
            parts.append(f"{float(part):g}")
        except ValueError:
            parts.append(part.strip())
    return canonical_value("*".join(parts))


def squash(text: str) -> str:
    return re.sub(r"[^a-z0-9一-鿿]", "", str(text).lower())


KEEP = re.compile(r"[a-z0-9一-鿿]")


def squash_marked(text: str) -> tuple[str, frozenset[int]]:
    """The squashed label, and where in it the original's words began.

    Squashing is what lets a keyword span a space -- `Code FLASH` has to answer
    to `codeflash` -- so the boundaries have to be carried alongside rather than
    recovered afterwards. `Non-zero wait Code FLASH` squashes to
    "nonzerowaitcodeflash", where "codeflash" no longer starts after a space but
    still starts a word.
    """
    flat: list[str] = []
    starts: set[int] = set()
    fresh = True
    for ch in str(text).lower():
        if not KEEP.match(ch):
            fresh = True
            continue
        # 中文はラベルの中で英字と地続きに書く（`非零等待Code FLASH`）。
        # 字種が変わるところは、空白が無くても語の切れ目。
        if flat and ch.isascii() != flat[-1].isascii():
            fresh = True
        if fresh:
            starts.add(len(flat))
        flat.append(ch)
        fresh = False
    return "".join(flat), frozenset(starts)


def spelt_in(keyword: str, flat: str, starts: frozenset[int]) -> bool:
    """Does the label use this keyword, rather than merely contain it?

    Squashing drops the spaces, so a bare substring test reads a word out of the
    middle of another: `FMC SDRAM` (an SDRAM controller, count 1) becomes
    "fmcsdram" and answers to `sram`, and `programmable current sink` answers to
    `ram`. Both would be read as an SRAM size. An ASCII keyword therefore has to
    begin where a word began. CJK is written without spaces, so the same test
    cannot apply to it and is not needed: those keywords are whole labels.
    """
    at = flat.find(keyword)
    while at != -1:
        if not keyword.isascii() or at in starts:
            return True
        at = flat.find(keyword, at + 1)
    return False


def canonical_match(label: str) -> tuple[str, int] | None:
    """(field, rank). Rank 0 is the spelling PREFER names, 1 is anything else."""
    flat, starts = squash_marked(label)
    for field, keyword in CANONICAL_ORDER:
        if spelt_in(keyword, flat, starts):
            return field, 0 if keyword in PREFER.get(field, ()) else 1
    return None


def canonical_field(label: str) -> str | None:
    found = canonical_match(label)
    return found[0] if found else None


def partitioned(attrs: dict, field: str) -> str | None:
    """A capacity the table states as parts of one group, added back up.

    CH32H41x does not print its SRAM total. The comparison table splits it into
    the regions it is divided into, under one group heading:

        SRAM   内核1高速ITCM       128KB
               内核1高速DTCM       256KB
               共享代码和数据区     512KB

    Reading any one of them as `sram_bytes` understates the part **sevenfold**,
    and the datasheet's own prose gives the total the three add up to（「内置総
    容量896K字節のSRAM」）, so the sum is corroborated rather than invented.

    The group heading is what says these are parts of one quantity and not two
    columns competing for one field: CH32V30x's `Code FLASH` and `Flash` differ
    from the first word onwards and are never added. Every member has to parse
    as a size, which is what keeps a count group (`定时器 高级（16位）` … ) out.
    """
    if not field.endswith("_bytes"):
        return None
    members = [(label, value) for label, value in attrs.items()
               if canonical_field(label) == field]
    if len(members) < 2 or len({label.split()[0] for label, _ in members}) != 1:
        return None
    sizes = [as_bytes(str(value).translate(WIDE).strip()) for _, value in members]
    if not all(size and size.isdigit() for size in sizes):
        return None
    return str(sum(int(size) for size in sizes))


def promoted(label: str, attrs: dict) -> bool:
    """Does this label win its field in this table?

    A table can hold two columns that canonicalise onto one field. Only the
    more specific one becomes the field; the other stays an attribute rather
    than disappearing.
    """
    found = canonical_match(label)
    if not found:
        return False
    field, rank = found
    # 足し合わせて得た値は、どの1行のものでもない。分割はそれ自体が事実なので
    # 子行は全部 product_attributes へ残す（F-14 で 480K を残したのと同じ）。
    if partitioned(attrs, field) is not None:
        return False
    return not any(other != label
                   and (m := canonical_match(other))
                   and m[0] == field and m[1] < rank
                   for other in attrs)


def as_range(value: str) -> str:
    """The two numbers a temperature range states, or the text if it is not one."""
    m = TEMPERATURE.search(str(value))
    return f"{int(m.group(1))}..{int(m.group(2))}C" if m else str(value).strip()


def as_bytes(value: str) -> str:
    """Normalise 62K / 64KB / 20K to a byte count, leaving anything else alone."""
    text = re.sub(r"\s*[（(]\d+[)）]\s*$", "", str(value).strip())
    m = SIZE.match(text)
    if not m:
        return str(value).strip()
    scale = {"K": 1024, "M": 1024**2, "G": 1024**3}.get((m.group(2) or "").upper(), 1)
    return str(int(m.group(1)) * scale)


def column_for(part: str, columns: list[dict]) -> dict:
    """The attributes of the sub-column that describes this order model.

    CH32V203's comparison table heads two sub-columns with one `F8x6` and splits the
    rows that differ by package (I2C, USBD, USBHD, package). The package row says
    which side is which, and the part number's package letter picks it. If that does
    not single one out, the rows on which the sides disagree are left out rather
    than taken from the wrong one.

    >>> sides = [{"SPI": "1", "I2C": "1", "Package": "TSSOP20"}, {"SPI": "1", "I2C": "-", "Package": "QFN20"}]
    >>> column_for("CH32V203F8P6", sides)
    {'SPI': '1', 'I2C': '1', 'Package': 'TSSOP20'}
    >>> column_for("CH32V203F8U6", sides)
    {'SPI': '1', 'I2C': '-', 'Package': 'QFN20'}
    >>> column_for("CH32V203F8T6", sides)
    {'SPI': '1'}
    """
    if len(columns) == 1:
        return dict(columns[0])
    letter = PACKAGE_LETTER.get(part[-2]) if FULL_PART.match(part) else None
    hits = [c for c in columns
            if letter and select_package(normalise(c).get("package"), letter)]
    if len(hits) == 1:
        return dict(hits[0])
    return {label: value for label, value in columns[0].items()
            if all(c.get(label) == value for c in columns)}


def read_edition(datasheet: Path) -> tuple[dict, dict, dict, dict]:
    """One edition's products, ordering rows, footnotes and row groups.

    A product's attributes are a list: one entry per sub-column under its heading,
    almost always just one (`column_for` picks).
    """
    found = extract_products.extract(datasheet)[0]
    products = {p["part_number"]: extract_products.split_attributes(p) for p in found}
    # 脚注と、横から流れてきた項目の名前。例外の判定に両方要る。
    footnotes = {p["part_number"]: (p.get("_footnotes") or {},
                                   p.get("_filled") or set()) for p in found}
    # 見出しの上の段（`Communication interface`）。剥がせるように分けて持つ。
    groups = {p["part_number"]: (p.get("_groups") or {}) for p in found}
    ordering = {e["part_number"]: e for e in extract_ordering.extract(datasheet)[0]}
    return products, ordering, footnotes, groups


def normalise(attributes: dict) -> dict[str, str]:
    out: dict[str, str] = {}
    for field in {f for label in attributes if (f := canonical_field(label))}:
        total = partitioned(attributes, field)
        if total:
            out[field] = total
    for label, value in sorted(attributes.items(),
                               key=lambda kv: (canonical_match(kv[0]) or ("", 0))[1]):
        field = canonical_field(label)
        if not field or not str(value).strip() or str(value).strip() in {"-", "—"}:
            continue
        text = str(value).translate(WIDE).strip()
        if field.endswith("_bytes"):
            text = as_bytes(text)
        elif field == "temperature":
            text = as_range(text)
        elif field == "package":
            # **封装名は識別子で、空白は入らない。** 比較表のセルは狭く
            # `LQFP`／`48` と折り返すことがあり、資料の綴りどおりに継ぐと
            # `LQFP 48` になって `LQFP48` と別の package として数えられる。
            text = re.sub(r"\s+", "", text)
        out.setdefault(field, text)
    return out


class Judgement:
    """A value, the confidence it earned, and the evidence list it rests on."""

    def __init__(self) -> None:
        self.readings: list[tuple[str, str]] = []  # (source, value), original first
        self.checks: list[tuple[str, bool, bool]] = []  # (rule, agreed, soft)

    def state(self, source: str, value: str | None) -> None:
        if value:
            self.readings.append((source, value))

    def check(self, rule: str, agreed: bool, soft: bool = False) -> None:
        """A soft check corroborates when it agrees but cannot raise a conflict.

        The pin-definition table is read by a lossy table extractor, so its lead
        count running short usually means a dropped row, not a contradiction in
        the document. Agreement is still meaningful evidence.
        """
        self.checks.append((rule, agreed, soft))

    def settle(self, canon=canonical_value) -> tuple[str, str, str]:
        basis = "+".join(
            [s for s, _ in self.readings]
            + [r if ok else ("?" if soft else "!") + r for r, ok, soft in self.checks]
        )
        if not self.readings:
            # 値が無ければ確度も空（confidence は値について言う。空の意味は columns.csv の `empty`）
            return "", "", basis
        distinct = {canon(v) for _, v in self.readings}
        value = self.readings[0][1]
        if len(distinct) > 1 or any(not ok and not soft for _, ok, soft in self.checks):
            return value, "conflict", basis
        independent = len(self.readings) + sum(1 for _, ok, _ in self.checks if ok)
        return value, "confirmed" if independent >= 2 else "reference", basis


def judge_field(row: dict, field: str, sources: list[tuple[str, str | None]],
                checks: list[tuple] = (), canon=canonical_value) -> None:
    j = Judgement()
    for source, value in sources:
        j.state(source, value)
    for rule, ok, *soft in checks:
        j.check(rule, ok, bool(soft and soft[0]))
    value, confidence, basis = j.settle(canon)
    row[field] = value
    row[f"{field}_confidence"] = confidence
    row[f"{field}_basis"] = basis


def select_package(value: str | None, family: str | None) -> str | None:
    """The one alternative in a shared package cell that fits the part number.

    A wildcard column's package cell describes the whole group -- CH32V203C6x6
    lists "LQFP48、QFN48X7" -- so the part-number letter picks which alternative
    is this part's. No unique fit means the cell says nothing about this part.
    (A heading over two sub-columns, like F8x6, is settled before this by `column_for`.)
    """
    if not value or not family:
        return None
    options = [o.strip() for o in re.split(r"[、,/]", value) if o.strip()]
    hits = [o for o in options if canonical_value(o).startswith(family.lower())]
    return hits[0] if len(hits) == 1 else None


def package_letter_check(part: str, package: str | None) -> list[tuple[str, bool]]:
    """Does the part number's package letter agree with the stated package?"""
    if not package or not FULL_PART.match(part):
        return []
    family = PACKAGE_LETTER.get(part[-2])
    if not family:
        return []
    return [("rule:pn-letter", canonical_value(package).startswith(family.lower()))]


def package_pins(package: str | None) -> str | None:
    m = PACKAGE_PINS.match((package or "").upper())
    return m.group(1) if m else None


def pin_table_counts(part: str) -> tuple[str | None, str | None]:
    """Lead and GPIO-pad counts as the pin-definition table states them.

    Read from candidates/, which build_all.py extracted from the same datasheet's
    pin table. Distinct lead numbers, because a small package can bond several
    pads onto one lead (CH32V003J4M6 lists 11 rows on 8 leads); the exposed pad
    is numbered 0 and is not a lead.
    """
    path = CANDIDATES / f"{part.lower()}.json"
    if not path.exists():
        return None, None
    import json
    pins = json.loads(path.read_text()).get("pins") or []
    leads = {p["number"] for p in pins if isinstance(p.get("number"), int) and p["number"] >= 1}
    gpio = {p["pad"] for p in pins if re.match(r"^P[A-Z]\d+$", p.get("pad", ""))}
    return (str(len(leads)) if leads else None, str(len(gpio)) if gpio else None)


def resolve_full_names(parts: set[str], full: set[str]) -> dict[str, list[str]]:
    """Map a comparison-table abbreviation to the order models it prefixes.

    The ordering table spells the part number in full where the comparison table
    abbreviates it: CH32V208CB there is CH32V208CBU6 here. One abbreviation can
    cover several order models -- CH32V303RC is both RCT6 and RCT7 -- and its
    attributes describe the silicon, so they apply to each.
    """
    mapping = {}
    for part in parts:
        if part in full:
            continue
        if "x" in part:
            # A lower-case x in the comparison table stands for either package
            # letter: CH32V203F8x6 covers both F8P6 and F8U6.
            pattern = re.compile("^" + part.replace("x", "[A-Z0-9]") + "$")
            matches = [f for f in full if pattern.match(f)]
        else:
            matches = [f for f in full if f.startswith(part) and len(f) - len(part) <= 2]
        if matches:
            mapping[part] = sorted(matches)
    return mapping


def build_rows(family: Path, datasheet_name: str, dims: dict) -> list[dict]:
    en_path = family / "datasheet_en" / datasheet_name
    zh_path = family / "datasheet_zh" / datasheet_name
    en_products, en_ordering, en_notes, en_groups = (
        read_edition(en_path) if en_path.exists() else ({}, {}, {}, {}))
    zh_products, zh_ordering, zh_notes, zh_groups = (
        read_edition(zh_path) if zh_path.exists() else ({}, {}, {}, {}))

    full = set(en_ordering) | set(zh_ordering)
    alias = resolve_full_names(set(en_products) | set(zh_products), full)
    listed_as = {long: short for short, longs in alias.items() for long in longs}
    for short, longs in alias.items():
        for products, notes, groups in ((en_products, en_notes, en_groups),
                                        (zh_products, zh_notes, zh_groups)):
            if short in products:
                columns = products.pop(short)
                marks = notes.get(short, {})
                headings = groups.pop(short, {})
                for long in longs:
                    products.setdefault(long, columns)
                    notes.setdefault(long, marks)
                    groups.setdefault(long, dict(headings))
    # 見出しが複数の列にまたがる型番は、封装の合う列を選ぶ（展開が済んだここで初めて決まる）。
    for products in (en_products, zh_products):
        for part, columns in products.items():
            products[part] = column_for(part, columns)
    # **脚注が名指しした型番からは、横流しされた値を外す。** 比較表は同じ値が
    # 続く列を結合し、外れる型番を脚注で断る（`-40℃～85℃（3）` の注 3 が
    # 「CH32V303RCT7 は -40℃～105℃」）。注文型番が揃ったこの時点で初めて、
    # 略記 `CH32V303RC` の中の RCT7 だけを外せる。値を消すので、その項目は
    # 別の出所（型番末尾の温度グレード）が答える。
    for products, notes in ((en_products, en_notes), (zh_products, zh_notes)):
        for part, attributes in products.items():
            marks, filled = notes.get(part, ({}, set()))
            if not marks:
                continue
            for label in list(attributes):
                # 横から流れてきた項目だけが例外の対象。
                if label in filled and extract_products.excepted(
                        str(attributes[label]), part, marks):
                    del attributes[label]

    rows = []
    for part in sorted(set(en_products) | set(zh_products) | full):
        zh_attr = normalise(zh_products.get(part, {}))
        en_attr = normalise(en_products.get(part, {}))
        def clean(entry: dict) -> dict:
            return {k: v.translate(WIDE).strip() or None
                    for k, v in entry.items() if isinstance(v, str)}
        zh_ord = clean(zh_ordering.get(part, {}))
        en_ord = clean(en_ordering.get(part, {}))

        row = {"part_number": part, "family": family.name, "datasheet": datasheet_name}
        if part in listed_as:
            row["listed_as"] = listed_as[part]

        # The part number itself: attested by each table that prints the row.
        attested = [
            (name, part)
            for name, present in (
                ("products:zh", part in zh_products), ("products:en", part in en_products),
                ("ordering:zh", part in zh_ordering), ("ordering:en", part in en_ordering),
            )
            if present
        ]
        judge_field(row, "part_number", attested)
        row["part_number"] = part  # judge_field would keep it, but be explicit

        # The series is read off the part number's own structure.
        m = SERIES.match(part)
        judge_field(row, "series",
                    [(s, m.group(1)) for s, _ in attested] if m else [],
                    [("rule:part-number-structure", True)] if m else [])

        # Package: both tables in both editions, plus the part-number letter rule.
        # A body size inlined into the package cell is split off as size evidence.
        if "x" in row.get("listed_as", ""):
            letter = PACKAGE_LETTER.get(part[-2]) if FULL_PART.match(part) else None
            for attr in (zh_attr, en_attr):
                chosen = select_package(attr.get("package"), letter)
                if chosen:
                    attr["package"] = chosen
                else:
                    attr.pop("package", None)
        split = [
            (source, *split_package(value))
            for source, value in (
                ("products:zh", zh_attr.get("package")),
                ("products:en", en_attr.get("package")),
                ("ordering:zh", zh_ord.get("package")),
                ("ordering:en", en_ord.get("package")),
            )
        ]
        pkg_sources = [(s, v) for s, v, _ in split]
        inline_sizes = [(s, d) for s, _, d in split if d]
        stated = next((v for _, v in pkg_sources if v), None)
        judge_field(row, "package", pkg_sources, package_letter_check(part, stated))

        for field in ("flash_bytes", "sram_bytes"):
            judge_field(row, field, [
                ("products:zh", zh_attr.get(field)), ("products:en", en_attr.get(field)),
            ])

        # Temperature: the comparison table states a range or only a maximum
        # ("最大工作环境温度 105℃"); the part number's final digit states the grade.
        # A stated range is a reading, a stated maximum is a check against the
        # grade's range, and the grade rule supplies the range where nothing else
        # does -- a reference value until something corroborates it.
        grade = TEMP_GRADE.get(part[-1]) if FULL_PART.match(part) else None
        temp_sources, temp_checks = [], []
        for source, value in (("products:zh", zh_attr.get("temperature")),
                              ("products:en", en_attr.get("temperature"))):
            if not value:
                continue
            m = MAX_ONLY.match(value)
            if m and grade:
                temp_checks.append((f"{source}(max)", grade.endswith(f"..{m.group(1)}C")))
            elif m:
                temp_sources.append((source, f"max{m.group(1)}C"))
            else:
                temp_sources.append((source, value))
        if grade:
            temp_sources.append(("rule:pn-temp-grade", grade))
        judge_field(row, "temperature", temp_sources, temp_checks)

        # The full attribute rows, judged later into product_attributes.csv.
        row["_zh_attrs"] = zh_products.get(part, {})
        row["_en_attrs"] = en_products.get(part, {})
        row["_zh_groups"] = zh_groups.get(part, {})
        row["_en_groups"] = en_groups.get(part, {})
        table_leads, table_gpio = pin_table_counts(part)
        # Sizes and lead counts are properties of the package, not the product.
        # The statements made here are stashed and judged once per package name.
        row["_body"] = [("ordering:zh", zh_ord.get("body_size")),
                        ("ordering:en", en_ord.get("body_size"))] + inline_sizes
        row["_pitch"] = [("ordering:zh", zh_ord.get("pin_pitch")),
                         ("ordering:en", en_ord.get("pin_pitch"))]
        row["_pins"] = [("products:zh", zh_attr.get("pin_count")),
                        ("products:en", en_attr.get("pin_count"))]
        row["_leads"] = table_leads

        # GPIO count: the comparison table states it; the pin table's P-pad count
        # corroborates it where the extraction kept every row.
        gpio_sources = [
            ("products:zh", zh_attr.get("gpio_count")), ("products:en", en_attr.get("gpio_count")),
        ]
        gpio_checks = []
        stated_gpio = next((v for _, v in gpio_sources if v), None)
        if stated_gpio and table_gpio:
            gpio_checks = [("pin-table", canonical_value(stated_gpio) == table_gpio, True)]
        elif table_gpio:
            gpio_sources = [("pin-table", table_gpio)]
        judge_field(row, "gpio_count", gpio_sources, gpio_checks)

        judge_field(row, "packing", [
            ("ordering:zh", zh_ord.get("packing")), ("ordering:en", en_ord.get("packing")),
        ])
        rows.append(row)
    return rows


# ---------------------------------------------------------------- EVT が名乗る型番

# WCH は MounRiver の project（`*.wvproj`）と `.template` に対象 MCU を書く。
EVT_MCU = (re.compile(r'"mcu"\s*:\s*"(CH32[A-Za-z0-9]+)"'),
           re.compile(r'^\s*MCU\s*=\s*(CH32[A-Za-z0-9]+)\s*$', re.M))


def evt_part_numbers() -> dict[str, list[str]]:
    """EVT の project ファイルが名乗る**完全な**型番 → それを書いているファイル。

    同じ欄には温度グレードの桁を落とした綴り（`CH32V006K8U`。`EVT/PUB/SCHPCB` の
    ディレクトリ名と同じ形）も混ざるので、`FULL_PART` に当たるものだけを採る。
    """
    found: dict[str, list[str]] = collections.defaultdict(list)
    for repo in sorted(MIRRORS.glob("CH32*")):
        evt = repo / "EVT"
        if not evt.is_dir():
            continue
        for path in sorted(evt.rglob("*")):
            if not path.is_file() or (path.suffix.lower() != ".wvproj"
                                      and path.name != ".template"):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for pattern in EVT_MCU:
                for part in pattern.findall(text):
                    if FULL_PART.match(part):
                        found[part].append(str(path.relative_to(MIRRORS)))
    return {part: sorted(set(files)) for part, files in found.items()}


def load_measured_parts() -> dict[str, dict]:
    """curated/parts-measured.json — 実機で読んだ値（F-76）。

    **この file だけでは行にならない。** WCH の資料（いまは EVT の project）が
    その型番を名乗っているときに、値を裏づけるためだけに効く。
    """
    path = REPO / "curated" / "parts-measured.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8")).get("measured", {})


def load_declared_parts() -> dict[str, dict]:
    """curated/parts-declared.json — WCH の資料が名乗らないが、**ユーザーの判断で例外として**
    足す型番（2026-12-08、`CH32V006F8U6`）。

    行の作り方は EVT だけが名乗る型番と同じ（`evt_only_rows`）で、値はすべて温度グレードの
    兄弟から来る。違うのは型番の根拠だけ——`evt:project` の代わりに、名乗っている者
    （`named_by`。WeAct の販売名なら `listing:weact`）と `manual:user`。
    """
    path = REPO / "curated" / "parts-declared.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8")).get("declared", {})


def temp_grade_sibling(part: str, rows: list[dict]) -> dict | None:
    """末尾の温度グレードの桁だけが違う、正本の行。

    型番の構造規則は最後の桁を温度グレードだと言う（`TEMP_GRADE`）ので、その桁
    以外が同じ2つの型番は**同じ製品の温度違い**。全corpus実測: 末尾1桁だけが違う
    組は6つで、**両方の桁がグレード（6/7）の5組は他の列がすべて一致**する
    （`CH32L103K8U6/7`・`CH32V006E8R6/7`・`CH32V007E8R6/7`・`CH32V007K8U6/7`・
    `CH32V303RCT6/7`）。残る1組 `CH32M030C8U3`/`C8U7` は `3` がグレードではなく
    封装の変種で、封装が実際に違う（`QFN48X7_A` と `QFN48`）——だから**両方の桁が
    グレードであること**を条件にする。
    """
    if not FULL_PART.match(part) or part[-1] not in TEMP_GRADE:
        return None
    found = [r for r in rows
             if r["part_number"][:-1] == part[:-1]
             and r["part_number"][-1] in TEMP_GRADE
             and r["part_number"] != part]
    return found[0] if len(found) == 1 else None


def evt_only_rows(rows: list[dict], declared: dict[str, list[str]],
                  measured: dict[str, dict],
                  named_by: dict[str, list[str]] | None = None) -> list[dict]:
    """資料の比較表・订购情報に無く、**EVT だけが名乗る**型番の行（F-76）。

    `CH32V006K8U6` がこれ——`CH32V006EVT.ZIP` の `wui_demo.wvproj` と `.template` が
    `MCU=CH32V006K8U6` と書き、公式の評価ボード `CH32V006K8U6-EVT-R0` が在るのに、
    `CH32V006DS0` は `K8U7` しか書かない（全corpus走査で `K8U6` は0件）。

    **勝手には作らない。** 出すのは温度グレードの兄弟が正本に在るときだけで、
    他の列はその兄弟から来る（`temp_grade_sibling`）。兄弟が無いものは報告して
    捨てる——`CH32V307RVT6` は10以上の `.template` が名乗るが資料のどこにも無く、
    `CH32V307RCT6` とは容量の字が違うので EVT 側の誤記と見るほうが素直。

    `named_by` は型番の根拠の差し替え（既定は `evt:project`）。curated/parts-declared.json の
    例外の型番がこれを使う。
    """
    named_by = named_by or {}
    known = {r["part_number"] for r in rows}
    out: list[dict] = []
    for part in sorted(declared):
        if part in known:
            continue
        sibling = temp_grade_sibling(part, rows)
        if sibling is None:
            print(f"{part}: EVT が名乗るが資料に無く、温度グレードの兄弟も無い"
                  f"（{declared[part][0]}）", file=sys.stderr)
            continue
        fact = measured.get(part, {})
        row = {"part_number": part, "family": sibling["family"],
               "datasheet": sibling["datasheet"], "listed_as": ""}
        judge_field(row, "part_number",
                    [(tag, part) for tag in named_by.get(part, ["evt:project"])]
                    + [("silicon:wch-linke", part if fact else None)])
        row["part_number"] = part
        m = SERIES.match(part)
        judge_field(row, "series", [("rule:part-number-structure", m.group(1) if m else None)])
        # 封装は兄弟から来る。型番の字（`U`→`QFN`）が言うのは**封装の系統**だけで
        # ピン数までは決めないので、既存の行と同じく**検査**として当てる。
        judge_field(row, "package",
                    [("rule:pn-temp-grade-sibling", sibling["package"])],
                    package_letter_check(part, sibling["package"]))
        for field in ("flash_bytes", "sram_bytes", "gpio_count"):
            judge_field(row, field,
                        [("rule:pn-temp-grade-sibling", sibling[field]),
                         ("silicon:wch-linke", str(fact[field]) if field in fact else None)])
        judge_field(row, "temperature", [("rule:pn-temp-grade", TEMP_GRADE[part[-1]])])
        judge_field(row, "packing", [])
        row["_sibling"] = sibling["part_number"]
        out.append(row)
    return out


def sibling_attribute_rows(rows: list[dict], attributes: list[dict]) -> list[dict]:
    """比較表に載らない型番（EVT だけ・例外で足した型番）の比較表の属性を、温度グレードの
    兄弟から写す（2026-12-09、ch32rv の報告）。

    これが無いと、その型番は product_attributes に行を持たず、そこから作る capabilities と
    parts の周辺の列が空になる——「USB が無い」と「分からない」が見分けられない
    （`CH32V006K8U6`・`F8U6`）。ほかの列と同じ `rule:pn-temp-grade-sibling` で、確度は
    reference。温度違いの兄弟が温度のほかは同じであることは、CH32L103 の datasheet が注で
    言う（「compared to the CH32L103K8U6, the CH32L103K8U7 shares identical performance
    characteristics except for a broader operating temperature range」）。
    """
    by_part: dict[str, list[dict]] = collections.defaultdict(list)
    for a in attributes:
        by_part[a["part_number"]].append(a)
    out = []
    for row in rows:
        sibling = row.pop("_sibling", None)
        if not sibling or row["part_number"] in by_part:
            continue
        for a in by_part.get(sibling, []):
            out.append({**a, "part_number": row["part_number"],
                        "confidence": "reference", "basis": "rule:pn-temp-grade-sibling"})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=None, help="override the output directory (tests)")
    ap.add_argument("--family")
    args = ap.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)

    dims = load_package_dims()
    rows: list[dict] = []
    for family in sorted(MIRRORS.glob("CH32*")):
        if args.family and family.name != args.family:
            continue
        names = {
            p.name
            for sub in ("datasheet_en", "datasheet_zh")
            for p in (family / sub).glob("*DS0.PDF")
        }
        for name in sorted(names):
            try:
                rows.extend(build_rows(family, name, dims))
            except Exception as exc:  # noqa: BLE001
                print(f"{family.name}/{name}: 読めません {exc}", file=sys.stderr)

    if not rows:
        print("対象がありません", file=sys.stderr)
        return 1
    # 資料の表に無く EVT だけが名乗る型番（F-76）。属性・封装の証拠は持たないので、
    # それらを畳む `attribute_rows`/`package_rows` より前に足しても何も足さない。
    # ユーザーの判断で例外として足す型番（curated/parts-declared.json）も同じ道で作る。
    named = evt_part_numbers()
    named_by: dict[str, list[str]] = {}
    for part, fact in load_declared_parts().items():
        tags = (["evt:project"] if part in named else []) + [fact["named_by"], "manual:user"]
        named.setdefault(part, ["curated/parts-declared.json"])
        named_by[part] = tags
    rows.extend(evt_only_rows(rows, named, load_measured_parts(), named_by))
    # Rows sort by the row's identity -- part number alone is not guaranteed
    # unique (one model can appear in several datasheets), so the full key keeps
    # regeneration and later insertions reproducible with no tie left to chance.
    rows.sort(key=lambda r: (r["part_number"], r["family"], r["datasheet"]))
    attributes = attribute_rows(rows)  # removes the stashed attribute dicts
    attributes += sibling_attribute_rows(rows, attributes)
    attributes.sort(key=lambda a: (a["part_number"], int(a["order"])))
    packages = package_rows(rows, dims)  # also removes the stashed evidence
    series = series_rows(rows)
    write_csv(paths.table("products", args.out), rows, PRODUCT_COLUMNS)
    write_csv(paths.table("packages", args.out), packages, PACKAGE_COLUMNS)
    write_csv(paths.table("series", args.out), series, SERIES_COLUMNS)
    write_csv(paths.table("families", args.out), family_rows(series), FAMILY_COLUMNS)
    write_csv(paths.table("cores", args.out), core_rows(), CORE_COLUMNS)
    write_csv(paths.table("errata", args.out), errata_rows(), ERRATA_COLUMNS)
    write_csv(paths.table("product_attributes", args.out), attributes, ATTRIBUTE_COLUMNS)
    build_documents.write(args.out if args.out else paths.CATALOG)
    print(f"{paths.table('product_attributes', args.out)}: {len(attributes)} 行", file=sys.stderr)
    tally(paths.table("products", args.out), rows)
    print(f"{paths.table('series', args.out)}: {len(series)} 行", file=sys.stderr)
    return 0


# Value columns left to right by how much a reader wants them first; the matching
# _confidence and _basis columns follow as blocks in the same order.
PRODUCT_COLUMNS = [
    "part_number", "series", "family", "package", "flash_bytes", "sram_bytes",
    "gpio_count", "temperature", "packing", "listed_as", "datasheet",
]
PACKAGE_COLUMNS = [
    "package", "pin_count", "body_size", "pin_pitch", "part_number_count", "families",
]
SERIES_COLUMNS = [
    "series", "family", "core", "isa", "flash_bytes", "sram_bytes",
    "gpio_count", "temperature", "packages", "part_number_count", "datasheets",
    "product_url_zh", "product_url_en",
]
FAMILY_COLUMNS = [
    "family", "repository", "series", "series_count", "part_number_count",
    "cores", "datasheets", "reference_manuals", "evt",
]
CORE_COLUMNS = ["core", "isa", "xw", "manual", "note"]
ERRATA_COLUMNS = ["id", "series", "condition", "description"]
ATTRIBUTE_COLUMNS = ["part_number", "order", "attribute", "value",
                     "group", "label", "label_zh", "label_en"]


def write_csv(path: Path, rows: list[dict], priority: list[str]) -> None:
    keys = {k for r in rows for k in r}
    plain = [k for k in keys
             if not k.endswith(("_confidence", "_basis")) and k not in ("confidence", "basis")]
    values = [k for k in priority if k in keys]
    values += sorted(k for k in plain if k not in values)  # safety net for new fields
    # Confidence/basis columns follow the data columns, so the two stay in one file
    # and cannot drift apart. Row-level confidence/basis (product_attributes) come last.
    meta = (
        [f"{k}_confidence" for k in values if f"{k}_confidence" in keys]
        + [f"{k}_basis" for k in values if f"{k}_basis" in keys]
        + [k for k in ("confidence", "basis") if k in keys]
    )
    columns = values + meta
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def tally(path: Path, rows: list[dict]) -> None:
    counts = collections.Counter(
        v for r in rows for k, v in r.items() if k.endswith("_confidence")
    )
    print(f"{path}: {len(rows)} 行", file=sys.stderr)
    for state, n in counts.most_common():
        print(f"  {state:12} {n}", file=sys.stderr)


def load_series_facts() -> dict:
    """Hand-verified facts per series (core, ISA), recorded with their evidence.

    Confirmation is a judgement, not necessarily an automated one: these were read
    off the datasheets with a throwaway script and checked by eye in both language
    editions, then written down here so the basis survives.
    """
    import json

    if not SERIES_FACTS.exists():
        return {}
    return json.loads(SERIES_FACTS.read_text()).get("series", {})


def load_documents() -> dict[str, dict[str, list[str]]]:
    """Assigned documents per mirror repository, from the daily-synced catalogue."""
    import json

    data = json.loads(DOCUMENTS.read_text())
    items = data["documents"] if isinstance(data, dict) else data
    by_repo: dict[str, dict[str, list[str]]] = collections.defaultdict(
        lambda: collections.defaultdict(list)
    )
    for doc in items:
        if doc.get("status") == "excluded":
            continue
        for repo in doc.get("repositories", []):
            by_repo[repo][doc.get("kind", "other")].append(doc["name"])
    return by_repo


def series_rows(rows: list[dict]) -> list[dict]:
    """One row per series: the die as the datasheets describe it.

    The middle of the hierarchy families -> series -> products -> pins. Looking at
    what CH32V006 is should not mean opening a file per package: a value every
    package shares belongs here, one that varies stays in products.csv. A series
    can span datasheets -- CH32V203CCT6 is documented in CH32V205DS0.
    """
    facts = load_series_facts()
    grouped: dict[str, list[dict]] = collections.defaultdict(list)
    for row in rows:
        grouped[row.get("series") or row["part_number"]].append(row)
    fields = ["flash_bytes", "sram_bytes", "gpio_count", "temperature"]
    out = []
    for series, members in sorted(grouped.items()):
        entry = {
            "series": series,
            "family": members[0]["family"],
            "part_number_count": len(members),
            "datasheets": ";".join(sorted({m["datasheet"] for m in members})),
            # Product-page URL shape verified live on both sites (2026-08-18).
            "product_url_zh": f"https://www.wch.cn/products/{series}.html",
            "product_url_en": f"https://www.wch-ic.com/products/{series}.html",
        }
        fact = facts.get(series, {})
        for key in ("core", "isa"):
            entry[key] = fact.get(key, "")
            entry[f"{key}_confidence"] = fact.get(f"{key}_confidence",
                                                  "" if not fact.get(key) else "reference")
            entry[f"{key}_basis"] = fact.get(f"{key}_basis", "")
        for field in fields:
            values = {m[field] for m in members if m.get(field)}
            states = {m.get(f"{field}_confidence") for m in members if m.get(field)}
            if len(values) == 1:
                # The series value is as strong as its weakest member.
                entry[field] = values.pop()
                entry[f"{field}_confidence"] = (
                    "confirmed" if states == {"confirmed"} else "reference"
                )
            else:
                # Not stated, or differs between packages: not a property of the series
                # (the parts table has each part's value). No value, no confidence.
                entry[field] = ""
                entry[f"{field}_confidence"] = ""
        entry["packages"] = ",".join(
            sorted({m["package"] for m in members if m.get("package")})
        )
        out.append(entry)
    out.sort(key=lambda e: e["series"])
    return out


def dedup_evidence(evidence: list[tuple[str, str | None]], canon=canonical_value) -> list:
    """One reading per (source, value): many products repeating the same statement
    are one statement, but one source stating two values must stay visible."""
    seen: set = set()
    out = []
    for source, value in evidence:
        if not value:
            continue
        key = (source, canon(value))
        if key not in seen:
            seen.add(key)
            out.append((source, value))
    return out


def package_rows(rows: list[dict], dims: dict) -> list[dict]:
    """One row per package name: the master table of physical outlines.

    Body size, pin pitch and lead count belong to the package, so every product's
    ordering-table statement is pooled with PACKAGE.PDF's drawing entry and judged
    once. Products refer to the package by name and carry none of it themselves.
    """
    agg: dict[str, dict] = {}
    for row in rows:
        body = row.pop("_body", [])
        pitch = row.pop("_pitch", [])
        pins = row.pop("_pins", [])
        leads = row.pop("_leads", None)
        name = row.get("package")
        if not name:
            continue
        a = agg.setdefault(name, {"body": [], "pitch": [], "pins": [],
                                  "leads": set(), "count": 0, "families": set()})
        a["count"] += 1
        a["families"].add(row["family"])
        a["body"] += body
        a["pitch"] += pitch
        a["pins"] += pins
        if leads:
            a["leads"].add(leads)
    out = []
    for name, a in sorted(agg.items()):
        entry = {"package": name, "part_number_count": a["count"],
                 "families": ";".join(sorted(a["families"]))}
        readings = []
        counted = package_pins(name)
        if counted:
            readings.append(("rule:package-name", counted))
        readings += dedup_evidence(a["pins"])
        checks = []
        if a["leads"] and readings:
            agreed = a["leads"] == {canonical_value(readings[0][1])}
            checks.append(("pin-table", agreed, True))
        elif a["leads"]:
            readings = [("pin-table", sorted(a["leads"])[0])]
        judge_field(entry, "pin_count", readings, checks)
        judge_field(entry, "body_size",
                    dedup_evidence(a["body"], size_canon)
                    + package_dim_evidence(dims, name, "body_size"), canon=size_canon)
        judge_field(entry, "pin_pitch",
                    dedup_evidence(a["pitch"], size_canon)
                    + package_dim_evidence(dims, name, "pin_pitch"), canon=size_canon)
        out.append(entry)
    return out


def attribute_name(label: str) -> str:
    """A join-friendly name for a table row: 'ADC/TKey (channel@unitcount)' ->
    'adc_tkey_channel_unitcount'. The original labels stay in their own columns."""
    text = FOOTNOTE_TAIL.sub("", str(label))
    text = re.sub(r"[^0-9a-zA-Z\u4e00-\u9fff]+", "_", text).strip("_").lower()
    return text or "attr"


FOOTNOTE_TAIL = re.compile(r"\s*[（(]\d+[)）]")
COUNT = re.compile(r"\d+(?:[+/x*]\d+)*")
TRANSLATIONS = REPO / "curated" / "translations.json"


def load_translations() -> dict:
    import json

    if not TRANSLATIONS.exists():
        return {"labels": {}, "values": {}}
    return json.loads(TRANSLATIONS.read_text(encoding="utf-8"))


def translated(text: str, table: dict) -> str:
    """Look up the hand-made translation, spaces the PDF inserted removed.

    A row-group label is the group heading and the child heading joined by a
    space（`通信接口 CAN`）, and the dictionary is worth keeping in parts rather
    than in every combination the table happens to print, so a label that is not
    there whole is translated a part at a time.
    """
    flat = text.replace(" ", "").replace("　", "")
    if flat in table:
        return table[flat]
    parts = text.split()
    if len(parts) > 1:
        rendered = [table.get(part, part) for part in parts]
        if rendered != parts:
            return " ".join(rendered)
    return text


def display_value(value_en: str, value_zh: str, confidence: str) -> str:
    """The value to print: counts as bare numbers, otherwise readable but true.

    "8路" and "8-channel" both state the count 8, so the number alone carries it
    in either language. Elsewhere the English spelling reads better and the two
    are verified equal when confirmed; a conflict keeps the Chinese original,
    which is the authoritative edition.
    """
    for value in (value_en, value_zh):
        if value and COUNT.fullmatch(canonical_value(value)):
            return canonical_value(value)
    # Chinese never carries the display when an English statement exists -- even
    # a conflict shows the English value; the Chinese original moves to basis.
    return value_en or value_zh


def attribute_rows(rows: list[dict]) -> list[dict]:
    """Every comparison-table row, long format: (part_number, attribute, value).

    The promoted fields (flash, sram, package, ...) live as columns elsewhere and
    are skipped here; everything else the table states is kept, so nothing the
    document says is dropped just because the schema has no column yet.

    The two editions word the labels differently (定时器 / Timer), so rows pair
    by the longest common subsequence of their normalised values -- a translation
    keeps the table's row order, so equal values in equal order are the same row.
    A single unpaired row on each side between two anchors can only be the same
    row stating different values: a conflict.
    """
    import difflib

    translations = load_translations()
    out = []
    # 中文版にだけ列がある型番の分。英語の見出しの出所が無いので、最後に兄弟から借りる。
    zh_only: list[tuple[dict, str]] = []
    paired: dict[tuple[str, str], set[tuple[str, str]]] = collections.defaultdict(set)
    for row in rows:
        zh_attrs = row.pop("_zh_attrs", {}) or {}
        en_attrs = row.pop("_en_attrs", {}) or {}
        zh_groups = row.pop("_zh_groups", {}) or {}
        en_groups = row.pop("_en_groups", {}) or {}
        def keep(attrs: dict) -> list[tuple[str, str]]:
            return [(label, str(value).strip())
                    for label, value in attrs.items()
                    if not promoted(label, attrs)
                    and str(value).strip() not in ("", "-", "—")]
        zh = keep(zh_attrs)
        en = keep(en_attrs)
        zh_canon = [canonical_value(v) for _, v in zh]
        en_canon = [canonical_value(v) for _, v in en]
        matcher = difflib.SequenceMatcher(a=zh_canon, b=en_canon, autojunk=False)
        pairs: list[tuple[int | None, int | None]] = []
        zi = ei = 0
        for block in matcher.get_matching_blocks():
            gap_zh = list(range(zi, block.a))
            gap_en = list(range(ei, block.b))
            if len(gap_zh) == 1 and len(gap_en) == 1:
                pairs.append((gap_zh[0], gap_en[0]))  # same row, different value
            else:
                pairs += [(i, None) for i in gap_zh]
                pairs += [(None, j) for j in gap_en]
            pairs += [(block.a + k, block.b + k) for k in range(block.size)]
            zi, ei = block.a + block.size, block.b + block.size
        used: set[str] = set()
        for position, (zh_i, en_i) in enumerate(pairs):
            label_zh, value_zh = zh[zh_i] if zh_i is not None else ("", "")
            label_en, value_en = en[en_i] if en_i is not None else ("", "")
            if zh_i is not None and en_i is not None:
                agree = canonical_value(value_zh) == canonical_value(value_en)
                confidence = "confirmed" if agree else "conflict"
                # basis も `#` より左のデータ列なので中国語は残せない。
                basis = "products:zh+products:en" if agree \
                    else ("products:en+!products:zh("
                          f"value={translated(value_zh, translations['values'])})")
            elif zh_i is not None:
                confidence, basis = "reference", "products:zh"
            else:
                confidence, basis = "reference", "products:en"
            if not label_en and label_zh:
                label_en = ""  # no English source; the id gets the translation
            name = attribute_name(
                label_en or translated(label_zh, translations["labels"]))
            while name in used:
                name += "_"
            used.add(name)
            out.append({
                "part_number": row["part_number"],
                # **資料の行の並び。** 比較表は関連する行を固めて組んでいるので、
                # 属性名のアルファベット順に並べ替えると読みにくくなる
                # （worklist の F-23）。
                "order": position,
                "attribute": name,
                "value": translated(
                    display_value(value_en, value_zh, confidence),
                    translations["values"]),
                # **表示用の見出し。** 値と同じで、英語版が言っていればそれを、
                # 無ければ中文を訳したものを出す（`display_value` と同じ作法）。
                # 原文は `label_zh`/`label_en` に残る。
                "label": translated(label_en or label_zh, translations["labels"]),
                # 見出しの上の段。`Communication interfaces CAN` の
                # `Communication interfaces` で、表示側で剥がせるように分けて持つ。
                # **`label` の接頭辞**なので、こちらも表示用の綴りで置く。
                # **`label` を出した側の群を採る。** 英語版が見出しを1段で書き、
                # 中文版が2段で書くことがある（`ADTM` と `高级定时器`）ので、
                # 混ぜると英語の見出しに中文の群が付く。
                "group": translated(
                    en_groups.get(label_en, "") if label_en
                    else zh_groups.get(label_zh, ""), translations["labels"]),
                "label_zh": label_zh, "label_en": label_en,
                "confidence": confidence, "basis": basis,
            })
            sheet = row.get("datasheet", "")
            if zh_i is not None and en_i is not None and confidence == "confirmed":
                paired[(sheet, squeezed(label_zh))].add((label_en, out[-1]["group"]))
            elif not en_attrs:
                zh_only.append((out[-1], sheet))
    borrow_labels(zh_only, paired, translations["labels"])
    out.sort(key=lambda r: (r["part_number"], r["order"]))
    return out


def squeezed(label: str) -> str:
    """見出しの照合用の綴り。組版の空白と脚注の印を落とす（`高 级 定 时 器`・`X（1）`）。"""
    return re.sub(r"\s", "", FOOTNOTE_TAIL.sub("", str(label)))


def borrow_labels(zh_only: list[tuple[dict, str]], paired: dict, labels: dict) -> None:
    """中文版にしか列が無い型番の属性名を、同じ資料の兄弟の対から付ける（その場で書き換える）。

    片方の版だけが改版されて型番が増えると（CH32H417QFU6・CH32M007G8R7、2026-12-31）、
    その型番には英語の見出しが無く、属性名が中文か手書きの訳になって、同じ行なのに
    兄弟（`adtm`・`sram_core_1_hs_itcm`）と名前が違ってしまう。兄弟の行が両版の値の一致で
    対になっているなら、同じ中文の見出しは同じ行なので、その英語の見出しを使う。
    英語の見出しが1つに決まるときだけ。`label_en` は空のまま——この型番について英語版は
    何も言っていない。

    >>> row = {"part_number": "B", "attribute": "高_级", "label": "高 级", "group": "", "label_en": ""}
    >>> borrow_labels([(row, "X.PDF")], {("X.PDF", "高级"): {("ADTM", "Timer")}}, {})
    >>> row["attribute"], row["label"], row["group"], row["label_en"]
    ('adtm', 'ADTM', 'Timer', '')
    """
    used: dict[str, set[str]] = collections.defaultdict(set)
    for row, sheet in zh_only:
        found = paired.get((sheet, squeezed(row.get("label_zh") or row["label"])), set())
        if len(found) == 1:
            label, group = next(iter(found))
            row.update(attribute=attribute_name(label), label=translated(label, labels), group=group)
        while row["attribute"] in used[row["part_number"]]:
            row["attribute"] += "_"
        used[row["part_number"]].add(row["attribute"])


def errata_rows() -> list[dict]:
    """curated/errata.csv, carried into tables/ with its judgement attached.

    source_zh / source_en record where the statement appears in each
    edition (PDF page numbers, verified via pipeline/extract/scan_errata.py) --
    a datasheet, an application manual (`CH32H417RM.PDF p.374`), a **past
    edition** when WCH later removed the note (`CH32H417DS0.PDF@V1.8 p.4`), or
    `measured <date> (...)` for a bench measurement.  Both editions agreeing
    makes the row confirmed; a single edition stays reference.  The match
    column only serves scan_errata and is dropped.

    `measured` adds a bench measurement to a row the documents state
    (`<date> (<record>)`); it joins the basis as `measured:<date>(<record>)` and
    does not change the confidence, which the documents decide.

    `dissent` is a bench measurement that contradicts the documents' description
    (`<date> (<record>) | <what it shows>`): the row becomes conflict and the basis
    names it as `!measured:<date>(<record>)(description=<what it shows>)`.
    """
    path = REPO / "curated" / "errata.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row.pop("match", "")
        parts = []
        for lang in ("zh", "en"):
            source = row.pop(f"source_{lang}", "").strip()
            if source:
                doc, _, pages = source.partition(" ")
                parts.append(f"{doc}:{lang}({pages})")
        row["description_confidence"] = (
            "confirmed" if len(parts) == 2 else "reference")
        measured = row.pop("measured", "").strip()
        if measured:
            date, _, record = measured.partition(" ")
            parts.append(f"measured:{date}({record.strip().removeprefix('(').removesuffix(')')})")
        dissent = row.pop("dissent", "").strip()
        if dissent:
            where, _, shows = dissent.partition(" | ")
            date, _, record = where.partition(" ")
            parts.append(f"!measured:{date}({record.strip().removeprefix('(').removesuffix(')')})"
                         f"(description={shows.strip()})")
            row["description_confidence"] = "conflict"
        row["description_basis"] = "+".join(parts) or "manual:unsourced"
    return sorted(rows, key=lambda r: r["id"])


def core_rows() -> list[dict]:
    """One row per QingKe core: the master the series' core column joins to."""
    import json

    data = json.loads(CORE_FACTS.read_text())
    out = []
    for core, fact in sorted(data.get("cores", {}).items()):
        entry = {"core": core, "isa": fact.get("isa", ""), "xw": fact["xw"],
                 "manual": fact.get("manual", ""), "note": fact.get("note", "")}
        entry["isa_confidence"] = data.get("isa_confidence", "reference")
        entry["isa_basis"] = data.get("isa_basis", "")
        entry["xw_confidence"] = data["xw_confidence"]
        # 実機で確かめたコアは、その記録を足す（ArduinoCore-CH32RV の clang 評価）
        entry["xw_basis"] = "+".join(filter(None, [data["xw_basis"], fact.get("xw_measured", "")]))
        out.append(entry)
    return out


def family_rows(series: list[dict]) -> list[dict]:
    """One row per family: the top of the hierarchy, one mirror repository each.

    A family is the documentation unit -- the series that share datasheets, a
    reference manual and an EVT. Everything here is a roll-up of series.csv plus
    the document catalogue, so the whole tree is visible before descending.
    """
    documents = load_documents()
    grouped: dict[str, list[dict]] = collections.defaultdict(list)
    for row in series:
        grouped[row["family"]].append(row)
    out = []
    for family, members in sorted(grouped.items()):
        docs = documents.get(family, {})
        out.append({
            "family": family,
            "repository": f"ch32-riscv-ug/{family}",
            "series": ";".join(sorted(m["series"] for m in members)),
            "series_count": len(members),
            "part_number_count": sum(m["part_number_count"] for m in members),
            "cores": ";".join(sorted({m["core"] for m in members if m["core"]})),
            "datasheets": ";".join(sorted(docs.get("datasheet", []))),
            "reference_manuals": ";".join(sorted(docs.get("reference-manual", []))),
            "evt": ";".join(sorted(docs.get("evt", []))),
        })
    return out


if __name__ == "__main__":
    raise SystemExit(main())
