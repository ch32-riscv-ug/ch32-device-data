#!/usr/bin/env python3
"""レジスタマップを EVT device header から機械的に集める → tables/register_*.csv

consumer の R-20（レジスタマップ）の **機械的に集められる部分だけ**（2026-08-25）。
出所は 12 family すべてを覆う唯一の機械可読ソース、EVT の device header
（`ch32*.h`）。reference manual（zh）のレジスタ表で bit 位置を突き合わせる。

    register_blocks.csv    D-1  block（USART1）→ 型（USART）と base address
    registers.csv          D-3  型 × register → 構造体内の offset・幅・配列数
    register_fields.csv    D-4  register × bit define → bit 位置・mask・種類（field / 値）
    index/register_layouts.csv   D-5  型 × layout key（構造体と define 名の集合のハッシュ）

**header の作りで読み方が決まる。**

1. register は構造体のメンバー。`__IO uint32_t STATR;`。reserved は配列
   （`uint32_t RESERVED0[2];`）、幅は 8/16/32/64、**入れ子の union**（CH32H417 の
   TIM は 16bit 版と 32bit 版を union で重ねる）、**構造体型のメンバー**
   （`__IO USBSS_EP_TX_TypeDef EP_TX[7];`）がある。offset は位置で決まる
2. bit define は **banner コメント**が register を言う。define 名は言わない
   （`RCC_USART1EN` は APB2PCENR を含まない）:

       /*****  Bit definition for RCC_APB2PCENR register  *****/
       #define RCC_USART1EN   ((uint32_t)0x00004000) /* USART1 clock enable */

   banner の名前を register の識別子に使う（RM のレジスタ表と同じ綴り）。構造体の
   メンバーへの対応は付くものだけ付ける——`DMA_CNTR7` は `DMA_Channel_TypeDef.CNTR`
   のように **instance 番号が banner にだけ付く**ものがあり、名前から決まらない
   ものは offset を空で出す（消さない）
3. **値の列挙**は field の部分集合。`RCC_PLLMULL_3` は `RCC_PLLMULL` の中の値。
   同じ banner の中で、名前が親＋`_…` で mask が親に含まれるものを `kind=value` にする

**block は device header の外にもある**（2026-10-27、ArduinoCore の周辺の洗い直し）。
device header だけを読むと次が落ちる——どれも EVT に例題かドライバがある:

- 周辺の個別 header が構造体と pointer を持つ（`PIOC_SFR.h`・`ch32v205_pioc.h`・
  `ch32h417_pioc.h`。base の `PIOC_BASE` は device header にある）。同じ `inc/` の
  header で pointer の define を持つものを足す。型は pointer が指すものだけ採る
- コア側の周辺は `Core/core_riscv.h` に `PFIC_Type`・`SysTick_Type`（H417 は
  `HSEM_Type`・`IPC_Type`・`SysTick0/1` も）。綴りが `_Type` で base が数値の直書き
- **構造体が無く、register を番地のマクロで書く header**（V103 の `ch32v10x_usb.h`:
  `#define R8_USB_CTRL (*((PUINT8V)(0x40023400)))`）。block 名も型も header に無いので
  `MACRO_BLOCKS` で名前を決め、base は最小の番地、layout は空。RM の絶対アドレス表が
  同じ `R8_` の綴りなので、名前と番地の一致で確かめる

**header にあっても family に無い block** は `curated/register-blocks-absent.json` で
落とす（V103 の header は F103 大容量品の TIM5〜17・UART4/5・DMA2・DAC 等を持ったまま）。
人が datasheet と RM の章の適用範囲で判定した。項目が header から消えたら生成が落ちる。

**RM との突き合わせ**は2段。(1) レジスタ表: (register, field) の綴りが一致するもの
（`GPIOx_CFGLR` の `x`・`IDRy` の `y` は数字を落として比べる）で bit 位置が同じなら
confirmed、違えば conflict（両論を basis に）、RM に無ければ reference。RM の access と
reset を列で持つ。(2) **各章冒頭の絶対アドレス表**（`R32_PWR_CTLR | 0x40007000 | … |
復位値`）: EVT の base+offset と比べ、一致した block/register を confirmed に、違えば
conflict。RM の register 復位値もここから採る（`rm_reset`）。
**RM の読みは遅い**（family 1本 15秒〜数分）ので `--rm-cache` に JSON で置く。
`regenerate.py` は**渡さない**——cache は原本更新後も無検証で再利用されるため。

RM は `pipeline/extract/bundle_pages.py` から読む（sha 照合つき。凍結
`tools/build_registers.py` の移植＝退役 第9号）。field 表は
`pipeline/extract/rm/register_fields.py`（凍結 `tools/extract_registers.py` の移植）。
EVT のヘッダは mirror からそのまま読む——PDF ではないので構造化の対象外。
RM は目録の `repositories` で引く（`bundle_pages.rm_bundles`。凍結版の
`glob("datasheet_zh/*RM.PDF")[0] or glob("datasheet_en/...")` と 12 family 全部で
同じ文書になることを確かめてある）。

実行:
    uv run pipeline/extract/rm/extract_registers.py [--mirrors <dir>] [--out tables]
        [--rm-cache <dir>] [--family F]
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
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
import extract_addresses  # noqa: E402  EVTヘッダのbase（PDFは読まない）
import paths  # noqa: E402
import register_fields  # noqa: E402
MIRRORS = Path("/home/mt/dev_wch")

BLOCK_COLUMNS = ["family", "block", "type", "layout", "base_address", "confidence", "basis"]
REGISTER_COLUMNS = ["family", "type", "register", "offset", "width_bits", "count",
                    "rm_register", "rm_reset", "rm_address_check", "confidence", "basis"]
FIELD_COLUMNS = ["family", "register", "type", "member", "field", "define", "kind", "of_field",
                 "bits", "mask", "value", "description", "rm_access", "rm_reset", "confidence", "basis", "rm_access_confidence", "rm_access_basis"]

# **RM の access の語彙。** どの RM も冒頭の表で定義する（CH32H417RM.en p.2: `RO` Read-only,
# changed by hardware / `RZ` read clears / `WO` write only / `WA` write in Safe mode / `WZ` write, auto
# clear / `RW` / `RWA` / `RW1` write 1 valid / `RW0` write 0 valid / `RW1Z` write 1 to clear）。
# `W1`・`W0`・`RWO`・`R0` は定義に無い——本文の誤植（`0` と `O` の取り違えほか）で、綴りは資料の
# まま残し、`check_tables` が名前で固定する。
ACCESS_TERMS = ("RW1Z", "RWA", "RW1", "RW0", "RWO", "RW", "RO", "R0", "RZ",
                "WO", "W0", "W1", "WA", "WZ")
ACCESS_TOKEN = re.compile(r"(?<![A-Z0-9])(" + "|".join(ACCESS_TERMS) + r")(?![A-Z0-9])")


def access_term(cell: str) -> str:
    """access のセルから語を1つ。**en 版の表は説明の文字がこのセルに落ちる**ことがある
    （`RW t`・`1 0 RW0 o a`・`I RW i`）ので、語彙の語がちょうど1つあればそれを採り、
    無いか2つ以上なら読めなかったとして空を返す（`CFGCANM`・`Reserved` は別の行の誤読）。

    >>> access_term("RW"), access_term("1 0 RW0 o a"), access_term("I RW i"), access_term("CFGCANM")
    ('RW', 'RW0', 'RW', '')
    """
    found = ACCESS_TOKEN.findall(cell or "")
    return found[0] if len(found) == 1 else ""
LAYOUT_COLUMNS = ["family", "type", "layout", "registers", "fields", "size_bytes", "confidence", "basis"]

# 見出しは `register` の前の空白を落とすことがある（`Bit definition for AFIO_PCFR1register`。
# L103・V00x・V10x・V205・V20x・V30x・X035 の PCFR1、V30x・V407 の PCFR2）。空白を必須にすると見出しを
# 読み落とし、その register の field が直前の register（AFIO_ECR・GPIO_LCKR）に入っていた（2026-11-17）。
BANNER = re.compile(r"Bit definition for\s+(?P<register>\w+?)\s*register\b", re.IGNORECASE)
# `((uint32_t)0x0001)` / `(0x0001)` / `0x0001` / `(0x1U)`。ほかの形（`(1 << 3)`・別名）は採らない。
DEFINE = re.compile(r"^\s*#define\s+(?P<name>\w+)\s+"
                    r"(?:\(\s*\(\s*u?int(?:8|16|32|64)_t\s*\)\s*)?\(?\s*"
                    r"(?P<mask>0[xX][0-9A-Fa-f]+)[uUlL]*\s*\)?\s*\)?"
                    r"\s*(?:/\*+\s*(?P<comment>.*?)\s*\*+/)?\s*$")
# 型は `_TypeDef`、`core_riscv.h` だけ `_Type`（`((PFIC_Type *) 0xE000E000 )`）。
POINTER = re.compile(r"^\s*#define\s+(?P<block>\w+)\s+\(\(\s*(?P<type>\w+?)_Type(?:Def)?\s*\*\s*\)\s*"
                     r"(?P<base>\w+)\s*\)")
MEMBER = re.compile(r"^(?:__I?O?\s+|volatile\s+|const\s+)*"
                    r"(?P<type>u?int(?P<width>8|16|32|64)_t|(?P<struct>\w+)_TypeDef)\s+"
                    r"(?P<name>\w+)(?:\s*\[\s*(?P<count>0[xX][0-9A-Fa-f]+|\d+)\s*\])?\s*;")
# `typedef struct` / `typedef struct {` / `typedef struct __attribute__((packed))`（USBHSH 等）
TYPEDEF_START = re.compile(r"^\s*typedef\s+struct\b(?:\s+__attribute__\s*\(\(\w+\)\))?\s*\{?\s*$")
TYPEDEF_END = re.compile(r"^\s*\}\s*(?P<name>\w+?)_Type(?:Def)?\s*;")
# 構造体の無い header の register（`#define R8_USB_CTRL (*((PUINT8V)(0x40023400)))`）。
ADDRESS_MACRO = re.compile(r"^\s*#define\s+(?P<name>R(?:8|16|32)_\w+)\s+\(\*\(\(PUINT(?:8|16|32)V\)"
                           r"\(\s*(?P<address>0[xX][0-9A-Fa-f]+)\s*\)\)\)")
# 番地のマクロだけの header → block 名。header は名前を持たないので EVT の例題のフォルダ名
# （`EXAM/USB/USBFS`）と割り込みの本名（`USBFS_IRQn`。`USBHD_IRQn` はその別名）から決めた。
MACRO_BLOCKS = {"ch32v10x_usb.h": "USBFS"}
TRAILING_DIGITS = re.compile(r"(\D+?)(\d+)$")


def find_header(family_dir: Path) -> Path | None:
    found = sorted(family_dir.glob("EVT/**/Peripheral/inc/ch32*.h"))
    plain = [p for p in found if re.fullmatch(r"ch32[a-z0-9]+\.h", p.name, re.IGNORECASE)]
    return plain[0] if plain else (found[0] if found else None)


def extra_headers(header: Path) -> list[Path]:
    """device header の外で block を持つ header（docstring の「block は device header の外にも」）。

    同じ `inc/` の header で pointer の define か番地のマクロを持つものと、`SRC/Core/core_riscv.h`。
    """
    found = []
    for path in sorted(header.parent.glob("*.h")):
        if path == header:
            continue
        lines = path.read_text(errors="ignore").splitlines()
        if any(POINTER.match(line) or ADDRESS_MACRO.match(line) for line in lines):
            found.append(path)
    core = header.parents[2] / "Core" / "core_riscv.h"
    if core.exists():
        found.append(core)
    return found


# ---------------------------------------------------------------- 構造体

class Struct:
    def __init__(self, name: str):
        self.name = name
        self.members: list[dict] = []   # {name, offset, width_bits, count, type}
        self.size = 0


def read_structs(text: str) -> dict[str, Struct]:
    """`typedef struct {…} X_TypeDef;` を全部。入れ子の union / struct と構造体型メンバーを解く。

    union の中では全メンバーが union の先頭 offset から始まり、union の大きさは最大の
    メンバー。union 内の匿名 struct は順に並ぶ。構造体型メンバーの大きさは先に読んだ
    構造体から取る（header は使う前に定義している）。
    """
    structs: dict[str, Struct] = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if not TYPEDEF_START.match(lines[i]):
            i += 1
            continue
        # 本体を `} NAME_TypeDef;` まで集める
        body: list[str] = []
        j = i + 1
        end = None
        while j < len(lines):
            m = TYPEDEF_END.match(lines[j])
            if m:
                end = m.group("name")
                break
            body.append(lines[j])
            j += 1
        if end is None:
            i = j
            continue
        st = Struct(end)
        st.size = _parse_body(body, 0, st, structs)
        structs[end] = st
        i = j + 1
    return structs


def _parse_body(body: list[str], offset: int, st: Struct, structs: dict[str, Struct]) -> int:
    """body の行を offset から並べ、終端 offset を返す。union/struct の入れ子は再帰。"""
    k = 0
    while k < len(body):
        line = body[k].strip()
        if not line or line.startswith("//") or line.startswith("/*"):
            k += 1
            continue
        if re.match(r"^(union|struct)\s*\{?\s*$", line) or re.match(r"^(union|struct)\s*\{", line):
            kind = line.split()[0]
            # 対応する閉じ括弧を探す
            depth = 0
            inner: list[str] = []
            k2 = k
            opened = "{" in line
            while k2 < len(body):
                seg = body[k2]
                if k2 != k:
                    inner.append(seg)
                depth += seg.count("{") - seg.count("}")
                if k2 == k and not opened:
                    pass
                if (opened or k2 > k) and depth <= 0 and "}" in seg:
                    break
                k2 += 1
            # inner の最後の行は `};`（または `} name;`）——除く
            if inner and re.match(r"^\s*\}\s*\w*\s*;?\s*$", inner[-1]):
                inner = inner[:-1]
            # 先頭の `{` だけの行を除く
            if inner and inner[0].strip() == "{":
                inner = inner[1:]
            if kind == "union":
                ends = []
                for alt in _split_union(inner):
                    sub = Struct(st.name)
                    ends.append(_parse_body(alt, offset, sub, structs))
                    st.members.extend(sub.members)
                offset = max(ends) if ends else offset
            else:
                offset = _parse_body(inner, offset, st, structs)
            k = k2 + 1
            continue
        m = MEMBER.match(line)
        if m:
            raw = m.group("count") or "1"
            count = int(raw, 16) if raw[:2] in ("0x", "0X") else int(raw)
            if m.group("struct"):
                inner_struct = structs.get(m.group("struct"))
                width = (inner_struct.size if inner_struct else 4) * 8
            else:
                width = int(m.group("width"))
            st.members.append({"name": m.group("name"), "offset": offset,
                               "width_bits": width, "count": count,
                               "type": m.group("type")})
            offset += width // 8 * count
        k += 1
    return offset


def _split_union(inner: list[str]) -> list[list[str]]:
    """union の本体を選択肢（メンバー1つ、または匿名 struct 1つ）ごとに分ける。"""
    alts: list[list[str]] = []
    k = 0
    while k < len(inner):
        line = inner[k].strip()
        if not line or line.startswith("//"):
            k += 1
            continue
        if line.startswith("struct"):
            depth = 0
            block: list[str] = [inner[k]]
            k2 = k
            while k2 < len(inner):
                depth += inner[k2].count("{") - inner[k2].count("}")
                if k2 > k:
                    block.append(inner[k2])
                if depth <= 0 and "}" in inner[k2] and k2 > k:
                    break
                k2 += 1
            alts.append(block)
            k = k2 + 1
            continue
        alts.append([inner[k]])
        k += 1
    return alts


def flat_members(st: Struct, structs: dict[str, Struct]) -> list[dict]:
    """構造体型のメンバー（CAN の `sTxMailBox[3]`、USBSS の `EP_TX[7]`）を展開して
    `sTxMailBox[0].TXMIR` のように親からの offset で並べる。"""
    out: list[dict] = []
    for m in st.members:
        inner = structs.get(m["type"][:-len("_TypeDef")]) if m["type"].endswith("_TypeDef") else None
        if inner is None:
            out.append(m)
            continue
        for idx in range(m["count"]):
            prefix = f"{m['name']}[{idx}]." if m["count"] > 1 else f"{m['name']}."
            for sub in flat_members(inner, structs):
                out.append({**sub, "name": prefix + sub["name"],
                            "offset": m["offset"] + idx * inner.size + sub["offset"]})
    return out


# ---------------------------------------------------------------- bit define

def read_banners(text: str) -> list[tuple[str, list[dict]]]:
    """[(banner register, [define])]。banner に属さない define は採らない。"""
    out: list[tuple[str, list[dict]]] = []
    current: list[dict] | None = None
    for line in text.splitlines():
        b = BANNER.search(line)
        if b:
            current = []
            out.append((b.group("register"), current))
            continue
        if current is None:
            continue
        # banner の節は次の banner か、構造体/他の節見出しまで。`typedef` が出たら閉じる。
        if line.lstrip().startswith("typedef"):
            current = None
            continue
        d = DEFINE.match(line)
        if d:
            current.append({"name": d.group("name"), "mask": int(d.group("mask"), 16),
                            "comment": (d.group("comment") or "").strip()})
    return out


def bit_span(mask: int) -> tuple[int, int] | None:
    if mask == 0:
        return None
    lo = (mask & -mask).bit_length() - 1
    hi = mask.bit_length() - 1
    return (lo, hi) if mask == ((1 << (hi + 1)) - 1) ^ ((1 << lo) - 1) else None


def full_value_parent(name: str, mask: int, by_name: dict[str, dict]) -> dict | None:
    """フィールド全体と同じ mask を持つ**値**の親（`…_FULLREMAP` = 0b11）。

    親の探索は「自分より広い mask」を条件にするので、値がフィールドの全bitを立てる
    ものだと親が見つからず field に化けていた（V003〜V407 の `…_FULLREMAP` 20行）。
    同じ mask の親を認めるのは、**同じ親の下に、より狭い mask の値が他に在る**とき
    だけ——そうでなければ単なる別名で、値と決める根拠が無い。末尾が数字だけの名前
    （`MODE0_1`）は「フィールドの bit n」の慣例で列挙値ではないので対象にしない
    （CH32V006 の GPIO header は 1bit の `MODE0` に `MODE0_1` = 同じ mask を置いている）。

    >>> defs = {d["name"]: d for d in (
    ...     {"name": "AFIO_PCFR1_TIM1_REMAP", "mask": 0xC0},
    ...     {"name": "AFIO_PCFR1_TIM1_REMAP_PARTIALREMAP", "mask": 0x40},
    ...     {"name": "AFIO_PCFR1_TIM1_REMAP_FULLREMAP", "mask": 0xC0},
    ...     {"name": "X_EN", "mask": 0x1}, {"name": "X_EN_ALIAS", "mask": 0x1},
    ...     {"name": "G_MODE0", "mask": 0x1}, {"name": "G_MODE0_0", "mask": 0x0},
    ...     {"name": "G_MODE0_1", "mask": 0x1})}
    >>> full_value_parent("AFIO_PCFR1_TIM1_REMAP_FULLREMAP", 0xC0, defs)["name"]
    'AFIO_PCFR1_TIM1_REMAP'
    >>> full_value_parent("X_EN_ALIAS", 0x1, defs) is None
    True
    >>> full_value_parent("G_MODE0_1", 0x1, defs) is None
    True
    """
    if name.rsplit("_", 1)[-1].isdigit():
        return None
    stem = name
    while "_" in stem:
        stem = stem.rsplit("_", 1)[0]
        cand = by_name.get(stem)
        if cand is None or cand["mask"] != mask:
            continue
        siblings = [d for n, d in by_name.items()
                    if n.startswith(stem + "_") and n != name
                    and d["mask"] != mask and d["mask"] & mask == d["mask"]]
        return cand if siblings else None
    return None


def field_name(define: str, register: str, type_name: str) -> str:
    for prefix in (register + "_", type_name + "_"):
        if define.startswith(prefix) and len(define) > len(prefix):
            return define[len(prefix):]
    return define


FIRST_DIGITS = re.compile(r"\d+")


def member_at_address(address: int | None, blocks: dict[str, tuple[str, int]],
                      members: dict[str, list[dict]]) -> tuple[str, dict, str] | None:
    """RM の絶対アドレスが指す構造体のメンバー（配列なら要素）、無ければ None。

    **名前では引けない register がある。** CH32H417 の FMC は BCR と BTR が1つの
    配列に交互に入っていて（`FMC_Bank1.BTCR[8]`）、RM が書く `FMC_BCR1`/`FMC_BTR1`
    はどのメンバー名とも一致しません。CH32V006/X035 の `OPA_KEY`/`CMP_KEY` は
    header が `OPAKEY`/`CMPKEY` と綴ります。どちらも **RM の各章冒頭の絶対アドレス表**
    が番地を書いているので、block の base を引いて offset にすれば実体が決まる:
    `FMC_BCR1` 0x40025400 → `BTCR[0]`、`FMC_BTR1` 0x40025404 → `BTCR[1]`。

    アドレス表は元々 base+offset の**裏取り**（`check_addresses`）に使っていて、
    ここでは同じ表を**置き場所の出所**として読みます。読みが増えるのではなく、
    既に読んである番地を名前の代わりの鍵に使うだけなので、出所は変わりません。

    番地を含む block は **base が最大のもの**から順に試します（DMA1/DMA2 のように
    instance の base が近いことがあるため）。offset が要素の境界に載らないもの、
    メンバーの範囲外のものは採りません。
    """
    if address is None:
        return None
    for type_name, base in sorted(blocks.values(), key=lambda tb: -tb[1]):
        if base > address:
            continue
        offset = address - base
        for m in members.get(type_name, ()):
            width = int(m["width_bits"]) // 8
            if not width:
                continue
            span = m["offset"] + int(m["count"]) * width
            if not (m["offset"] <= offset < span):
                continue
            if (offset - m["offset"]) % width:
                continue
            index = (offset - m["offset"]) // width
            # `member` 欄の綴りは 1 起点で持つ（`resolve_member` と同じ約束）。
            return type_name, {**m, "struct": type_name,
                               "index": str(index + 1) if int(m["count"]) > 1 else ""}, ""
        # base が最大の block に載らなければ、その下の block は範囲外なので見ない。
        break
    return None


def member_named(name: str, structs: dict[str, Struct]) -> tuple[str, dict, str] | None:
    """その名前のメンバーを持つ構造体が1つだけなら (型, メンバー, 註)、他は None。

    **banner が型を名乗らないことがある。** EVT header の banner は `CMP_CTLR`
    とだけ書き、型は define の側にしかない（`OPA_CMP_CTLR_PSEL_0` の `OPA_`）。
    `resolve_member` は banner の先頭語を型として構造体を探すので、この形では
    `CMP_TypeDef が無い` で止まり、**field の member 欄が空のまま**になっていた。

    register 名**そのもの**をメンバー名として持つ構造体を全型から探し、1つに
    決まるときだけ採る。CH32M030 の `EXTEN_CTLR*`・`QII_CFGR`・`ISP_CTLR`、
    CH32V205/H417 の `CMP_CTLR`・`OPA_CTLR1` などで、`registers` 側と突き合わせて
    **344行が一意に決まり衝突は0件**だと実測した（worklist の R-20）。
    """
    owners = [st for st in structs.values()
              if name in {m["name"] for m in st.members}]
    if len(owners) != 1:
        return None
    st = owners[0]
    member = next(m for m in st.members if m["name"] == name)
    return st.name, {**member, "struct": st.name, "index": ""}, ""


def resolve_member(register: str, structs: dict[str, Struct]) -> tuple[str, dict | None, str]:
    """banner の register 名 → (型, メンバー, 註)。

    型は banner の先頭語（`RCC_APB2PCENR` → `RCC`）。メンバーは、その型で始まる
    構造体（`DMA` → `DMA_TypeDef` と `DMA_Channel_TypeDef`）の中から、
    (a) 名前そのまま、(b) 末尾の数字を落とした名前、(c) 配列名＋番号、
    (d) 入れ子構造体の配列（CAN の `CAN_TXMI0R` → `sTxMailBox[0].TXMIR`、
    `CAN_F3R2` → `sFilterRegister[3].FR2`。最初の数字列が添字）、
    (e) 名前の前方一致が1つだけ（`DMA_CFG4` → `CFGR`）、の順に探す。
    """
    type_name, _, rest = register.partition("_")
    if not rest:
        return type_name, None, "banner に register 名が無い"
    candidates = [s for s in structs.values()
                  if s.name == type_name or s.name.startswith(type_name + "_")]
    if not candidates:
        # banner が型を名乗らない形。型が分からないので下の梯子には入れず、
        # register 名そのままの一致だけを試す（`member_named` を参照）。
        found = member_named(register, structs)
        if found:
            return found
        return type_name, None, f"{type_name}_TypeDef が無い"
    ordered = sorted(candidates, key=lambda s: (s.name != type_name, len(s.name)))
    for st in ordered:
        names = {m["name"]: m for m in st.members}
        if rest in names:
            return type_name, {**names[rest], "struct": st.name, "index": ""}, ""
    # (a') メンバーが instance 番号付きの型名を前に付ける形（M030 の `TIM_TypeDef` は
    # `TIM1_AUX1`・`TIM1_AUX2` を持ち、banner は `TIM_AUX1`）。1つだけなら採る。
    prefixed = [(st, mm) for st in ordered for mm in st.members
                if re.fullmatch(rf"{re.escape(type_name)}\d+_{re.escape(rest)}", mm["name"])]
    if len(prefixed) == 1:
        st, mm = prefixed[0]
        return type_name, {**mm, "struct": st.name, "index": ""}, ""
    # (d) 入れ子構造体の配列。平坦化した名前 `sTxMailBox[0].TXMIR` と、banner の
    # 最初の数字列を添字として抜いた残り `TXMIR` を突き合わせる。
    first = FIRST_DIGITS.search(rest)
    if first:
        leaf = rest[:first.start()] + rest[first.end():]
        idx = int(first.group())
        for st in ordered:
            for m in flat_members(st, structs):
                if "." not in m["name"]:
                    continue
                head, _, tail = m["name"].rpartition(".")
                if tail == leaf and head.endswith(f"[{idx}]"):
                    return type_name, {**m, "struct": st.name, "index": ""}, ""
    m = TRAILING_DIGITS.match(rest)
    if m:
        stem, digits = m.groups()
        for st in sorted(candidates, key=lambda s: (s.name != type_name, len(s.name))):
            names = {mm["name"]: mm for mm in st.members}
            if stem in names and names[stem]["count"] > 1:
                return type_name, {**names[stem], "struct": st.name, "index": digits}, ""
            if stem in names:
                return type_name, {**names[stem], "struct": st.name, "index": digits}, \
                    "banner は instance 番号付き（構造体は instance ごと）"
    # (e) 前方一致が1つだけ（`DMA_CFG4` → `DMA_Channel.CFGR`、`RTC_PSCH` → `PSCRH` は不可）
    if m:
        stem, digits = m.groups()
        hits = [(st, mm) for st in ordered for mm in st.members
                if mm["name"].startswith(stem) and "." not in mm["name"]
                and not mm["name"].upper().startswith("RESERVED")]
        if len(hits) == 1:
            st, mm = hits[0]
            return type_name, {**mm, "struct": st.name, "index": digits}, \
                "banner は instance 番号付き（構造体は instance ごと）"
    # 最後の手: 型を問わず、その名前のメンバーを持つ構造体が1つだけならそれ
    # （FLASH の option byte は `OB_TypeDef` に居る——banner は `FLASH_RDPR`）。
    owners = [st for st in structs.values() if rest in {m["name"] for m in st.members}]
    if len(owners) == 1:
        st = owners[0]
        member = next(m for m in st.members if m["name"] == rest)
        return type_name, {**member, "struct": st.name, "index": ""}, ""
    # banner が型を名乗らないだけで、名前そのままなら決まることがある。
    found = member_named(register, structs)
    if found:
        return found
    return type_name, None, "構造体に同名のメンバーが無い"


# ---------------------------------------------------------------- RM

def rm_key(name: str) -> str:
    """`GPIOx_CFGLR` と `GPIO_CFGLR`、`TIM1_CTLR1` と `TIM_CTLR1` を同じ鍵に。

    RM の field 表は register を幅つきで書くことがある（`R32_ARGB_DAT_ARR`。V407・X315 の ARGB 章
    など）。幅の接頭辞は外す——外さないと鍵が `R_ARGB_DAT_ARR` になって header の `ARGB_DAT_ARR`
    と結び付かず、bit 位置の照合が素通りしていた（V407 の DAT_ARR は header 12 bit・RM 10 bit。
    2026-11-17）。

    >>> rm_key("R32_ARGB_DAT_ARR"), rm_key("ARGB_DAT_ARR"), rm_key("GPIOx_CFGLR")
    ('ARGB_DAT_ARR', 'ARGB_DAT_ARR', 'GPIO_CFGLR')
    """
    name = re.sub(r"^R(?:8|16|32)_", "", name.upper())
    head, _, rest = name.partition("_")
    head = re.sub(r"\d+$|X$", "", head)
    return f"{head}_{rest}"


def field_key(name: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def rm_bundle(family: str) -> tuple[str, str] | None:
    """family → (bundle名, 原本のPDF名)。中文版があればそれ、無ければ英語版。

    凍結版の `glob("datasheet_zh/*RM.PDF") or glob("datasheet_en/*RM.PDF")` の先頭と
    同じ文書になる（目録で引く。退役 第3号で 12 family 全部を確認済み）。
    """
    editions = bundle_pages.rm_bundles(family)
    picked = editions.get("zh") or editions.get("en")
    if picked is None:
        return None
    bundle, document = picked
    return bundle.name, document


def rm_fields(family: str, cache: Path | None, lang: str | None = None) -> tuple[dict, str]:
    """RM の field 定義。`lang` を省くと zh 版（無ければ en 版）＝従来どおり。`lang="en"` は
    access を両版で照合するための英語版（zh 版しか無い family、en 版しか無い family は空）。"""
    if lang is None:
        picked = rm_bundle(family)
    else:
        editions = bundle_pages.rm_bundles(family)
        picked = ((editions[lang][0].name, editions[lang][1])
                  if lang in editions and "zh" in editions else None)
    if picked is None:
        return {}, ""
    bundle, document = picked
    cached = cache / (f"{family}.json" if lang is None else f"{family}.{lang}.json") if cache else None
    if cached and cached.exists():
        fields = json.loads(cached.read_text(encoding="utf-8"))
    else:
        fields, _ = register_fields.extract(bundle, None)
        if cached:
            cached.parent.mkdir(parents=True, exist_ok=True)
            cached.write_text(json.dumps(fields, ensure_ascii=False), encoding="utf-8")
    out: dict = {}
    for f in fields:
        # 幅の広い「field」は見出しの走り過ぎ（DMA の NDT 等が別 register に付く）の
        # 疑いがあるが、ここでは名前一致だけで採るので害は小さい。
        out.setdefault((rm_key(f["register"]), field_key(f["field"])), f)
    registers = {rm_key(f["register"]): f["register"] for f in fields}
    out["__registers__"] = registers
    return out, document


# ---------------------------------------------------------------- RM の絶対アドレス表

# RM zh 版の各章冒頭にある表: `R32_PWR_CTLR | 0x40007000 | 电源控制寄存器 | 0x00000000`。
# register の絶対アドレスと復位値を言う。D-1（base）と D-3（offset）の**独立した裏取り**。
ADDR_NAME = re.compile(r"^R(?:8|16|32)_(?P<name>\w+)$")
HEX32 = re.compile(r"^0x[0-9A-Fa-f]{8}$")


def rm_addresses(family: str, cache: Path | None) -> tuple[list[dict], str]:
    """[{name, address, reset}] を RM の表から（各章冒頭の絶対アドレス表）。"""
    picked = rm_bundle(family)
    if picked is None:
        return [], ""
    bundle, document = picked
    cached = cache / f"{family}.addr.json" if cache else None
    if cached and cached.exists():
        return json.loads(cached.read_text(encoding="utf-8")), document
    rows: list[dict] = []
    for page in bundle_pages.pages(bundle):
        text = page.get("text") or ""
        if "R32_" in text or "R16_" in text or "R8_" in text:
            for table in bundle_pages.extracted_tables(page):
                for row in table:
                    cells = [(c or "").replace("\n", "").replace(" ", "").strip() for c in row]
                    for i, cell in enumerate(cells[:-1]):
                        m = ADDR_NAME.match(cell)
                        if m and HEX32.match(cells[i + 1]):
                            rows.append({"name": m.group("name"),
                                         "address": int(cells[i + 1], 16),
                                         "reset": cells[i + 3] if len(cells) > i + 3 else ""})
                            break
    if cached:
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return rows, document


def locate(reg: str, offsets: dict[str, dict], block: str, block_name: str) -> list[tuple[str, int]]:
    """RM の register 名に当たり得る header のメンバー [(メンバー名, block 内 offset)]。

    (a) 同名、(b) block 名付き（`EXTEN_TypeDef.EXTEN_CTR`、union の32bit側
    `USBPD_TypeDef.USBPD_STATUS`——8bit の `STATUS` と**両方**返す。RM の
    `R32_USBPD_STATUS` は32bit側なので、どちらかが番地と合えばよい）、(c) 配列＋番号
    （`AFIO_EXTICR1` → `EXTICR[0]`）、(d) instance 番号が block 側にある
    （`DMA_CFGR3` → `DMA1_Channel3.CFGR`）、(e) 入れ子構造体の配列
    （`CAN1_F0R1` → `sFilterRegister[0].FR1`、`TXMI0R` → `sTxMailBox[0].TXMIR`）。
    """
    found: list[tuple[str, int]] = []
    if reg in offsets:
        found.append((reg, offsets[reg]["offset"]))
    if f"{block_name}_{reg}" in offsets:
        found.append((f"{block_name}_{reg}", offsets[f"{block_name}_{reg}"]["offset"]))
    if found:
        return found
    m = TRAILING_DIGITS.match(reg)
    if m:
        stem, digits = m.groups()
        if stem in offsets:
            member = offsets[stem]
            # 番号は 1 始まり（`EXTICR1`）とも 0 始まり（core の `HSEM_RX0`・`PFIC_VTFADDRR0`）
            # とも振られる。両方返し、番地と合う方を採る（(b) と同じ）。
            step = member["width_bits"] // 8
            n = int(digits)
            indexed = [(stem, member["offset"] + i * step) for i in (n - 1, n)
                       if member["count"] > 1 and 0 <= i < member["count"]]
            if indexed:
                return indexed
            if block.endswith(digits):
                return [(stem, member["offset"])]
    first = FIRST_DIGITS.search(reg)
    if first:
        leaf = reg[:first.start()] + reg[first.end():]
        idx = int(first.group())
        for name, member in offsets.items():
            head, _, tail = name.rpartition(".")
            if tail == leaf and head.endswith(f"[{idx}]"):
                return [(name, member["offset"])]
    return []


def check_addresses(rows: list[dict], blocks: dict[str, tuple[str, int]],
                    registers: dict[str, dict[str, dict]]) -> tuple[dict, dict, set]:
    """RM の行を (block, register) に解いて EVT の base+offset と比べる。

    返り値: ({(type, register): {"ok": n, "bad": [addr], "reset": set}},
             {block: ok 件数}, 解けなかった名前の集合)。
    `R32_GPIOx_CFGLR` の x は任意の instance——どれかの instance の番地と合えば ok。
    名前の `_` の切り方は block 名が blocks に居る位置で決める（`EXTEN_CTR` は
    block `EXTEN` + register `CTR`）。
    """
    per_register: dict = collections.defaultdict(lambda: {"ok": 0, "bad": [], "reset": set()})
    per_block: dict = collections.Counter()
    unresolved: set[str] = set()
    for r in rows:
        parts = r["name"].split("_")
        hit = False
        for k in range(1, len(parts)):
            block_name, reg = "_".join(parts[:k]), "_".join(parts[k:])
            if block_name in blocks:
                names = [block_name]
            elif "x" in block_name:
                pattern = re.compile("^" + re.escape(block_name).replace("x", "[A-Za-z0-9]+") + "$")
                names = [b for b in blocks if pattern.match(b)]
            else:
                # RM は instance を書かないことがある（`R32_ADC_CTLR1` で header は `ADC1`）。
                # 型が一致する block、または block 名＋数字の block を候補に。
                names = [b for b, (t, _) in blocks.items()
                         if t == block_name or re.fullmatch(re.escape(block_name) + r"\d+", b)]
            if not names:
                continue
            # `R32_DMA_CFGR3` は header の `DMA1_Channel3.CFGR`——register 名の末尾の
            # 数字が instance を選ぶ。block 名で始まる block も候補に入れる。
            names = list(dict.fromkeys(names + [b for b in blocks if b.startswith(block_name)]))
            matched = False
            for b in names:
                type_name, base = blocks[b]
                located = locate(reg, registers.get(type_name, {}), b, block_name)
                if not located:
                    continue
                hit = True
                hit_base = base
                key = (type_name, located[0][0])
                for use, offset in located:
                    if base + offset == r["address"]:
                        per_register[(type_name, use)]["ok"] += 1
                        per_block[b] += 1
                        if r["reset"]:
                            per_register[(type_name, use)]["reset"].add(r["reset"])
                        matched = True
                        break
                if matched:
                    break
            if hit and not matched:
                # 食い違いは offset で持つ（行の列）。RM の絶対番地 − その block の base。
                per_register[key]["bad"].append(r["address"] - hit_base)
            if hit:
                break
        if not hit:
            unresolved.add(r["name"])
    return per_register, per_block, unresolved


# ---------------------------------------------------------------- main

def drop_absent(family: str, blocks: dict[str, tuple[str, int]]) -> dict[str, str]:
    """`curated/register-blocks-absent.json` の block を blocks から落とす → {block: 型}。

    項目が header の block に無ければ生成を落とす（header が直ったら表から消す合図）。
    """
    data = json.loads((paths.CURATED / "register-blocks-absent.json").read_text(encoding="utf-8"))
    dropped: dict[str, str] = {}
    for block in data["absent"].get(family, {}):
        if block not in blocks:
            raise SystemExit(f"{family}: curated/register-blocks-absent.json の {block} が "
                             "header の block に無い——表から消す")
        dropped[block] = blocks.pop(block)[0]
    return dropped


def load_measured() -> dict[tuple[str, str, str], dict]:
    """curated/register-fields-measured.json — 資料と実機、または資料どうしが食い違う field の実測。

    **行は作らない。** 資料が既に述べている field の位置を決めるためだけに効く
    （`settle_measured`）。
    """
    path = REPO / "curated" / "register-fields-measured.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {(m["family"], m["register"], m["field"]): m for m in data.get("measured", [])}


def bits_text(span: tuple[int, int]) -> str:
    """(下位, 上位) → `hi:lo`、1 bit なら番号だけ。

    >>> bits_text((1, 2)), bits_text((3, 3))
    ('2:1', '3')
    """
    lo, hi = span
    return str(lo) if lo == hi else f"{hi}:{lo}"


def bits_span(bits: str) -> tuple[int, int]:
    """`bits_text` の逆。

    >>> bits_span("2:1"), bits_span("3")
    ((1, 2), (3, 3))
    """
    hi, _, lo = bits.partition(":")
    return int(lo or hi), int(hi)


def settle_measured(evt: str, evt_span: tuple[int, int], rm: str,
                    rm_span: tuple[int, int] | None, fact: dict) -> tuple[str, int, str, str]:
    """実測の位置を採り、違うことを言う資料に `!` を付ける → (bits, mask, confidence, basis)。

    行の `bits` と `basis` の `!` が同じ値を基準にするように、証拠の段で採る。資料が1つでも
    実測と違えば `conflict`（header と RM が揃って違う V307 の `RNG_CR` の `RNGEN` も）。

    >>> fact = {"method": "write-readback", "probe": "ch32rv", "bits": "2:1"}
    >>> settle_measured("evt(a.h)", (2, 2), "rm:A.PDF", (2, 2), fact)
    ('2:1', 6, 'conflict', 'write-readback:ch32rv(bits=2:1)+!evt(a.h)(bits=2)+!rm:A.PDF(bits=2)')
    >>> settle_measured("evt(a.h)", (1, 2), "rm:A.PDF", (2, 2), fact)
    ('2:1', 6, 'conflict', 'evt(a.h)+write-readback:ch32rv(bits=2:1)+!rm:A.PDF(bits=2)')
    >>> settle_measured("evt(a.h)", (1, 2), "", None, fact)
    ('2:1', 6, 'confirmed', 'evt(a.h)+write-readback:ch32rv(bits=2:1)')
    """
    span = bits_span(fact["bits"])
    agree, differ = [], []
    for source, said in ((evt, evt_span), (rm, rm_span)):
        if said == span:
            agree.append(source)
        elif said:
            differ.append(f"!{source}(bits={bits_text(said)})")
    agree.append(f"{fact['method']}:{fact['probe']}(bits={fact['bits']})")
    mask = ((1 << (span[1] - span[0] + 1)) - 1) << span[0]
    return fact["bits"], mask, "conflict" if differ else "confirmed", "+".join(agree + differ)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mirrors", type=Path, default=MIRRORS)
    ap.add_argument("--out", type=Path, default=None, help="override the output directory (tests)")
    ap.add_argument("--rm-cache", type=Path, default=None)
    ap.add_argument("--family", action="append", default=None)
    ap.add_argument("--no-rm", action="store_true", help="RM を読まない（速い。全行 reference）")
    args = ap.parse_args()

    with paths.table("families").open(newline="", encoding="utf-8") as f:
        families = [r["family"] for r in csv.DictReader(f)]
    if args.family:
        families = [x for x in families if x in set(args.family)]

    measured = load_measured()
    blocks_out: list[dict] = []
    regs_out: list[dict] = []
    fields_out: list[dict] = []
    layouts_out: list[dict] = []
    notes: list[str] = []

    for family in families:
        family_dir = args.mirrors / family
        header = find_header(family_dir)
        if header is None:
            notes.append(f"{family}: device header が無い")
            continue
        text = header.read_text(errors="ignore")
        lines = text.splitlines()
        structs = read_structs(text)
        bases = extract_addresses.bases(lines)
        banners = read_banners(text)
        manual, manual_name = ({}, "") if args.no_rm else rm_fields(family, args.rm_cache)
        # access を両版で照合する英語版（R-33 の調べ、2026-10-01）。bit の位置の照合は従来どおり
        # zh 版だけで、行の confidence・basis は bit の位置の確度のまま。access の確度と出所は
        # `rm_access_confidence`・`rm_access_basis` に置く（`products` の列ごとの確度と同じ形）。
        manual_en, manual_en_name = ({}, "") if args.no_rm else rm_fields(family, args.rm_cache, "en")
        rm_registers = manual.get("__registers__", {})
        evt = f"evt({header.name})"

        # device header の外の block（docstring）。型は pointer が指すものだけ足し、出所を型ごとに持つ。
        evt_of: dict[str, str] = {}
        pointers: list[tuple[re.Match, str]] = [(p, evt) for p in map(POINTER.match, lines) if p]
        macro_blocks: list[tuple[str, int, dict[str, int], str]] = []
        for extra in extra_headers(header):
            extra_lines = extra.read_text(errors="ignore").splitlines()
            source = f"evt({extra.name})"
            found = [p for p in map(POINTER.match, extra_lines) if p]
            pointers += [(p, source) for p in found]
            used = {p.group("type") for p in found}
            for name, st in read_structs("\n".join(extra_lines)).items():
                if name in used and name not in structs:
                    structs[name] = st
                    evt_of[name] = source
            macros = {m.group("name"): int(m.group("address"), 16)
                      for m in map(ADDRESS_MACRO.match, extra_lines) if m}
            if macros and not found:
                block = MACRO_BLOCKS.get(extra.name)
                if block is None:
                    notes.append(f"{family}: {extra.name} は番地のマクロだけで block 名が無い（MACRO_BLOCKS）")
                    continue
                macro_blocks.append((block, min(macros.values()), macros, source))

        # define 名の集合を型ごとに（layout key の材料）
        defines_of_type: dict[str, set[str]] = collections.defaultdict(set)
        for register, defs in banners:
            type_name = register.partition("_")[0]
            defines_of_type[type_name].update(d["name"] for d in defs)

        # layout key
        layout_of: dict[str, str] = {}
        for st in structs.values():
            type_name = st.name
            material = "|".join(f"{m['name']}@{m['offset']}:{m['width_bits']}x{m['count']}"
                                for m in st.members)
            material += "||" + ",".join(sorted(defines_of_type.get(type_name, ())))
            layout_of[type_name] = hashlib.sha1(material.encode()).hexdigest()[:8]
            layouts_out.append({
                "family": family, "type": type_name, "layout": layout_of[type_name],
                "registers": sum(1 for m in st.members if not m["name"].upper().startswith("RESERVED")),
                "fields": len(defines_of_type.get(type_name, ())),
                "size_bytes": st.size, "confidence": "reference",
                "basis": evt_of.get(type_name, evt),
            })

        # blocks
        blocks_here: dict[str, tuple[str, int]] = {}
        block_source: dict[str, str] = {}
        for p, source in pointers:
            raw = p.group("base")
            base = int(raw, 16) if raw[:2] in ("0x", "0X") else bases.get(raw)
            if base is None:
                notes.append(f"{family}: {p.group('block')} の base {raw} を解けない")
                continue
            blocks_here[p.group("block")] = (p.group("type"), base)
            block_source[p.group("block")] = source
        dropped = drop_absent(family, blocks_here)
        if dropped:
            notes.append(f"{family}: 実在しない block として落とした"
                         f"（curated/register-blocks-absent.json）: {', '.join(sorted(dropped))}")
        # block が全部落ちた型は register・field・layout も幻（V103 の DAC）。
        gone = set(dropped.values()) - {t for t, _ in blocks_here.values()}
        layouts_out[:] = [r for r in layouts_out if not (r["family"] == family and r["type"] in gone)]
        for type_name in gone:
            structs.pop(type_name, None)
        # banner は device header にだけある。外の header の型を混ぜると「型を問わず名前が
        # 1つだけ」の段が誤って結ぶ（H417 の `ECDC_KEY` → `HSEM.KEY`）。
        banner_structs = {name: st for name, st in structs.items() if name not in evt_of}
        banners = [(register, defs) for register, defs in banners
                   if resolve_member(register, banner_structs)[0] not in gone
                   and register.partition("_")[0] not in gone]
        for block, base, macros, source in macro_blocks:
            if block in blocks_here:
                notes.append(f"{family}: 番地のマクロの block {block} が pointer の block と重なる")
                continue
            blocks_here[block] = (block, base)
            block_source[block] = source

        # registers（構造体のメンバー。reserved は出さない）
        regs_here: dict[str, dict[str, dict]] = collections.defaultdict(dict)
        members_here: dict[str, list[dict]] = {}
        for st in structs.values():
            members_here[st.name] = [m for m in flat_members(st, structs)
                                     if "RESERVED" not in m["name"].upper()]
            for m in members_here[st.name]:
                regs_here[st.name][m["name"]] = m

        # RM の絶対アドレス表で base+offset を裏取り
        per_register: dict = {}
        per_block: dict = {}
        addr_name = ""
        if not args.no_rm:
            addr_rows, addr_name = rm_addresses(family, args.rm_cache)
            per_register, per_block, unresolved_addr = check_addresses(addr_rows, blocks_here, regs_here)
            checked = sum(v["ok"] for v in per_register.values())
            bad = sum(len(v["bad"]) for v in per_register.values())
            notes.append(f"{family}: RM のアドレス表 {len(addr_rows)} 行 → 一致 {checked}・"
                         f"不一致 {bad}・解けない名前 {len(unresolved_addr)}"
                         + (f"（例: {', '.join(sorted(unresolved_addr)[:6])}）" if unresolved_addr else ""))

        # 番地のマクロの block は RM の絶対アドレス表と名前（`R8_USB_CTRL`）と番地で突き合わせる。
        # RM 側の名前は `R8_` を落としてある（ADDR_NAME）。同じ名前が別の番地で2度出る
        # （V103 の UEP0_T_LEN は device 0x40023420 と 0x40023430 の2表）ので集合で引く。
        rm_addresses_of: dict[str, set[int]] = collections.defaultdict(set)
        for r in ([] if args.no_rm else addr_rows):
            rm_addresses_of[r["name"]].add(r["address"])
        for block, _, macros, _ in macro_blocks:
            if blocks_here.get(block) == (block, min(macros.values())):
                per_block[block] = sum(1 for name, address in macros.items()
                                       if address in rm_addresses_of.get(ADDR_NAME.match(name)["name"], ()))
        for block, (type_name, base) in blocks_here.items():
            ok = per_block.get(block, 0)
            blocks_out.append({
                "family": family, "block": block, "type": type_name,
                "layout": layout_of.get(type_name, ""),
                "base_address": f"{base:#010x}",
                "confidence": "confirmed" if ok else "reference",
                "basis": block_source[block] + (f"+rm-address:{addr_name}" if ok else ""),
            })

        for type_name, members in members_here.items():
            for m in members:
                rm_name = rm_registers.get(rm_key(f"{type_name}_{m['name']}"), "")
                found = per_register.get((type_name, m["name"]))
                confidence, basis, check_text, reset = "reference", [evt_of.get(type_name, evt)], "", ""
                if rm_name:
                    confidence = "confirmed"
                    basis.append(f"rm:{manual_name}")
                if found and found["ok"]:
                    confidence = "confirmed"
                    check_text = f"ok:{found['ok']}"
                    basis.append(f"rm-address:{addr_name}")
                    reset = ";".join(sorted(found["reset"]))
                if found and found["bad"]:
                    confidence = "conflict"
                    check_text = (check_text + ";" if check_text else "") + f"mismatch:{len(found['bad'])}"
                    basis.append(f"!rm-address:{addr_name}(offset={found['bad'][0]:#05x})")
                regs_out.append({
                    "family": family, "type": type_name, "register": m["name"],
                    "offset": f"{m['offset']:#05x}", "width_bits": m["width_bits"],
                    "count": m["count"], "rm_register": rm_name, "rm_reset": reset,
                    "rm_address_check": check_text,
                    "confidence": confidence, "basis": "+".join(basis),
                })

        # fields
        unresolved = collections.Counter()
        # RM の絶対アドレス表を名前の代わりの鍵に使う（`member_at_address`）。
        addr_of = {r["name"]: r["address"] for r in addr_rows} if not args.no_rm else {}
        for register, defs in banners:
            type_name, member, why = resolve_member(register, banner_structs)
            if member is None:
                placed = member_at_address(addr_of.get(register), blocks_here, members_here)
                if placed:
                    type_name, member, why = placed
            if member is None:
                unresolved[why] += 1
            by_name = {d["name"]: d for d in defs}
            for d in defs:
                name, mask = d["name"], d["mask"]
                span = bit_span(mask)
                kind, of_field, value = "field", "", ""
                # 値の列挙: 親（名前が接頭辞・mask が包含・自分より広い）があるか
                parent = None
                stem = name
                while "_" in stem:
                    stem = stem.rsplit("_", 1)[0]
                    cand = by_name.get(stem)
                    if cand and cand["mask"] != mask and cand["mask"] & mask == mask:
                        parent = cand
                        break
                if parent is None:
                    parent = full_value_parent(name, mask, by_name)
                if parent:
                    kind, of_field = "value", field_name(parent["name"], register, type_name)
                    pspan = bit_span(parent["mask"])
                    if pspan:
                        value = str(mask >> pspan[0])
                elif mask == 0:
                    # mask 0 は field ではあり得ない。親が名前で見つからない値の列挙
                    # （`RCC_MCO_NOCLOCK` の親が `RCC_CFGR0_MCO` と綴られる等）。
                    kind, value = "value", "0"
                fname = field_name(name, register, type_name)
                bits = "" if span is None else (f"{span[0]}" if span[0] == span[1]
                                                else f"{span[1]}:{span[0]}")
                confidence, basis = "reference", [evt_of.get(type_name, evt)]
                rm_span = None
                rm_access = rm_reset = access_confidence = access_basis = ""
                said = manual.get((rm_key(register), field_key(fname))) if kind == "field" else None
                if said:
                    rm_access = said.get("access") or ""
                    if rm_access:
                        other = manual_en.get((rm_key(register), field_key(fname)))
                        en_access = access_term(other.get("access") or "") if other else ""
                        zh_basis = f"{manual_name}:zh"
                        if not en_access:
                            access_confidence, access_basis = "reference", zh_basis
                        elif en_access == rm_access:
                            access_confidence = "confirmed"
                            access_basis = f"{zh_basis}+{manual_en_name}:en"
                        else:
                            access_confidence = "conflict"
                            access_basis = f"{zh_basis}+!{manual_en_name}:en(rm_access={en_access})"
                    rm_reset = "" if said.get("reset_value") is None else str(said["reset_value"])
                    lo, width = said["bit_offset"], said["bit_width"]
                    rm_span = (lo, lo + width - 1)
                    if span and (lo, lo + width - 1) == span:
                        confidence = "confirmed"
                        basis.append(f"rm:{manual_name}")
                    elif span:
                        confidence = "conflict"
                        basis.append(f"!rm:{manual_name}(bits={lo + width - 1}:{lo})")
                fact = measured.get((family, register, fname)) if kind == "field" else None
                if fact and fact.get("writable") is False:
                    # 資料（header と RM）は field を書くが、実機では書けない（X035 の USART1 の
                    # CTLR2 の LBCL/CPHA/CPOL）。位置は資料のまま、実機を異論として残す。
                    confidence = "conflict"
                    basis.append(f"!{fact['method']}:{fact['probe']}(writable=0)")
                elif fact:
                    bits, mask, confidence, settled = settle_measured(
                        basis[0], span, f"rm:{manual_name}", rm_span, fact)
                    basis = [settled]
                fields_out.append({
                    "family": family, "register": register, "type": type_name,
                    "member": (f"{member['struct']}.{member['name']}"
                               + (f"[{int(member['index']) - 1}]" if member["index"] and member["count"] > 1 else "")
                               if member else ""),
                    # `field` は読むための名前（型・register の接頭辞を落とした）、
                    # `define` は EVT header の綴りそのまま——証拠へ戻る鍵。
                    "field": fname, "define": name, "kind": kind, "of_field": of_field,
                    "bits": bits, "mask": f"{mask:#x}", "value": value,
                    "description": d["comment"], "rm_access": rm_access, "rm_reset": rm_reset,
                    "rm_access_confidence": access_confidence, "rm_access_basis": access_basis,
                    "confidence": confidence, "basis": "+".join(basis),
                })
        for why, n in unresolved.items():
            notes.append(f"{family}: banner {n} 件を構造体のメンバーに結べない——{why}")
        missing = sorted({register for register, _ in banners
                          if resolve_member(register, banner_structs)[1] is None})
        if missing:
            notes.append(f"{family}: 結べない banner: {', '.join(missing[:12])}"
                         + (" …" if len(missing) > 12 else ""))

    # 出力
    def write(dest: Path, columns: list[str], rows: list[dict], key) -> None:
        rows.sort(key=key)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if args.family:
            # 部分実行は既存の他 family の行を保つ
            try:
                with dest.open(newline="", encoding="utf-8") as f:
                    keep = [r for r in csv.DictReader(f) if r["family"] not in set(args.family)]
            except FileNotFoundError:
                keep = []
            rows = sorted(keep + rows, key=key)
        with dest.open("w", encoding="utf-8", newline="") as out:
            w = csv.DictWriter(out, fieldnames=columns)
            w.writeheader()
            w.writerows({c: r.get(c, "") for c in columns} for r in rows)
        tally = collections.Counter(r["confidence"] for r in rows)
        print(f"{dest}: {len(rows)} 行  {dict(tally)}", file=sys.stderr)

    write(paths.table("register_blocks", args.out), BLOCK_COLUMNS, blocks_out,
          lambda r: (r["family"], int(r["base_address"], 16), r["block"]))
    write(paths.table("registers", args.out), REGISTER_COLUMNS, regs_out,
          lambda r: (r["family"], r["type"], int(r["offset"], 16), r["register"]))
    write(paths.table("register_fields", args.out), FIELD_COLUMNS, fields_out,
          lambda r: (r["family"], r["register"], int(r["mask"], 16), r["field"]))
    write(paths.index("register_layouts", args.out), LAYOUT_COLUMNS, layouts_out,
          lambda r: (r["family"], r["type"]))
    for note in dict.fromkeys(notes):
        print(f"  - {note}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
