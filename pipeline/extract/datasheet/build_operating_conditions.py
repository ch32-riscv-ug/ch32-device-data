#!/usr/bin/env python3
"""`index/operating_conditions.csv`の正本生成器（**最初に移行したCSV**）。

D18工程4-5。2つの部品を合成する:

1. **基礎行**——`operating_rows`（同じディレクトリ）が組み立てる。凍結時の1,588行を
   **byte一致**で再現する（2026-09-01実測。2026-09-09に`operating_rows`へ移植しても一致）
2. **A11の行**——消費電流とウェイクアップ時間（`extract_low_power.collect_rows`。
   caption選定・断片結合・表番号スコープの2段階zh/en照合）

受入判定（2026-09-01、ユーザー委任で実施）: 旧新比較は
unchanged 1,588 / added 1,208 / changed 0 / missing 0。追加行の内訳は
confirmed 1,200 / conflict 6 / reference 2で、conflict 6件は原文突き合わせで
**全て資料側のzh/en齟齬**と裁定（詳細はworklist A11）、reference 2件は
en版だけが行を持つもの。これをもって`operating_conditions.csv`の正本生成元は
このtoolになり、旧`tools/build_operating.py`は参照実装（凍結）のまま置いていた。
**2026-09-09にそれを`operating_rows.py`へ移植して削除した**（退役の第8号）——bundleを直接読むので
`pdfplumber`を`pdfcompat`へ差し替える必要が無く、原本を開かないので据え置き（`--hold-sources`）でも
ゲートと食い違わない。抽出の規則は1行も変えていない（基礎行は byte 一致）。

実行:
    uv run pipeline/extract/datasheet/build_operating_conditions.py [--out <dir>]
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "pipeline" / "common"))
sys.path.insert(0, str(REPO / "pipeline" / "build"))
sys.path.insert(0, str(REPO / "pipeline" / "extract"))
sys.path.insert(0, str(REPO / "pipeline" / "extract" / "datasheet"))
sys.path.insert(0, str(REPO / "pipeline" / "ingest"))

import extract_low_power  # noqa: E402
import operating_rows as operating  # noqa: E402  基礎行の組み立て（規則は凍結時のまま）
import paths  # noqa: E402


def frozen_base_rows() -> list[dict]:
    """`operating_rows`で基礎行を得る（規則は凍結時のまま。bundleを直接読む）。"""
    with tempfile.TemporaryDirectory() as scratch:
        argv, sys.argv = sys.argv, ["operating_rows.py", "--out", scratch]
        try:
            operating.main()
        finally:
            sys.argv = argv
        with (Path(scratch) / "operating_conditions.csv").open(
                newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))


_BASIS_EN = re.compile(r"([^\s:+!]+)\.PDF:en\(p\.(\d+)\)")


class FoldedCells:
    """bundleごとに、ページ跨ぎの表を続き断片と結合して`fold_page_continuations`を掛け、
    **折り返しで繋がったセル**の全文（正規化済み）をページ番号で引けるようにする（遅延）。

    凍結`build_operating`はページ単位の`extract_text`なので、次ページ先頭行に落ちた
    rowspanセルの続き（`Accuracy of HSI oscillator (after`＋`calibration)`、
    `PLS[2:0] = 100 (falling`＋`edge)`）を拾えず、CSVの括弧が閉じない。続きは
    bundle（L1）側の結合gridには在るので、この層で全文に差し替える。"""

    def __init__(self) -> None:
        # 使うところで import する——`convert_all` は jsonschema を要るが、CI の doctest は
        # 標準ライブラリだけでこの module を読む（`extract_low_power` と同じ扱い）。
        import convert_all  # noqa: PLC0415  bundle の一覧
        self.jobs = {job["name"]: job for job in convert_all.targets()
                     if job["document_type"] == "datasheet"}
        self._cells: dict[str, dict[int, list[str]]] = {}

    def on_page(self, name: str, page: int) -> list[str]:
        if name not in self._cells:
            self._cells[name] = self._build(name)
        return self._cells[name].get(page, [])

    def _build(self, name: str) -> dict[int, list[str]]:
        out: dict[int, list[str]] = defaultdict(list)
        job = self.jobs.get(name)
        if job is None:
            return out
        fragments: dict[str, list[tuple[int, dict]]] = defaultdict(list)
        for page_number, table in extract_low_power.bundle_tables(name, job["pdf"]):
            fragments[table["logical_id"]].append((page_number, table))
        for parts in fragments.values():
            if len(parts) < 2:
                continue   # 続き断片が無い表は割れない
            joined, _text, row_pages = extract_low_power.join_fragments(parts)
            schema = extract_low_power.infer_schema(joined)
            if schema is None:
                continue
            if not extract_low_power.fold_page_continuations(joined, row_pages, schema):
                continue
            for row, page in zip(joined, row_pages):
                for cell in row:
                    if cell and "\n" in cell:   # 繋いだセルは改行を含む
                        out[page].append(extract_low_power._clean_text(operating.norm_text(cell)))
        return out


def complete_truncated_cells(base: list[dict]) -> int:
    """括弧が閉じていない基礎行の parameter/condition を、bundleの結合gridにある
    同じセルの全文で置き換える。全文は「切れた文の直後が語境界で、括弧が閉じている」
    候補が**1つだけ**のとき採る。置き換えた欄の数を返す。"""
    folded = FoldedCells()
    fixed = 0
    for row in base:
        match = _BASIS_EN.search(row.get("basis") or "")
        if not match:
            continue
        name, page = f"{match.group(1)}.en", int(match.group(2))
        for column in ("parameter", "condition"):
            text = row.get(column) or ""
            if not text or not extract_low_power._unbalanced(text):
                continue
            cands = {full for pg in (page, page + 1) for full in folded.on_page(name, pg)
                     if full.startswith(text) and full[len(text):][:1] == " "
                     and not extract_low_power._unbalanced(full)}
            if len(cands) == 1:
                row[column] = cands.pop()
                fixed += 1
    return fixed


# **条件の添字が値の後ろに落ちる。** 版面は `F` の右下に小さく `HCLK` を刷るので、
# セルの文字列にすると読み順が「基底 → 値 → 添字」になり `F = 16MHz HCLK` と出る。
# 式として読めないので記号のうしろへ戻す（`F_HCLK = 16MHz`）。
#
# **根で直すほうが良いのは分かっている**——`logical_tables.reattach_cell_subscripts` が
# geometry（小さいフォント・低い基線）から同じ直しをしていて、いまは人向け Markdown に
# しか効いていない。CSV 経路が読むのは `text_split`（版面が割ったままの綴り）で、
# `operating_rows` の正規化が**その改行を添字の境界だという前提**で書かれているため
# （`I⏎DD`→`I_DD`）、繋いだ側に替えると `I_DD` 系が丸ごと落ちる（converter 1.7.0 で
# 実測1,207行。`extract_low_power.join_fragments` にその記録がある）。列ごとに読む元を
# 分ける改修は別に立てる必要があるので、ここでは**条件の欄だけ**を綴りで直す。
#
# **歯止めは corpus の綴り**。`<記号>_<添字>` がこの表のどこかで実際に使われている
# ときだけ動かす——推測で新しい記号を作らない。全corpus実測: 当たるのは 702 箇所・
# 10 綴りで、どれも `symbol` 列か他の条件文に実在する（`F_HCLK` 19・`R_LOAD` 12・
# `V_DD33A` 10・`V_HV` 6・`V_CM` 3・`F_CORE` 2・`V_REFP` 2・`F_SYSCLK` 1・`V_CC12V` 1・
# `V_INN` は条件文に11）。
STRAY_SUBSCRIPT = re.compile(
    r"(?<![A-Za-z0-9_])(?P<sym>[A-Z])(?P<eq> *= *)(?P<value>[-+0-9.]+ *[A-Za-zΩ℃%/]*)"
    r" +(?P<sub>[A-Z][A-Z0-9]+)(?![A-Za-z0-9_])")
# 添字が `=` の**手前**に、空白を隔てて残る形（`F HCLK=144MHz`）。同じ歯止めで直す。
# **間に脚注の印が挟まることがある**（`F (3) HCLK=1MHz`）——版面では記号の右肩に脚注、
# 右下に添字が刷ってあり、読み順が「基底 → 脚注 → 添字」になる。印は落として繋ぐ
# （`symbol` 列でも `FOOTNOTE` を落としているのと同じ扱い）。
# 全corpus実測: 綴りは4つ——`F_HCLK`・`F_CORE` は corpus に実在し、
# `F_V5F` 84・`F_V3F` 76 は**どこにも実在しない**（CH32H417 の2つのコアの名前で、綴りが
# この壊れた形にしか出てこない）。推測で新しい記号を作らないので後者は動かさない。
SPACED_SUBSCRIPT = re.compile(
    r"(?<![A-Za-z0-9_])(?P<sym>[A-Z]) *(?:[（(]\d+[）)])? *"
    r"(?P<sub>[A-Za-z][A-Za-z0-9+]*)(?P<eq> *=)")
# **繋がってはいるが下線を持たない綴り**（`VDDA`・`CLOAD`）。converter の下付き結合は
# 基底と添字をそのまま連結するので下線が入らないが、この表の綴りは下線形が正
# （実測: 条件と項目名の中で下線あり 1,759・下線なし 67）。`symbol` 列も下線形なので、
# 揃えないと同じものが2通りに見える。**corpus に実在する綴りのときだけ**動かす。
JOINED_SUBSCRIPT = re.compile(
    r"(?<![A-Za-z0-9_])(?P<sym>[A-Z])(?P<sub>[A-Z][A-Z0-9]+)(?![A-Za-z0-9_])")
# 添字が `=` と値の**間**に落ちる形（`F = SYSCLK 16MHz`）。読み順が
# 「基底 → 等号 → 添字 → 値」になったもの。
MIDDLE_SUBSCRIPT = re.compile(
    r"(?<![A-Za-z0-9_])(?P<sym>[A-Z])(?P<eq> *= *)(?P<sub>[A-Z][A-Z0-9]+) +"
    r"(?P<value>[-+0-9.]+ *[A-Za-zΩ℃%/]*)(?![A-Za-z0-9_])")


# **引き算の式がマイナスの直後で折り返す**（`VDD33-`⏎`0.4V`、`(VINN-`⏎`100mV)`）。改行を空白に
# すると `V_DD33- 0.4V` になるので詰める。語の折り返し（`low-`⏎`level`）は後ろが数でないので
# 当たらない。全corpus実測（2026-12-22）: 6行、すべて電圧の差。
WRAPPED_MINUS = re.compile(r"(?<=[A-Z0-9])- (?=\d+(?:\.\d+)?m?V(?![A-Za-z]))")


def join_wrapped_minus(text: str) -> str:
    """折り返しで割れた引き算の式を詰める。

    >>> join_wrapped_minus("pin voltage = V_DD33- 0.4V")
    'pin voltage = V_DD33-0.4V'
    >>> join_wrapped_minus("from (VINN- 100mV) to (VINN+100mV)")
    'from (VINN-100mV) to (VINN+100mV)'
    >>> join_wrapped_minus("output low- level"), join_wrapped_minus("T_A = 25 - 5V")
    ('output low- level', 'T_A = 25 - 5V')
    """
    return WRAPPED_MINUS.sub("-", text)


def attested_symbols(rows: list[dict]) -> set[str]:
    """この表が実際に使っている `記号_添字` の綴り。"""
    out = {r.get("symbol", "") for r in rows}
    for r in rows:
        for column in ("condition", "parameter"):
            out.update(re.findall(r"(?<![A-Za-z0-9_])[A-Z]_[A-Z][A-Za-z0-9_]*",
                                  r.get(column) or ""))
    return {s for s in out if s}


def reattach_condition_subscripts(rows: list[dict]) -> int:
    """値の後ろに落ちた添字を記号のうしろへ戻す。直した欄の数を返す。"""
    known = attested_symbols(rows)
    fixed = 0
    for row in rows:
      for column in ("condition", "parameter"):
        text = row.get(column) or ""
        def swap(m: re.Match) -> str:
            whole = f"{m.group('sym')}_{m.group('sub')}"
            if whole not in known:
                return m.group(0)
            return f"{whole}{m.group('eq')}{m.group('value').rstrip()}"
        def join(m: re.Match) -> str:
            whole = f"{m.group('sym')}_{m.group('sub')}"
            return m.group(0) if whole not in known else f"{whole}{m.group('eq')}"
        def middle(m: re.Match) -> str:
            whole = f"{m.group('sym')}_{m.group('sub')}"
            if whole not in known:
                return m.group(0)
            return f"{whole}{m.group('eq')}{m.group('value').rstrip()}"
        def underscore(m: re.Match) -> str:
            whole = f"{m.group('sym')}_{m.group('sub')}"
            return whole if whole in known else m.group(0)
        changed = JOINED_SUBSCRIPT.sub(underscore, MIDDLE_SUBSCRIPT.sub(
            middle, SPACED_SUBSCRIPT.sub(join, STRAY_SUBSCRIPT.sub(swap, text))))
        if changed != text:
            row[column] = changed
            fixed += 1
    return fixed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=None,
                    help="出力先のディレクトリを上書きする（試験用）")
    args = ap.parse_args()

    base = frozen_base_rows()
    added = extract_low_power.collect_rows()

    # 電源レール名の下付きがセル内折り返しで`V DD`と割れる。凍結`build_operating`
    # （byte再現の参照実装）は触れず、この合成層でbase行の parameter/condition にも
    # 下付き結合を後処理として掛ける（addedはextract_low_power側で結合済み）。
    # build_operatingの「旧出力をbyte再現」は保ったまま、正本CSVだけ綺麗にする層。
    for row in base:
        row["parameter"] = extract_low_power._clean_text(row.get("parameter"))
        row["condition"] = extract_low_power._clean_text(row.get("condition"))
    # ページ跨ぎで切れたセル（括弧未閉じ）はbundleの結合gridの全文で補う（同じ合成層の仕事）。
    completed = complete_truncated_cells(base)
    print(f"括弧未閉じの基礎行をbundleの結合gridで補完: {completed} 欄", file=sys.stderr)

    combined = base + added
    # **値の後ろに落ちた添字を戻す**（`F = 16MHz HCLK` → `F_HCLK = 16MHz`）。
    # 重複を畳む前に直す——直すと同じ主張の行が畳めることがある。
    reattached = reattach_condition_subscripts(combined)
    for row in combined:
        for column in ("parameter", "condition"):
            row[column] = join_wrapped_minus(row.get(column) or "")
    print(f"条件の添字を記号のうしろへ戻した: {reattached} 行", file=sys.stderr)

    seen: set[tuple] = set()
    rows = []
    for r in combined:
        key = tuple(r.get(c, "") for c in operating.COLUMNS)
        if key in seen:
            continue
        seen.add(key)
        rows.append(r)
    rows.sort(key=lambda r: (r["series"], r["symbol"], r["condition"], r["typ"]))

    dest = paths.table("operating_conditions", args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=operating.COLUMNS)
        w.writeheader()
        w.writerows({c: r.get(c, "") for c in operating.COLUMNS}
                    for r in rows)
    from collections import Counter  # noqa: PLC0415
    print(f"{dest}: {len(rows)} 行 "
          f"{dict(Counter(r['confidence'] for r in rows))} "
          f"(base {len(base)} + added {len(combined) - len(base)}"
          f", dedup {len(combined) - len(rows)})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
