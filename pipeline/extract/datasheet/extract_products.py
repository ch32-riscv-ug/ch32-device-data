#!/usr/bin/env python3
"""Extract the per-SKU product comparison table from a datasheet.

This is the table that enumerates every orderable model with its memory, pin count
and peripheral counts. It is the source for the SKU universe itself, and for the
identity, memory, package and peripheral parts of a record.

Two layouts occur. CH32V003 and CH32V006 give one row per model:

    Model         | Flash memory | SRAM | Pin No. | ... | Package Form
    CH32V003F4P6  | 16K          | 2K   | 20      | ... | TSSOP20

CH32M030 and CH32L103 transpose it, one column per model:

    Model/Resource |      | C8U3 | C8T7 | ...
    Pin Number     |      | 48   | 48   | ...

Values are kept under the document's own labels rather than mapped onto schema
fields, so nothing is lost before the shape of the record is settled.

Usage:
    uv run pipeline/extract/datasheet/extract_products.py <bundle名 or datasheet.pdf> [--emit]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "pipeline" / "extract"))

import bundle_pages  # noqa: E402

# bundle 名の言語は原本の置き場から決まる（`pdfcompat` と同じ規則）。
_LANG_DIR = re.compile(r"^datasheet_(zh|en)$")


def bundle_name(argument: str) -> str:
    """bundle 名（`CH32V003DS0.zh`）はそのまま。原本PDFのパスなら親ディレクトリから言語を読む。

    凍結の呼ぶ側（`build_all`・`build_tables`）が原本のパスを渡してくるので、ここで受けて
    bundle に向ける——呼ぶ側を触らずに済む。**原本は開かない。**
    """
    path = Path(argument)
    if path.suffix.upper() != ".PDF":
        return argument
    found = _LANG_DIR.match(path.parent.name)
    if not found:
        raise SystemExit(f"{argument}: 言語が分からない"
                         "——`datasheet_zh`/`datasheet_en` の下のPDFか、bundle名を渡してください")
    return f"{path.stem}.{found.group(1)}"
import wrap_rules

MODEL = re.compile(r"^CH32[A-Z0-9]{4,}$")
FAMILY = re.compile(r"^CH32[A-Z]\d{3}$")
# A model suffix as the transposed layout writes it. The shape varies widely --
# C8T6, K8U7 and F6P1 alternate letters and digits, VET6 and RDU6 do not, and
# CH32V303 is listed simply as CB, RB, RC. CH32V203 writes F8x6 and C8x6, the
# lower-case x standing for either package letter, so one column covers both
# F8P6 and F8U6. Anything short and upper-case (plus that x) qualifies, which is
# only safe because a family name must head the column group.
SUFFIX = re.compile(r"^[A-Z][A-Z0-9x]{1,5}$")
# The narrower shape, which is unambiguous enough to stand without a family row.
PLAIN_SUFFIX = re.compile(r"^[A-Z]{1,2}\d[A-Zx]\d?[A-Z]?\d?$")
MAX_PAGES = 16


# 零等待領域が**列ではなく脚注の散文**にある family がある。CH32X305/X315 の
# 比較表は `Code FLASH（字节） 480K(1)` の1列しか持たず、その `(1)` が指す注が
#
#     注：1.480KB闪存包含192KB的零等待程序运行区域和288KB非零等待区域。
#     Note: 1. The 480KB flash memory contains 192KB of zero-wait program
#           execution area and 288KB of non-zero-wait area.
#
# と書く。EVT の Link.ld はどれも `FLASH 192K` を link していて、480K を
# `flash_bytes` に採ると linker script が 2.5 倍に見積もる（worklist の F-14）。
# 脚注番号と値の対応を作らなくても、**文が総量と零等待量の両方を書いている**ので
# 総量が一致することで結び付けられる。
ZERO_WAIT = {
    "zh": re.compile(r"(?P<total>\d+)\s*KB?\s*闪存包含\s*(?P<zero>\d+)\s*KB?\s*的?零等待"),
    "en": re.compile(r"(?P<total>\d+)\s*KB\s+flash\s+memory\s+contains\s+"
                     r"(?P<zero>\d+)\s*KB\s+of\s+zero[-\s]?wait", re.IGNORECASE),
}
# 注入するラベル。既存の `Code FLASH（字节）` より具体的な綴りなので
# build_tables の「同じフィールドに寄る列は具体的な方を promote」に乗る。
ZERO_WAIT_LABEL = {"zh": "零等待Code FLASH（字节）", "en": "Zero-wait Code FLASH (bytes)"}


# 逆向きの family もある。CH32V203/V208 の比較表は `Flash（字节）` が零等待領域
# （R0WAIT）で、**総量の列が無く**、脚注が非零等待領域を総量からの引き算で書く:
#
#     注：1.闪存字节表示的是零等待运行区域R0WAIT，非零等待区域对于V203RB型号是480K - R0WAIT，
#           对于其它V203型号是224K - R0WAIT。
#     Note: 1. ... The non-zero-wait area is 480K - R0WAIT for the V203RB model and
#           224K - R0WAIT for other V203 models.
#     Note: 1. ... For the V208 series, non-zero-wait area is (480K-R0WAIT).
#
# 引かれる側の数（480K・224K）が Code FLASH の総量（零等待＋非零等待）。CH32V303 などの
# 比較表が `Code FLASH（字节）` の列で書く量と同じなので、同じラベルで注ぎ足す
# （build_tables では `flash` に負けて product_attributes の `code_flash_bytes` に落ちる）。
# consumer（ch32rv）が書き込みの窓を零等待の外まで広げるのに使う（2026-12-04）。
# 型番の名指しは `V203RB`（その型番の接頭辞）・`其它V203`／`other V203`（同じ series の残り）・
# `V208`（series 全体）。CH32V20x_30x の注（`256K FLASH+64K SRAM的产品支持（480K-R0WAIT）`）は
# 型番を名指さないので読まない——その family の総量は表の列にある。
# PDF の本文では下付きの `0WAIT` が次の行へずれ、`480K - R ，对于` / `480K - R for` と読める。
R0WAIT = r"R(?:\s*0\s*WAIT)?(?![A-Za-z0-9])"
NONZERO_TOTAL = {
    "zh": [re.compile(r"(?:对于|于)\s*(?P<other>其它|其他)?\s*(?P<model>V\d{3}[A-Z0-9]*)\s*"
                      r"(?:型号|系列)\s*是\s*[（(]?\s*(?P<total>\d+)\s*K\s*-\s*" + R0WAIT)],
    "en": [re.compile(r"(?P<total>\d+)\s*K\s*-\s*" + R0WAIT + r"\s*\)?\s+for\s+(?:the\s+)?(?P<other>other\s+)?"
                      r"(?P<model>V\d{3}[A-Z0-9]*)\s+(?:models?|series)", re.IGNORECASE),
           re.compile(r"for\s+the\s+(?P<other>)(?P<model>V\d{3}[A-Z0-9]*)\s+(?:models?|series)\s*,?\s*"
                      r"non-zero-wait\s+area\s+is\s*[（(]?\s*(?P<total>\d+)\s*K\s*-\s*" + R0WAIT,
                      re.IGNORECASE)],
}
TOTAL_LABEL = {"zh": "Code FLASH（字节）", "en": "Code FLASH (bytes)"}


def read_nonzero_totals(pages, lang: str) -> tuple[int, list[tuple[str, bool, str]]] | None:
    """(page_no, [(型番の接頭辞, 残り扱いか, "480K"), ...]) — 脚注が言う Code FLASH の総量。

    文は折り返して数行に割れるので、ページの本文を空白で繋いで読む。下付きの `0WAIT` は
    次の行へずれて文の途中（`对于 0WAIT 0WAIT 其它V203`・`is 0WAIT (480K-R )`）に入るので、
    単独の `0WAIT` は除いてから読む。

    >>> zh = [{"number": 7, "text": "注：1.闪存字节表示的是零等待运行区域R0WAIT，非零等待区域对于V203RB型号是480K - R0WAIT，对于\\n其它V203型号是224K - R0WAIT。"}]
    >>> read_nonzero_totals(zh, "zh")
    (7, [('CH32V203RB', False, '480K'), ('CH32V203', True, '224K')])
    >>> en = [{"number": 7, "text": "The non-zero-wait area is\\n480K - R0WAIT for the V203RB model and 224K - R0WAIT for other V203 models."}]
    >>> read_nonzero_totals(en, "en")
    (7, [('CH32V203RB', False, '480K'), ('CH32V203', True, '224K')])
    >>> read_nonzero_totals([{"number": 6, "text": "For the V208 series, non-zero-wait area is\\n(480K-R0WAIT)."}], "en")
    (6, [('CH32V208', False, '480K')])
    >>> read_nonzero_totals([{"number": 6, "text": "非零等待区域于V208型号是480K- R0WAIT"}], "zh")
    (6, [('CH32V208', False, '480K')])
    >>> read_nonzero_totals([{"number": 4, "text": "非零等待区域对于V203RB型号是480K - R ，对于\\n0WAIT 0WAIT\\n其它V203型号是224K - R 。"}], "zh")
    (4, [('CH32V203RB', False, '480K'), ('CH32V203', True, '224K')])
    >>> read_nonzero_totals([{"number": 6, "text": "For the V208 series, non-zero-wait area is\\n0WAIT\\n(480K-R )."}], "en")
    (6, [('CH32V208', False, '480K')])
    >>> read_nonzero_totals([{"number": 7, "text": "256K FLASH+64K SRAM的产品支持（480K-R0WAIT）字节"}], "zh") is None
    True
    """
    for page in pages[:MAX_PAGES]:
        text = " ".join((page.get("text") or "").split())
        text = re.sub(r"(?<![A-Za-z0-9])0WAIT(?![A-Za-z0-9])\s*", "", text)
        found = []
        for pattern in NONZERO_TOTAL[lang]:
            for m in pattern.finditer(text):
                found.append((m.start(), f"CH32{m.group('model').upper()}", bool(m.group("other")),
                              f"{m.group('total')}K"))
        if found:
            return page["number"], [f[1:] for f in sorted(found)]
    return None


def nonzero_total_for(part: str, totals: list[tuple[str, bool, str]]) -> str:
    """型番に当たる総量。名指しの接頭辞が先、`其它`／`other` はその series の残り。

    >>> t = [("CH32V203RB", False, "480K"), ("CH32V203", True, "224K")]
    >>> nonzero_total_for("CH32V203RBT6", t), nonzero_total_for("CH32V203C8T6", t), nonzero_total_for("CH32V208WBU6", t)
    ('480K', '224K', '')
    """
    named = [(p, v) for p, other, v in totals if not other and part.startswith(p)]
    if named:
        return max(named, key=lambda x: len(x[0]))[1]
    rest = [(p, v) for p, other, v in totals if other and part.startswith(p)]
    return max(rest, key=lambda x: len(x[0]))[1] if rest else ""


# 比較表の `Code FLASH` が、BOOT 区まで足した量のことがある。CH32V007DS0 の中文版 V1.9 は
# 列に `65K` と書き、注で内訳を断る:
#
#     注：2.内置62KB的Code FLASH和3328B的BOOT区。其中BOOT区可通过WCH-LinkUtility工具与62KB
#           区域一起用于Code FLASH，即65KB Code FLASH
#
# BOOT 区を使うには WCH-LinkUtility での設定が要るので、既定で使えるのは 62KB。
# 65K を `flash_bytes` に採ると linker script が BOOT 区へはみ出す。注の総量が列の値と
# 一致するときだけ、列を 62K に直し、65K は別の見出しで残す。
# 英語版はまだ改版されていない（62K のまま）。改版されたらその文に合わせて足す。
BOOT_INCLUDED = {
    "zh": re.compile(r"内置\s*(?P<own>\d+)\s*KB\s*的?\s*Code\s*FLASH\s*和\s*\d+\s*K?B\s*的?\s*BOOT\s*区"
                     r".{0,120}?即\s*(?P<total>\d+)\s*KB\s*Code\s*FLASH"),
}
# 見出しに FLASH を入れると `flash_bytes` の別綴りに読まれて属性に残らない。
BOOT_INCLUDED_LABEL = {"zh": "BOOT+Code area"}
CODE_FLASH_LABEL = re.compile(r"^(?:Code\s*)?(?:FLASH|闪存)$", re.IGNORECASE)


def read_boot_included(pages, lang: str) -> tuple[int, str, str] | None:
    """(page_no, "62K", "65K") — BOOT 区を足した量を列に書く版の、内訳の注。

    >>> note = ("2.内置62KB的Code FLASH和3328B的BOOT区。其中BOOT区可通过WCH-LinkUtility工具与62KB\\n"
    ...         "区域一起用于Code FLASH，即65KB Code FLASH，具体可参考相关EVT。")
    >>> read_boot_included([{"number": 2, "text": note}], "zh")
    (2, '62K', '65K')
    >>> read_boot_included([{"number": 2, "text": "内置62KB的Code FLASH和3328B的BOOT区。"}], "zh") is None
    True
    """
    pattern = BOOT_INCLUDED.get(lang)
    for page in pages[:MAX_PAGES] if pattern else ():
        found = pattern.search(" ".join((page.get("text") or "").split()))
        if found:
            return page["number"], f"{found.group('own')}K", f"{found.group('total')}K"
    return None


def read_zero_wait(pages, lang: str) -> tuple[int, str] | None:
    """(page_no, "192K") — 脚注が言う零等待領域。無ければ None。

    折り返しで文が2行に割れるので、隣接2行の窓で読む。
    """
    pattern = ZERO_WAIT[lang]
    for page in pages[:MAX_PAGES]:
        lines = (page.get("text") or "").splitlines()
        for i, _ in enumerate(lines):
            found = pattern.search(" ".join(lines[i:i + 2]))
            if found:
                return page["number"], f"{found.group('zero')}K"
    return None


# 比較表の下に並ぶ脚注。`3.CH32V303RCT7芯片支持的工作温度范围为：-40℃～105℃。`
# 全角ピリオドもある。番号だけ拾えばよく、本文の型番は PART_NUMBER で見る。
FOOTNOTE_LINE = re.compile(r"^\s*(?P<number>\d{1,2})\s*[.．、]\s*(?P<text>\S.*)$")
# 値に付く脚注の印。`-40℃～85℃（3）`
FOOTNOTE_MARK = re.compile(r"[（(](\d{1,2})[)）]")


def read_footnotes(page) -> dict[str, str]:
    """{脚注番号: 本文}。表の下に並ぶ注記。"""
    out: dict[str, str] = {}
    for line in (page.get("text") or "").splitlines():
        found = FOOTNOTE_LINE.match(line.strip())
        if found:
            out.setdefault(found.group("number"), found.group("text"))
    return out


def unrotate(page, table, rows: list[list[str]]) -> list[list[str]]:
    """縦書きのセルを読み直す。

    比較表の見出し列は狭いので、長い題は **90度回して**組まれる
    （CH32V203 の `Communication interface`）。`table.extract()` はその文字を
    逆順に返すので、そのままだと `ecafretninoitacinummoC` が属性名になる。
    文字は `upright: False` で確実に見分けられ、しかも `page.chars` を文書順に
    読めば正しい向きで出る（空白も戻る）ので、そのセルだけ読み直す。

    回った文字が 1 つも無いページでは何もしない——ほとんどのページがそうで、
    セルごとに文字を走査する費用を払わずに済む。
    """
    turned = [c for c in bundle_pages.chars(page) if not c.get("upright", True)]
    if not turned:
        return rows
    for i, row in enumerate(rows):
        for j, text in enumerate(row):
            if not text or i >= len(table.rows) or j >= len(table.rows[i].cells):
                continue
            box = table.rows[i].cells[j]
            if not box:
                continue
            x0, top, x1, bottom = box
            inside = [c for c in turned
                      if x0 <= (c["x0"] + c["x1"]) / 2 <= x1
                      and top <= (c["top"] + c["bottom"]) / 2 <= bottom]
            if inside:
                rows[i][j] = flatten("".join(c["text"] for c in inside))
    return rows


def flatten(cell: str | None) -> str:
    return (cell or "").replace("\n", "").strip()


# 行を分ける縦の隙間。上付きの脚注番号（`Built-in Rd(1)` の `(1)`）は
# 2〜3pt 持ち上がるだけなので、これより小さい差は同じ行とみなす。
LINE_GAP = 4.0
# 行末がこれなら折り返しは語の途中。空白が残っていても切れ目ではない。
CONNECTORS = "-+/(_&"


def spaced(previous: str, piece: str) -> bool:
    """折り返しの前後を空白で継ぐか。

    行末に空白が残っていれば語の切れ目。ただし**漢字どうしの境目には入れない**
    ——中文は語を空白で区切らないので、`通用，`と`引脚兼容`の間の空白は
    版面の詰めであって語の切れ目ではない。
    """
    if previous == previous.rstrip():
        return False
    head, tail = previous.rstrip()[-1:], piece.strip()[:1]
    # 語を繋ぐ記号で終わっているなら、そこは語の切れ目ではない。
    # `General-`＋`purpose`・`MAC+`＋`10/100M PHY` は詰めて継ぐのが資料の綴り。
    if head in CONNECTORS:
        return False
    return head.isascii() or tail.isascii()


def dewrap(page, table, raw: list[list]) -> list[list[str]]:
    """セル内の折り返しを継ぐ。**空白が落ちたのか元から無いのかは版面が知っている。**

    `table.extract()` は行末の空白を落として改行だけを残すので、そこから先は
    文字列を見ても決まらない——`Low-power`＋`timer` は空白で折り返した所、
    `General-purp`＋`ose` は語の途中。改行を空文字で繋いでいたため
    `Communicationinterfaces`・`MAC+10/100MPHY`・`Low-powertimer` のように
    語が癒着していた（worklist の F-22）。

    **文字の層には行末の空白が残っている。** 折り返しが空白の位置で起きたなら
    その行の最後の文字は空白そのもので、語の途中で折れたなら空白は無い。
    推測ではなく資料が書いたとおりに継げる。

    行の切り分けだけ注意が要る。上付きの脚注番号は `top` が 2〜3pt ずれるので、
    厳密に揃えて分けると `Built-in Rd(1)` が3行に割れる。隙間で分ける。
    """
    wrapped = [(i, j) for i, row in enumerate(raw)
               for j, cell in enumerate(row) if cell and "\n" in cell]
    rows = [[flatten(c) for c in r] for r in raw]
    if not wrapped:
        return rows
    chars = bundle_pages.chars(page)
    for i, j in wrapped:
        if i >= len(table.rows) or j >= len(table.rows[i].cells):
            continue
        box = table.rows[i].cells[j]
        if not box:
            continue
        x0, top, x1, bottom = box
        inside = [c for c in chars
                  if x0 <= (c["x0"] + c["x1"]) / 2 <= x1
                  and top <= (c["top"] + c["bottom"]) / 2 <= bottom]
        if not inside:
            continue
        lines: list[list] = []
        for char in sorted(inside, key=lambda c: (c["top"], c["x0"])):
            if lines and char["top"] - lines[-1][0]["top"] <= LINE_GAP:
                lines[-1].append(char)
            else:
                lines.append([char])
        pieces = ["".join(c["text"] for c in sorted(line, key=lambda c: c["x0"]))
                  for line in lines]
        pieces = [p for p in pieces if p.strip()]
        if len(pieces) < 2:
            continue
        # 行末の空白が「ここは語の切れ目」と言っている。**継いだ後では消えて
        # しまう**ので、継ぐ前の行そのものを見る。
        text = pieces[0].strip()
        for previous, piece in zip(pieces, pieces[1:]):
            text += (" " if spaced(previous, piece) else "") + piece.strip()
        rows[i][j] = text.strip()
    return rows


# 継続ページの列を前の表に結び付けるときの許容差（pt）。同じ表の続きなら
# 罫線そのものなので 1pt も動かないが、PDF の丸めぶんだけ見る。
COLUMN_TOLERANCE = 3.0


def column_spans(table) -> list[tuple[float, float] | None]:
    """列ごとの x 範囲。結合セルは広いので、その列で**最も狭い**セルを採る。"""
    width = max(len(row.cells) for row in table.rows)
    spans: list[tuple[float, float] | None] = []
    for col in range(width):
        boxes = [row.cells[col] for row in table.rows
                 if col < len(row.cells) and row.cells[col]]
        spans.append(min(((b[0], b[2]) for b in boxes), key=lambda s: s[1] - s[0])
                     if boxes else None)
    return spans


def continued_columns(spans, carry: dict) -> dict[int, str] | None:
    """見出しの無い継続ページで、列と型番の対応を前の表から引き継ぐ。

    **列番号では合わない。** CH32L103 の英語版は継続ページで見出し列が2段に
    割れ、9列の表が10列になる。罫線の x 範囲は同じ表の続きである限り動かない
    ので、そちらで結ぶ。全部の列が1つずつに当たらなければ**別の表**とみなす
    ——たまたま隣り合っただけの表を比較表の続きとして読むほうが害が大きい。
    """
    previous = carry.get("columns")
    if not previous or not spans:
        return None
    found: dict[int, str] = {}
    for (x0, x1), part in previous:
        hits = [j for j, span in enumerate(spans)
                if span and abs(span[0] - x0) <= COLUMN_TOLERANCE
                and abs(span[1] - x1) <= COLUMN_TOLERANCE]
        if len(hits) != 1 or hits[0] in found:
            return None
        found[hits[0]] = part
    # 見出し列が1つも残らない表は比較表ではない。
    return found if len(found) == len(previous) and min(found) >= 1 else None


def split_columns(columns: dict[int, str], extents: dict[int, tuple[float, float]],
                  spans) -> dict[int, int]:
    """1つの型番の見出しが**2列以上にまたがる**とき、右側の列 → その型番の列。

    CH32V203 の比較表は `F8x6` の見出しを2列にまたがらせ、封装で違う行だけ左右に割る:

        |            F8x6             |
        I2C        |    1    |   -    |
        USBD       |    -    |   1    |
        USBHD      |    1    |   -    |
        封装形式   | TSSOP20 | QFN20  |

    右の列には型番の見出しが無いので、見出しのある列だけを読むと**黙って落ち**、
    F8U6（QFN20）に F8P6（TSSOP20）の I2C・USB が付いていた。見出しのセルの x 範囲に
    中心が入る列だけを取る（見出しの外の列は、型番を持たない別の表の列）。

    >>> split_columns({3: "F6P6", 4: "F8x6", 6: "G6U6"},
    ...               {3: (174, 209), 4: (209, 280), 6: (280, 319)},
    ...               [(57, 78), (78, 121), (121, 174), (174, 209), (209, 248), (248, 280), (280, 319)])
    {5: 4}
    >>> split_columns({1: "MCU6"}, {1: (90, 130)}, [(50, 90), (90, 130), (130, 200)])
    {}
    """
    found: dict[int, int] = {}
    for sub, span in enumerate(spans or ()):
        if not span or sub in columns:
            continue
        middle = (span[0] + span[1]) / 2
        for col, (x0, x1) in extents.items():
            if col < sub and x0 < middle < x1:
                found[sub] = col
    return found


def split_attributes(product: dict) -> list[dict]:
    """見出しがまたがる列ごとの属性。左から順で、**空欄は左の列と同じ**。

    >>> split_attributes({"attributes": {"SPI": "1", "I2C": "1"}, "_split": [{"I2C": "-"}]})
    [{'SPI': '1', 'I2C': '1'}, {'SPI': '1', 'I2C': '-'}]
    >>> split_attributes({"attributes": {"SPI": "1"}})
    [{'SPI': '1'}]
    """
    out = [dict(product["attributes"])]
    for own in product.get("_split") or ():
        out.append({**out[-1], **own})
    return out


def join_wrap(head: str, tail: str) -> str:
    """ページ境界で切れた文字列を継ぐ。

    折り返しの起きた場所が空白かどうかは版面が決めるので復元できないが、
    **欧文は空白でしか折り返せない**（CH32H417 の `USBHS (USB` ＋ `2.0)`）。
    漢字は任意の位置で折り返すので詰めて継ぐ。
    """
    if not head:
        return tail
    # 行末が語を繋ぐ記号（`General-`＋`purpose`）なら語の途中——`spaced()` と同じ規則。
    # ここだけ ASCII 同士を常に空白で継いでいたので、CH32V317 の比較表の見出しが
    # `General- purpose` になっていた（2026-09-09）。
    if head[-1].isascii() and tail[:1].isascii() and head[-1] not in CONNECTORS:
        return f"{head} {tail}"
    return head + tail


def identifier(cell: str | None) -> str:
    """型番・family 名として読むときの綴り。**空白は落とす。**

    `dewrap` は折り返しを資料の書いたとおりに継ぐので、版面の都合で
    `CH32V103`＋`C6T6` の間に空白が残っていれば `CH32V103 C6T6` になる。
    ラベルや値としてはそれが正しいが、**型番に空白は入らない**ので、
    識別子として突き合わせるときだけ詰める。
    """
    return re.sub(r"\s+", "", flatten(cell))


def fill_across(row: list[str]) -> list[str]:
    """Carry a value rightwards over the blank cells it spans."""
    out, last = [], ""
    for cell in row:
        last = cell or last
        out.append(last)
    return out


def read_row_layout(rows: list[list[str]]) -> list[dict] | None:
    """One row per model, labels merged from the header rows above."""
    first = next((i for i, r in enumerate(rows)
                  if r and MODEL.match(identifier(r[0]))), None)
    if first is None or sum(1 for r in rows[first:]
                            if r and MODEL.match(identifier(r[0]))) < 2:
        return None
    width = max(len(r) for r in rows)
    # 見出しは縦に何段か重なる。
    stacks = [[rows[j][c] for j in range(first) if c < len(rows[j]) and rows[j][c]]
              for c in range(width)]
    # 段の切れ目のハイフン（`General-`／`purpose timer`）は語の折り返し——wrap_rules で繋ぐ
    labels = [wrap_rules.join_lines(stack).strip() or f"col{c}" for c, stack in enumerate(stacks)]
    # **この並びに群は無い**（G13）。型番が行の表では属性は**列**で、段は1つのセルの
    # 折り返しでしかない——「最後の段が見出し・その上は群」と読むと、折り返し位置が
    # 変わるたびに表示名が変わる（`CH32X035DS0.en` V2.3 で `Type-C Source Sink`／`DRP`
    # が `Type-C Source`／`Sink DRP` に動き、README の行名が `DRP` → `Sink DRP` と
    # 化けた）。全corpus実測: この並びで出る「群」は50種あって**全部が折り返しの
    # 上半分**（`看 门`／`看 门 狗`、`Code`／`Code FLASH`、`Serial`／`Serial port`）で、
    # 本物の群は1つも無い。`Communication interface CAN` のような本物は
    # `read_column_layout` 側——あちらの段は**別々のラベル列**で、本物の階層。
    groups = [""] * width
    products: list[dict] = []
    carried: list[str] = [""] * width
    for row in rows[first:]:
        if not row or not MODEL.match(identifier(row[0])):
            continue
        padded = list(row) + [""] * (width - len(row))
        # A blank cell repeats the model above it, which is how merged cells read.
        values = [cell or carried[i] for i, cell in enumerate(padded)]
        carried = values
        products.append(
            {"part_number": identifier(values[0]),
             "attributes": dict(zip(labels[1:], values[1:])),
             "_groups": dict(zip(labels[1:], groups[1:]))}
        )
    return products


def excepted(value: str, part: str, footnotes: dict[str, str]) -> bool:
    """この値に付く脚注が、この型番を名指しで別扱いしているか。

    比較表は同じ値が続く列を結合し、そこから外れる型番を脚注で断る。値を
    そのまま横へ及ぼすと、名指しされた型番だけ嘘になる（CH32V303RCT7 は
    表の -40〜85℃ ではなく脚注の -40〜105℃）。

    **注文型番が揃ってからでないと判定できない。** 比較表の列見出しは
    `CH32V303RC` のような略記で、RCT6 と RCT7 の両方を兼ねる。脚注が名指しする
    のは RCT7 だけなので、略記のまま突き合わせると RCT6 まで落ちる。呼ぶのは
    略記を展開したあと（`build_tables` の alias 展開の後）。
    """
    if not part:
        return False
    return any(part in footnotes.get(number, "").replace(" ", "")
               for number in FOOTNOTE_MARK.findall(value))


def read_column_layout(rows: list[list[str]], default_family: str,
                       footnotes: dict[str, str] | None = None,
                       spans: list | None = None,
                       carry: dict | None = None,
                       boxes: list | None = None) -> list[dict] | None:
    """One column per model, attributes down the rows.

    `boxes` は行ごとのセルの矩形。見出しが複数の列にまたがる型番を見分けるのに使う
    （`split_columns`）。

    `carry` は**同じ比較表の前のページ**から持ち越す状態。ページを跨いだ表を
    `pdfplumber` は別々の表として返すので、これが無いと継続ページは
    (a) 見出し行が無ければ列と型番の対応が付かず丸ごと落ち、
    (b) 折り返しの尻尾が親を失い、
    (c) 行グループの見出しが引き継がれない（F-19）。
    """
    def sku_cells(row: list[str], pattern: re.Pattern) -> int:
        # A bare family name spans a group of columns; it names the group, not a model.
        return sum(
            1
            for n in (identifier(c) for c in row[1:])
            if pattern.match(n) or (MODEL.match(n) and not FAMILY.match(n))
        )

    def family_row(upto: int) -> list[str] | None:
        for row in rows[:upto]:
            if sum(1 for c in row if FAMILY.match(identifier(c))) >= 1:
                filled = fill_across([identifier(c) for c in row])
                return [f if FAMILY.match(f) else default_family for f in filled]
        return None

    carry = {} if carry is None else carry
    header = None
    for i, row in enumerate(rows[:3]):
        # The loose shape is only trustworthy when a family name heads the group.
        loose_ok = family_row(i) is not None and sku_cells(row, SUFFIX) >= 2
        if loose_ok or sku_cells(row, PLAIN_SUFFIX) >= 2:
            header = i
            break

    if header is None:
        # 見出しを繰り返さない継続ページ。列は罫線の x 範囲で引き継ぐ。
        columns = continued_columns(spans, carry)
        if not columns:
            return None
        start = 0
        by_part = carry.get("extents") or {}
        extents = {col: by_part[part] for col, part in columns.items() if part in by_part}
    else:
        families = (family_row(header) or []) + [default_family] * len(rows[header])
        columns = {}
        for col, name in enumerate(rows[header]):
            name = identifier(name)
            if MODEL.match(name):
                columns[col] = name
            elif SUFFIX.match(name):
                columns[col] = families[col] + name if col < len(families) else name
        if len(columns) < 2:
            return None
        start = header + 1
        heads = boxes[header] if boxes and header < len(boxes) else []
        extents = {col: (heads[col][0], heads[col][2]) for col in columns
                   if col < len(heads) and heads[col]}
    halves = split_columns(columns, extents, spans)

    products = {col: {"part_number": pn, "attributes": {}} for col, pn in columns.items()}
    # **見出しは1列とは限らない。** 型番の列より左にある列は全部見出しで、
    # CH32H417 の比較表はそこを2段に使う:
    #
    #     SRAM   内核1高速ITCM     128KB
    #            内核1高速DTCM     256KB   ← row[0] が空。行グループの子
    #            共享代码和数据区   512KB
    #
    # row[0] だけを見て空なら捨てていたので、**グループの最初の子しか残らず**
    # SRAM が 896KB のうち 128KB になっていた（worklist の F-15）。
    depth = min(columns)
    carried = [""] * depth
    # **同じ比較表の続きなら、見出しの段は前のページから続いている。**
    # 型番の並びが前の表と同じであることを条件にする（見出しを繰り返す
    # 継続ページはここを通る——CH32H417 の英語版がそれで、繰り返すのは
    # 型番の行だけ、行グループの `PDUSB` は繰り返さない）。
    continuation = list(columns.values()) == carry.get("parts")
    last_label = ""
    if continuation:
        for level, text in enumerate(carry.get("labels") or []):
            if level < depth:
                carried[level] = text
        last_label = carry.get("last_label", "")

    for row in rows[start:]:
        if not row:
            continue
        cells = [flatten(row[level]) if level < len(row) else ""
                 for level in range(depth)]
        values = [flatten(row[col]) if col < len(row) else ""
                  for col in sorted(products)]
        # **値を1つも持たない行は属性行ではない。** 転置レイアウトでは属性は
        # 必ずどれかの型番の欄に値を持つ。値が空で見出しだけある行は、
        # ページ境界で切れたセルの尻尾（F-19b）——CH32H417 の
        # `USBHS (USB` に続く `2.0)` がこれで、前のラベルに継ぐのが正しい。
        if any(cells) and not any(values) and not any(
                flatten(row[sub]) for sub in halves if sub < len(row)):
            if not last_label:
                continue
            for level, cell in enumerate(cells):
                if cell:
                    carried[level] = join_wrap(carried[level], cell)
            joined = wrap_rules.join_lines([part for part in carried if part]).strip()
            if joined != last_label:
                carry.setdefault("renames", []).append((last_label, joined))
                last_label = joined
            continue
        for level, cell in enumerate(cells):
            if cell:
                carried[level] = cell
                # 上の段が変わったら下の段は無効。そうしないと見出しが1段だけの
                # 行（GPIO端口数）に、前のグループの子見出しが付いて回る。
                for lower in range(level + 1, depth):
                    carried[lower] = ""
        stack = [part for part in carried if part]
        label = wrap_rules.join_lines(stack).strip()
        if not label:
            continue
        # 最後の段が見出しそのもの。その上は群の名前で、剥がせるように分けて持つ。
        group = wrap_rules.join_lines(stack[:-1]).strip()
        last_label = label
        # **値の空欄は「左と同じ」。** 比較表は同じ値が続く列を横に結合するので、
        # 空いたセルは隣の型番と同じことを言っている。CH32V30x の Ethernet 行は
        #
        #     Ethernet | - | | | | | | | | 1G MAC+10M PHY | | |
        #                V303CB ────────→   V307RC ─────────────→
        #
        # で、`-`（無い）が V303/V305 の 8 型番に、`1G MAC+10M PHY` が V307 の
        # 3 型番に及ぶ。埋めないと **値を持つ 1 型番にしか属性が付かない**——
        # CH32V307RCT6 は Ethernet を持ち VCT6 は持たない、という形になっていた。
        #
        # 「空欄＝無い」ではない。**無いことは `-` と書かれる**ので取り違えない。
        # この読み方は独立した出所で検算できる——同じ表の封装形式の行は
        # V303RC が空欄で、左から埋めると LQFP64M になり、注文型番表から作った
        # `products.csv` の CH32V303RCT6 = LQFP64M と一致する。
        spread = ""
        for col, value in zip(sorted(products), values):
            if value:
                spread = value
            if not spread:
                continue
            products[col]["attributes"][label] = spread
            products[col].setdefault("_groups", {})[label] = group
            if not value:
                # **自分の欄が空で、左から流れてきた値**という印。脚注の例外は
                # これにだけ効かせる——その型番の欄に書いてある値なら、脚注が
                # 名指ししていても資料がそう書いたということなので落とせない。
                products[col].setdefault("_filled", set()).add(label)
            # 見出しがまたがる右側の列。空欄は左と同じなので、書いてある値だけを持つ。
            for position, sub in enumerate(sorted(s for s, c in halves.items() if c == col)):
                own = products[col].setdefault("_split", [])
                if len(own) <= position:
                    own.append({})
                text = flatten(row[sub]) if sub < len(row) else ""
                if text:
                    own[position][label] = spread = text

    # 次の表が続きだったときに渡す状態。
    carry["parts"] = list(columns.values())
    carry["labels"] = list(carried)
    carry["last_label"] = last_label
    carry["extents"] = {columns[col]: extent for col, extent in extents.items()}
    if spans:
        carry["columns"] = [(spans[col], part) for col, part in sorted(columns.items())
                            if col < len(spans) and spans[col]]
    return list(products.values())


def extract(source) -> tuple[list[dict], list[str]]:
    notes: list[str] = []
    products: list[dict] = []
    seen: set[str] = set()
    pages = list(bundle_pages.pages(bundle_name(str(source))))
    title = ""
    for line in bundle_pages.text_lines(pages[0]):
        # The English cover reads "CH32M030 Datasheet", the Chinese one
        # "CH32M030数据手册" with no space, so the name is not delimited.
        m = re.match(r"^(CH32[A-Z][0-9A-Z]{2,5}?)(?=[\s\u4e00-\u9fff]|$)", line["text"].strip())
        if m:
            title = m.group(1)
            break
    if not title:
        notes.append("先頭ページから family 名を読めず、転置表の型番を補完できません")
    # 比較表はページを跨ぐ。`pdfplumber` はページごとに別の表として返すので、
    # 前の表の状態をここで持ち回る（F-19）。**隣り合うページの間だけ**——
    # 間に別の内容が挟まったらもう続きではない。
    carry: dict = {}
    for pno, page in enumerate(pages[:MAX_PAGES], start=1):
        if carry and pno > carry.get("page", 0) + 1:
            carry = {}
        for table in bundle_pages.tables(page):
            rows = unrotate(page, table, dewrap(page, table, table.extract()))
            if not rows or len(rows[0]) < 4:
                continue
            notes_here = read_footnotes(page)
            found = read_row_layout(rows)
            layout = "row"
            if not found:
                layout = "column"
                found = read_column_layout(rows, title, notes_here,
                                           column_spans(table), carry,
                                           [row.cells for row in table.rows])
                if found:
                    carry["page"] = pno
            for product in found or ():
                # 脚注は値の横流しの例外を決めるが、判定は注文型番が
                # 揃ってからでないとできない（excepted の説明）。持ち回す。
                product["_footnotes"] = dict(notes_here)
            if not found:
                continue
            # ページ境界で切れたラベルは、前のページに書いたものを直す。
            for old_label, new_label in carry.pop("renames", []):
                for target in products + found:
                    for holder in (target.get("attributes"), target.get("_groups"),
                                   *(target.get("_split") or ())):
                        if holder and old_label in holder:
                            holder[new_label] = holder.pop(old_label)
                    filled = target.get("_filled")
                    if filled and old_label in filled:
                        filled.discard(old_label)
                        filled.add(new_label)
            for product in found:
                key = product["part_number"]
                if key in seen:
                    # Continuation page: merge the further attributes in.
                    # **脚注も足す。** 比較表は複数ページに渡り、注記は
                    # 最後のページの下にある。最初のページのぶんだけ持って
                    # いると、`（3）` が指す注が手元に無いことになる。
                    for existing in products:
                        if existing["part_number"] == key:
                            existing["attributes"].update(product["attributes"])
                            existing.setdefault("_groups", {}).update(
                                product.get("_groups") or {})
                            existing.setdefault("_footnotes", {}).update(
                                product.get("_footnotes") or {})
                            existing.setdefault("_filled", set()).update(
                                product.get("_filled") or set())
                            for position, own in enumerate(product.get("_split") or ()):
                                held = existing.setdefault("_split", [])
                                if len(held) <= position:
                                    held.append({})
                                held[position].update(own)
                    continue
                seen.add(key)
                product["_source"] = {"page": pno, "layout": layout}
                products.append(product)
        # 凍結版はここでページの解析キャッシュを捨てていた（`page.close()`）。
        # bundle のページ record は素の JSON なので要らない。
    # 言語は bundle 名の接尾辞から（原本のパスを渡されたときは `bundle_name` が
    # 親ディレクトリから読んで同じ形にしている）。
    lang = "zh" if bundle_name(str(source)).endswith(".zh") else "en"
    split = read_zero_wait(pages, lang)
    if split:
        page_no, value = split
        notes.append(f"零等待領域は脚注にある（p.{page_no}）: {value}")
        for product in products:
            product["attributes"][ZERO_WAIT_LABEL[lang]] = value
    boot = read_boot_included(pages, lang)
    if boot:
        page_no, own, total = boot
        notes.append(f"Code FLASH の {total} は BOOT 区込み（p.{page_no}）: 既定は {own}")
        for product in products:
            attributes = product["attributes"]
            for label in list(attributes):
                if CODE_FLASH_LABEL.match(label.strip()) \
                        and str(attributes[label]).strip().rstrip("B") == total:
                    attributes[label] = own
                    attributes[BOOT_INCLUDED_LABEL[lang]] = total
    totals = read_nonzero_totals(pages, lang)
    if totals:
        page_no, named = totals
        notes.append(f"Code FLASH の総量は脚注にある（p.{page_no}）: "
                     + ", ".join(f"{'その他の' if other else ''}{p}={v}" for p, other, v in named))
        for product in products:
            value = nonzero_total_for(product["part_number"], named)
            if value:
                product["attributes"].setdefault(TOTAL_LABEL[lang], value)
    return products, notes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf", help="bundle名（CH32V003DS0.zh）か原本PDFのパス")
    ap.add_argument("--emit", action="store_true")
    args = ap.parse_args()

    products, notes = extract(args.pdf)
    print(f"入力: {args.pdf}", file=sys.stderr)
    print(f"SKU: {len(products)} 件", file=sys.stderr)
    for p in products:
        attrs = p["attributes"]
        head = list(attrs.items())[:4]
        summary = " ".join(f"{k}={v}" for k, v in head)
        print(f"    {p['part_number']:<16} {summary[:74]}", file=sys.stderr)
    if notes:
        for n in notes:
            print(f"  - {n}", file=sys.stderr)
    if args.emit:
        json.dump(products, sys.stdout, indent=2, ensure_ascii=False)
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
