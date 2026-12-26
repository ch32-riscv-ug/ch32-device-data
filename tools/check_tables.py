#!/usr/bin/env python3
"""Check that every reference between the normalised tables actually joins.

The tables are meant to be used relationally -- products join series, pins join
products, everything that names a document joins documents.csv -- so a value
that fails to join is a defect, whether a typo, a normalisation gap, or a row
that never got generated. Prints each violation and exits non-zero on any.

Usage:
    uv run tools/check_tables.py [--tables tables]
"""

from __future__ import annotations

import argparse
import collections
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline" / "common"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline" / "build"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import signal_vocabulary  # noqa: E402


import paths  # noqa: E402


def load(tables: Path | None, name: str) -> list[dict]:
    """catalog/evidence の表。``tables`` は試験用の上書きディレクトリ。"""
    path = paths.table(name, tables)
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_index(name: str) -> list[dict]:
    with paths.index(name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


# 索引 `pinout` が語彙で覆えなかった signal。**目標は 0** で、ここに並んでいるのは
# まだ埋まっていない穴の実測値。増えたら失敗させ、減らしたらこの表も一緒に減らす。
#
#   AETR / AETR2 / TIETR   CH32V003。ADCのトリガがADC2 fieldのどちらか資料が
#                          決めていない（worklist の F-8）。資料側なので埋まらない
#   HO* / LO* / IS* / QII  CH32M030 のモータ駆動。比較表が
#                          `Source current module ISOURCE` のように群を名乗る
#   SWIM                   CH32M030 PA3。資料に対応の記述が見つかっていない
#   Q_DET* / V_DET         CH32M030 の検出入力。周辺名を名乗らない綴り
# 2026-08-25 に最後の26種（CH32M030 の専用機能・CH32V003 の略記・CH32V208 の
# `ANT`）を語彙へ入れて空になった。**空であることが検査の対象**——新しい綴りが
# 資料に現れれば、ここに名前が無いので落ちる。
KNOWN_ROLE_GAPS: dict[str, int] = {}

# 索引 `pinout` の `remap-N` 行のうち、**どの selector がその経路を選ぶのか
# 名前を付けられなかった行**の実測値。`(series, signal)` ごとに数える。
#
# `candidates/_report.json` の `unresolved`（worklist の F-6 の32）とは**別の
# 数**です。あちらは candidate 1件ごとの function 数、こちらは 103 型番へ
# 展開したあとの行数で、しかも candidate を作る経路（RM格子）を通らない
# 事実——datasheet の pin 表が片方の版だけで書いた経路——はあちらに現れま
# せん。「未解決は32件だけ」を index に対する主張として読むと合わないので、
# index 側の数はここで別に持ちます（2026-08-28 に監査で指摘された）。
#
#   ~~I2S3_*~~  CH32V303/305/307/317 の35行は 2026-08-28 に解消（F-6）。「V30x の RM
#            格子が書かない」＝資料側と記録してあったが、**V407/V467 の格子が同じ
#            `SPI3_REMAP` の下に I2S3 を名指ししていた**ので、周辺の対応
#            （I2S3 = I2S モードの SPI3）を語彙に入れて決めた
#   ~~UHSIF_*~~  CH32H417 の PF12/PF13/PE7 は **2026-09-23 に資料側で解けた**（F-51）。
#            中文版だけが remap 欄に `UHSIF_PORT0_1` と書き、英語版の同じ欄は空で、
#            RM 格子も値1を PC1→PORT3 のようにずらして当てていたので裏づける行が
#            無かった。**英語版 RM の 1.7→1.8 改版**で格子が値1を PF12/PF13/PE7 に
#            当てるようになり、`remap_routes` に3行（全部 confirmed）が入って穴が閉じた。
#   ~~FSMC_NADV / TIM1_CH3N~~  CH32V407/V467 の10行は **2026-10-30 に資料側で解けた**。
#            2026-10-27 に CH32V407DS0.zh 1.3→1.4 が中文版だけで remap 欄に書き足し、
#            candidate は英語版の pin 表を読むので経路が付かなかった。**英語版 1.3→1.4** が
#            同じ欄を書いて `remap_routes` に入った。`TIM1_CH3N` の PE12（remap-3）は RM 表10-15 の
#            TIM1_RM=11 が裏づけ confirmed。`FSMC_NADV` の PD2（remap-1）は reference のまま——RM 表10-41
#            と datasheet の脚注は「FSMCEN=1&USBHS2EN=1&RB_UD_RST_SIE=0 で**既定の割り当て**が PD2 へ
#            移る」と書くもので、remap 値1（PB7）の経路ではない。両版の欄の置き方の問題で、RM 格子が
#            裏づけないので confirmed にならない
KNOWN_SELECTOR_GAPS: dict[tuple[str, str], int] = {}

# catalog/toolchains.csv の語彙。上流（MounRiver）の綴りではなく、こちらで
# 正規化した名前（build_toolchains.py の OS_NAME / ARCH_NAME / KIND_ORDER と対）。
TOOLCHAIN_KINDS = {"toolchain", "ide", "ide-community", "components"}
TOOLCHAIN_OSES = {"windows", "linux", "macos"}
TOOLCHAIN_ARCHES = {"", "x86", "x64", "arm64"}
TOOLCHAIN_API = "https://api.mounriver.com/mountriver/api/version/"

GPIO_NAME = re.compile(r"^P[A-H]\d{1,2}$")
GRID_VALUE = re.compile(r"!rm-remap-grid\(route=(?P<route>remap-\d+(?:;remap-\d+)*)\)")


GRID_ALSO = re.compile(r"(?<!!)rm-remap-grid\(route=(?P<route>(?:default|remap-\d+)(?:;(?:default|remap-\d+))*)\)")


def build_index_grid(basis: str) -> str | None:
    m = GRID_VALUE.search(basis) or GRID_ALSO.search(basis)
    return m.group("route") if m else None


# 同じ lead 番号を複数の pad が持つ組の数。**目標は「資料のとおり」**で、
# 増減はどちらも異常——増えれば結合セルの読み違い、減れば pad の取りこぼし。
# 内訳は kind の組で持つ。gpio どうしなら内部短絡、power どうしなら同じ節点。
KNOWN_SHARED_LEADS = {
    # 66: CH32V006F8U6（2026-12-08、ユーザーの判断の例外）が兄弟 F8U7 の lead 1 の組を持つ。
    ("gpio", "gpio"): 66,
    ("gpio", "other"): 15,
    ("power", "power"): 12,
    ("gpio", "gpio", "gpio"): 2,
    ("power", "power", "power"): 2,
}


# **min ≤ typ ≤ max が崩れている行**は、資料の誤植か、列を1つずらして読んだ跡。
# 名前で固定して、新しく増えたら落とす（`KNOWN_SHARED_LEADS` と同じ流儀）。
#
# `CH32V006DS0` の英語版 p.37 は `V_PVDhyst` を **5 / 20 / 6 mV** と刷っている
# （2026-09-11に版面を描画して確認）。中文版は 60 で、兄弟の `CH32V002` も 5/20/60 なので
# **英語版が 0 を落とした誤植**。行はすでに `conflict` で両論を持っている。
KNOWN_UNORDERED_VALUES = {
    ("operating_conditions", "CH32V005;CH32V006", "V_PVDhyst", "5", "20", "6"),
}
_NUMERIC_VALUE = re.compile(r"^[-+]?(?:\d+(?:\.\d+)?|\.\d+)$")


def ordered_values(t: dict) -> list[str]:
    """`min ≤ typ ≤ max` が数として読める行で成り立っているか。

    **列を1つずらして読むと、たいてい大小が崩れる。** 資料の誤植と区別は付かないので
    自動では直さず、**名前で固定した例外の外に出たら落とす**。数として読めない値
    （`0.8*VDD`・`5*tHCLK`・`±10`・`∞`）は比べない——式や記号は大小を言えない。
    """
    bad = []
    for name in ("operating_conditions", "absolute_maximum_ratings"):
        for row in t.get(name, ()):
            def number(key):
                text = (row.get(key) or "").strip()
                return float(text) if _NUMERIC_VALUE.match(text) else None
            low, typical, high = number("min"), number("typ"), number("max")
            pairs = [("min", low, "max", high), ("min", low, "typ", typical),
                     ("typ", typical, "max", high)]
            for lo_name, lo, hi_name, hi in pairs:
                if lo is None or hi is None or lo <= hi:
                    continue
                key = (name, row["series"], row["symbol"],
                       row.get("min", ""), row.get("typ", ""), row.get("max", ""))
                if key in KNOWN_UNORDERED_VALUES:
                    continue
                bad.append(f"{name}: {row['series']} {row['symbol']} は "
                           f"{lo_name}={lo:g} > {hi_name}={hi:g}"
                           f"（{row['parameter'][:40]}）——列のずれか資料の誤植。"
                           "確かめて check_tables.py の KNOWN_UNORDERED_VALUES へ")
                break
    return bad


def timer_channels(t: dict) -> list[str]:
    """`index/timers.channels` が pin に出ているチャネル番号と噛み合っているか。

    番号は**1から連番**（全corpus実測 2026-09-15: 55 の timer×family すべて）。
    これを見ておくと、**役目の綴りが崩れたときに索引の数が黙って化ける**のを捕まえる
    ——`CH3(AF13)Q`（区切りの無い `(AFn)`）で `CH32H417 TIM11` が **313 チャネル**、
    `CH1_3`（`_3` は CH32V407 の remap 変種の番号）で `CH32V407 TIM1` が **13 チャネル**
    と出ていた。どちらも数字を全部繋いだのが原因で、行は正しそうな顔をしている。
    """
    # **`build_index` と同じ数え方でなければ意味がない。** あちらは相補出力（`CH1N`）を
    # 除いて最大値を採るので、ここで含めると「検査は落ちるのに、言われたとおり
    # `build_index` を回しても直らない」ことになる（2026-09-15の監査で指摘。いまは
    # 最大値が一致するので表面化していなかった）。
    seen: dict[tuple[str, str], set[int]] = {}
    for r in t["index:pinout"]:
        if not (r["peripheral"].startswith("TIM") and r["role"].startswith("CH")):
            continue
        if r["role"].endswith("N"):
            continue
        found = re.match(r"CH(\d+)", r["role"])
        if found:
            seen.setdefault((r["family"], r["peripheral"]), set()).add(int(found.group(1)))
    bad = []
    for key, numbers in sorted(seen.items()):
        ordered = sorted(numbers)
        if ordered != list(range(1, len(ordered) + 1)):
            bad.append(f"index:timers: {key[0]} {key[1]} のチャネル番号が "
                       f"1からの連番でない（{ordered}）——役目の綴りが崩れている疑い")
    stated = {(r["family"], r["timer"]): r["channels"] for r in t["index:timers"]}
    for key, numbers in sorted(seen.items()):
        want = str(max(numbers))
        if key in stated and stated[key] != want:
            bad.append(f"index:timers: {key[0]} {key[1]} の channels が "
                       f"{stated[key]!r} だが pin に出ているのは {want}")
    return bad


def shared_leads(t: dict) -> list[str]:
    """同じ (part_number, pin) を持つ pad の組を数え、記録と突き合わせる。"""
    together: dict[tuple[str, str], list[dict]] = {}
    for r in t["pins"]:
        if r["pin"] in ("", "EP"):
            continue
        together.setdefault((r["part_number"], r["pin"]), []).append(r)
    found: dict[tuple, int] = {}
    for members in together.values():
        if len(members) < 2:
            continue
        shape = tuple(sorted(m["kind"] for m in members))
        found[shape] = found.get(shape, 0) + 1
    out = []
    for shape in sorted(set(found) | set(KNOWN_SHARED_LEADS)):
        now, before = found.get(shape, 0), KNOWN_SHARED_LEADS.get(shape, 0)
        if now != before:
            out.append(f"pins: 同じ lead 番号を共有する {'+'.join(shape)} の組が "
                       f"{before} から {now} に変わった——結合セルの読み方か "
                       "pad の拾い方が動いている（tables/README.ja.md の"
                       "「同じlead番号を複数のpadが持つ行」）")
    return out


# 表 → その列を決めている生成器と定数。**生成器を書き換えたのに表を作り直して
# いない**ことを見つけるための対応表で、`pipeline/common/paths.py` が「どこに置くか」を1箇所で
# 決めているのと対になる（あちらが場所、こちらが形）。
#
# **この検査は実際に2件の取りこぼしを見つけました。** 2026-08-26 の区分やり直しで
# `remap_routes` と `timers` から導出列（`peripheral`/`role`、`channels`/
# `complementary`）を外す設計にしたのに、CSV を作り直していなかった——ツールと
# 生成物が2日ずれたまま、どの検査にも掛からずにいた（worklist の F-54）。
# 中身の鮮度は PDF が要るので CI では見られないが、**列の食い違いなら CSV の1行目と
# ソースの定数を読むだけで分かる**。
#
# 値は (ファイル名, 定数名)。定数は `ast` で読むので、pdfplumber を要する生成器でも
# import せずに見られる。
COLUMN_SOURCES: dict[str, tuple[str, str]] = {
    "adc_internal": ("extract_adc_internal.py", "COLUMNS"),
    "adc_triggers": ("extract_adc_triggers.py", "COLUMNS"),
    "exti_lines": ("extract_exti_lines.py", "COLUMNS"),
    "pvd_levels": ("extract_pvd_levels.py", "COLUMNS"),
    "timer_itr": ("extract_timer_itr.py", "COLUMNS"),
    "opa_cmp_selects": ("extract_opa_cmp_selects.py", "COLUMNS"),
    "dac_triggers": ("extract_dac_triggers.py", "COLUMNS"),
    "adc_dual_modes": ("extract_adc_dual_modes.py", "COLUMNS"),
    "clock_configs": ("build_clock.py", "CONFIG_COLUMNS"),
    "clock_enables": ("extract_clock_enables.py", "COLUMNS"),
    "clock_init": ("build_clock.py", "INIT_COLUMNS"),
    "clock_prescalers": ("build_clock.py", "PRESCALER_COLUMNS"),
    "clock_sources": ("build_clock.py", "SOURCE_COLUMNS"),
    "clock_symbols": ("build_clock.py", "SYMBOL_COLUMNS"),
    "cores": ("build_tables.py", "CORE_COLUMNS"),
    "debug_data": ("extract_debug_data.py", "COLUMNS"),
    "debug_wiring": ("extract_debug_wiring.py", "COLUMNS"),
    "device_id_addresses": ("build_device_ids.py", "ADDRESS_COLUMNS"),
    "device_ids": ("build_device_ids.py", "ID_COLUMNS"),
    "esig": ("extract_esig.py", "COLUMNS"),
    "dma_requests": ("extract_dma_requests.py", "COLUMNS"),
    "documents": ("build_documents.py", "DOCUMENT_COLUMNS"),
    "errata": ("build_tables.py", "ERRATA_COLUMNS"),
    "eval_boards": ("build_eval_boards.py", "COLUMNS"),
    "evt_examples": ("build_evt_examples.py", "COLUMNS"),
    "evt_variants": ("build_evt_variants.py", "COLUMNS"),
    "families": ("build_tables.py", "FAMILY_COLUMNS"),
    "features": ("extract_features.py", "COLUMNS"),
    "figures": ("extract_figures.py", "COLUMNS"),
    "flash_geometry": ("extract_flash_geometry.py", "COLUMNS"),
    "flash_program_method": ("extract_flash_program_method.py", "COLUMNS"),
    "interrupts": ("build_interrupts.py", "COLUMNS"),
    "link_firmware": ("build_link_firmware.py", "COLUMNS"),
    "link_firmware_issues": ("build_link_firmware.py", "ISSUE_COLUMNS"),
    "memory_configs": ("extract_memory.py", "COLUMNS"),
    "memory_map": ("build_memory_map.py", "COLUMNS"),
    "opa_cmp_registers": ("extract_opa_cmp_registers.py", "COLUMNS"),
    "operating_conditions": ("operating_rows.py", "COLUMNS"),
    "absolute_maximum_ratings": ("extract_absolute_maximum.py", "COLUMNS"),
    "option_bytes": ("extract_option_bytes.py", "BYTE_COLUMNS"),
    "option_byte_fields": ("extract_option_bytes.py", "FIELD_COLUMNS"),
    "packages": ("build_tables.py", "PACKAGE_COLUMNS"),
    "pin_alternate": ("build_pin_alternate.py", "COLUMNS"),
    "pin_functions": ("extract_pin_tables.py", "FUNCTION_COLUMNS"),
    "pin_conditions": ("extract_pin_conditions.py", "COLUMNS"),
    "pins": ("extract_pin_tables.py", "PIN_COLUMNS"),
    "product_attributes": ("build_tables.py", "ATTRIBUTE_COLUMNS"),
    "products": ("build_tables.py", "PRODUCT_COLUMNS"),
    "register_blocks": ("extract_registers.py", "BLOCK_COLUMNS"),
    "register_fields": ("extract_registers.py", "FIELD_COLUMNS"),
    "registers": ("extract_registers.py", "REGISTER_COLUMNS"),
    "remap_fields": ("build_remap.py", "FIELD_COLUMNS"),
    "remap_routes": ("build_remap.py", "ROUTE_COLUMNS"),
    "series": ("build_tables.py", "SERIES_COLUMNS"),
    "sources": ("build_sources.py", "COLUMNS"),
    "systick": ("build_systick.py", "COLUMNS"),
    "timers": ("extract_timers.py", "COLUMNS"),
    "toolchains": ("build_toolchains.py", "COLUMNS"),
    "usbpd_plumbing": ("extract_usbpd_plumbing.py", "COLUMNS"),
    "index:capabilities": ("build_capabilities.py", "CAPABILITY_COLUMNS"),
    "index:conflicts": ("build_conflicts.py", "COLUMNS"),
    "index:debug_interfaces": ("build_debug_interfaces.py", "COLUMNS"),
    "index:dma": ("build_index.py", "DMA_COLUMNS"),
    "index:features": ("build_feature_tags.py", "COLUMNS"),
    "index:parts": ("build_index.py", "PARTS_COLUMNS"),
    "index:pinout": ("build_index.py", "PINOUT_COLUMNS"),
    "index:register_layouts": ("extract_registers.py", "LAYOUT_COLUMNS"),
    "index:register_map": ("build_index.py", "MAP_COLUMNS"),
    "index:registers": ("build_index.py", "REGISTERS_COLUMNS"),
    "index:routes": ("build_index.py", "ROUTES_COLUMNS"),
    "index:timers": ("build_index.py", "TIMERS_COLUMNS"),
}

# 出所の列。`build_tables.py` の6表は**データ列だけを定数に持ち**、確度と根拠は
# 列ごとに（`flash_bytes_confidence` のように）書き出し時に足すので、定数は
# ヘッダの接頭辞になる。それ以外の表は定数がヘッダそのもの。
PROVENANCE = re.compile(r"^(#|confidence|basis|.+_(confidence|basis))$")


def column_definitions() -> dict[str, list[str]]:
    """`tools/build_*.py` の module-level な列定数を、import せずに読む。

    生成器の多くは pdfplumber を要するが、この検査は標準ライブラリだけで動く
    必要がある（CI がそう）。定数はどれもリテラルのリストなので `ast` で足りる。
    """
    import ast  # noqa: PLC0415

    out: dict[str, list[str]] = {}
    generators = (list((paths.REPO / "pipeline" / "build").glob("*.py"))
                  + list((paths.REPO / "pipeline" / "extract").rglob("*.py")))
    for path in sorted(generators):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for node in tree.body:
            if not isinstance(node, ast.Assign):
                continue
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id.endswith("COLUMNS"):
                    try:
                        out[f"{path.name}:{target.id}"] = ast.literal_eval(node.value)
                    except ValueError:
                        pass
    return out


def out_option(t: dict) -> list[str]:
    """表を書く生成器が、試験用の出力先 `--out` を受けること。

    **受けないと、抽出を変えて様子を見るのに正本を上書きするしか手が無い。**
    `evidence/README` は「出力先は各ツールが `pipeline/common/paths.py` で決めます
    （`--out <dir>` は試験用の上書き）」と全 tool について書いていたが、
    `build_evt_examples.py` は argparse 自体を持たず、
    `--out` を渡しても黙って無視して `evidence/` に書いていた——2026-08-29 に
    それで正本を1つ潰した。文書のほうが正しく、tool が追いついていなかった。

    表を書くかどうかは、`paths.write(...)` を呼ぶか、`paths.table(...)` /
    `paths.index(...)` の戻りを変数に束ねている（＝書き出し先として持つ）かで見る。
    読むだけの tool（`with paths.table(name).open(...)`）は対象にしない。
    """
    import ast  # noqa: PLC0415

    out = []
    # 生成器は `pipeline/build/` と `pipeline/extract/<層>/` の2か所にある。
    for path in sorted((paths.REPO / "pipeline" / "build").glob("*.py")) + sorted(
            (paths.REPO / "pipeline" / "extract").rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        writes = takes_out = False
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = getattr(node.func, "attr", "")
            if name == "write" and getattr(node.func.value, "id", "") == "paths":
                writes = True
            if name == "add_argument" and any(
                    isinstance(a, ast.Constant) and a.value == "--out" for a in node.args):
                takes_out = True
        for node in ast.walk(tree):
            if (isinstance(node, ast.Assign) and isinstance(node.value, ast.Call)
                    and getattr(node.value.func, "attr", "") in ("table", "index")
                    and getattr(getattr(node.value.func, "value", None), "id", "") == "paths"):
                writes = True
        if writes and not takes_out:
            out.append(f"{path.name}: 表を書くのに `--out` を受けない"
                       "——正本を上書きせずに試す方法が無い")
    return out


def conflict_keys(t: dict) -> list[str]:
    """正本の全表（catalog＋evidence）が build_conflicts.KEYS に居るか。

    KEYS 漏れは build_conflicts を**回したときにしか**落ちず、R-29 の新表では
    翌日の update.yml（CI）まで気づかれなかった。表を足した commit の
    check_tables で即死させる。
    """
    import build_conflicts  # noqa: PLC0415  importだけ（生成はしない）
    canonical = paths.SOURCE_TABLES
    out = []
    for name in canonical:
        if name not in build_conflicts.KEYS:
            out.append(f"{name}: build_conflicts.KEYS に行を名指す鍵が無い"
                       "——表を足したら KEYS も足すこと")
    for name in build_conflicts.KEYS:
        if name not in canonical:
            out.append(f"build_conflicts.KEYS の {name} が正本の表に無い"
                       "——表を消したら KEYS からも消すこと")
    return out


def column_drift(t: dict) -> list[str]:
    """表のヘッダが、その列を決めている生成器の定数と合っているか。

    **合わないなら生成器を書き換えて表を作り直していない。** 中身が古いことは
    PDF を持たない CI では見られないが、列が動いたことなら1行目で分かる。
    """
    defined = column_definitions()
    out = []
    for name in sorted(t):
        where = COLUMN_SOURCES.get(name)
        if where is None:
            out.append(f"{name}: 列を決めている生成器が COLUMN_SOURCES に無い"
                       "——表を足したら対応も足すこと")
            continue
        columns = defined.get(f"{where[0]}:{where[1]}")
        if columns is None:
            out.append(f"{name}: {where[0]} の {where[1]} を読めない"
                       "（リテラルのリストでなくなった？）")
            continue
        header = list(t[name][0]) if t[name] else []
        if header == columns:
            continue
        extra = header[len(columns):]
        if header[:len(columns)] == columns and all(PROVENANCE.match(c) for c in extra):
            continue  # 出所列を書き出し時に足す表（build_tables.py の6表）
        out.append(
            f"{name}: ヘッダが {where[0]} の {where[1]} と違う"
            f"（定数のみ={[c for c in columns if c not in header]} / "
            f"表のみ={[c for c in header if c not in columns]}）"
            "——生成器を書き換えて表を作り直していない")
    return out


def generator_path(name: str) -> Path | None:
    """生成器のファイルを**名前で**引く（`pipeline/build/` でも `pipeline/extract/<層>/` でもよい）。

    ファイル名は両方の木で一意（`column_definitions` も名前で引いている）。
    """
    direct = paths.REPO / "pipeline" / "build" / name
    if direct.is_file():
        return direct
    hits = sorted((paths.REPO / "pipeline" / "extract").rglob(name))
    return hits[0] if hits else None


# regenerate.py に名前が出ない生成器と、それを呼ぶ生成器。
CALLED_BY = {"build_documents.py": "build_tables.py",
             # `operating_rows`は基礎行のライブラリで、正本生成器がimportして呼ぶ。
             "operating_rows.py": "build_operating_conditions.py"}


def regeneration_coverage() -> list[str]:
    """`COLUMN_SOURCES` の生成器が全部 `regenerate.py` の順序に載っているか。

    **載っていない生成器は `--full` で走らない**ので、原本が改版されても表だけが
    古いまま残り、しかも列は合っているので `column_drift` にも掛からない。R-32 で
    新設した `build_flash_program_method` が実際にこの穴に落ちていた（2026-09-06）。
    """
    text = (paths.REPO / "pipeline" / "publish" / "regenerate.py").read_text(encoding="utf-8")
    out = []
    for name, (source, _) in sorted(COLUMN_SOURCES.items()):
        stem = source[:-3]
        if stem in text:
            continue
        # 別の生成器の中から呼ばれるものは regenerate.py に名前が出ない
        # （`build_documents` は `build_tables` が呼ぶ）。**呼ぶ側が順序に載っていて、
        # 実際にimportしていること**まで確かめる——ただ免除すると穴になる。
        caller = CALLED_BY.get(source)
        caller_path = generator_path(caller) if caller else None
        if (caller_path is not None and caller[:-3] in text
                and stem in caller_path.read_text(encoding="utf-8")):
            continue
        out.append(f"{name}: 生成器 {source} が regenerate.py の順序に無い"
                   "——`--full` で再生成されない")
    return out


def workflow_ledger() -> list[str]:
    """正本を commit する workflow が、凍結台帳を同じcommitに入れているか。

    **人が触らずに変わる表**（`catalog/documents.csv`・`catalog/toolchains.csv`）を書く
    自動化は、台帳を置いていくと**自分が作った変更で次のCIが赤くなる**。常時赤い検査は
    読まれなくなるので、handoff はそれを決まりにしている。`update.yml` は守っていたが
    `toolchains.yml` は守っておらず、その commit（`fdb0e20`）のずれが**無関係な資料
    取り込みの走行で表面化**して、取り込みが動かした表と区別する手間が要った
    （2026-09-15）。決まりを文章ではなく検査で持つ。
    """
    root = Path(__file__).resolve().parents[1]
    flows = root / ".github" / "workflows"
    if not flows.is_dir():
        return []
    # **commit するかどうかで見る。** `git add` だけを見ていたら抜け道が4つあった
    # （2026-09-15の監査: `.yaml` 拡張子・`git commit -a`・コメント行の `--record`・
    # staging だけで commit しない workflow を誤って落とす）。正本を commit する
    # workflow だけを対象にし、台帳を**走らせている**ことと**同じcommitに入れている**
    # ことの両方を見る——F-65 は後者が抜けて起きた。
    commits = re.compile(r"^\s*(?:-\s*)?git commit\b", re.M)
    stages = re.compile(r"git add\s+(?:-A\b|-a\b|\.|[^\n]*\b(?:catalog|evidence|index)/)")
    commits_all = re.compile(r"git commit\b[^\n]*\s-[a-zA-Z]*a")
    # `#` より後ろに書かれた `--record` は**コメントか文字列**で、走らない
    # （`run: echo "# was check_baseline.py --record"` で通ってしまっていた）。
    records = re.compile(r"^[^#\n]*check_baseline\.py --record", re.M)
    ledger = re.compile(r"git add\s+(?:-A\b|-a\b|\.|[^\n]*pipeline/baseline/tables\.csv)")
    out = []
    for path in sorted(list(flows.glob("*.yml")) + list(flows.glob("*.yaml"))):
        text = path.read_text(encoding="utf-8")
        if not commits.search(text):
            continue
        if not (stages.search(text) or commits_all.search(text)):
            continue
        name = f".github/workflows/{path.name}"
        if not records.search(text):
            out.append(f"{name}: 正本を commit するのに "
                       "`check_baseline.py --record` を走らせていない"
                       "——台帳が置いていかれ、次の走行が赤くなる")
        elif not (ledger.search(text) or commits_all.search(text)):
            out.append(f"{name}: `check_baseline.py --record` は走らせているが "
                       "`pipeline/baseline/tables.csv` を同じcommitに入れていない"
                       "——台帳が置いていかれるのは同じこと")
    return out


def pin_numbering(t: dict) -> list[str]:
    """封装の公称 lead 数と、pins が持つ番号の連番が一致するか。

    **これは資料に依らない検査です。** LQFP100 の足は 1〜100 の100本しかなく、
    それは package 名が言っていること——pin 表の読み方が正しいかどうかを、
    pin 表とは別の出所（`index/packages.pin_count`）で測れる唯一の不変条件
    です。番号は行のキーなので、抜けても他の行はずれず、読み比べるだけでは
    気付けません。

    実際にこれで5型番が見つかりました（2026-08-28）。資料が「使わない」と
    書いた足（`NC`・`未使用`・`Unused`）を pad と見ていなかったため、
    CH32V203RBT6 の lead 47 は直前の pad 名 `VDD_2` を継いで**別の pad に
    化け**、48 は落ち、CH32V205VCT6・CH32V303/307/317VCT6 の lead 73 が
    落ちていました（`extract_pins.NO_CONNECT`）。

    exposed pad は番号を持たない（`EP`）ので数に入れない。同じ番号を複数の
    pad が持つ行（内部短絡・共用節点）は `shared_leads` が別に見るので、
    ここは番号の**集合**だけを見る。
    """
    count_of = {r["package"]: r["pin_count"] for r in t["packages"]}
    leads: dict[str, set[int]] = collections.defaultdict(set)
    for r in t["pins"]:
        if r["pin"].isdigit():
            leads[r["part_number"]].add(int(r["pin"]))
    out = []
    for product in sorted(t["products"], key=lambda r: r["part_number"]):
        part, package = product["part_number"], product["package"]
        want = count_of.get(package)
        if not want or not want.isdigit():
            continue
        got = leads.get(part, set())
        expected = set(range(1, int(want) + 1))
        missing = sorted(expected - got)
        extra = sorted(got - expected)
        if missing:
            out.append(f"pins: {part} ({package}, {want} lead) の lead 番号 "
                       f"{missing} が無い——pin 表の行を落としている"
                       "（NC の足も番号を持つ。extract_pins.NO_CONNECT）")
        if extra:
            out.append(f"pins: {part} ({package}, {want} lead) に範囲外の lead 番号 "
                       f"{extra} がある——列の対応か番号の読みが違う")
    return out


def pin_role_coverage(t: dict) -> list[str]:
    """索引 `pinout` が覆えていない signal を、記録してある実測値と突き合わせる。

    **数の閾値ではなく名前で持つ。** 「95%以上あればよい」にすると、片方が
    直って別の穴が開いても気付けない。名前で持てば、新しい綴りが増えたことも
    埋まったことも、どちらも同じ検査が言う。
    """
    import build_index  # noqa: PLC0415

    _, unresolved = build_index.pinout_rows(t["products"], t["pins"], t["pin_functions"],
                                            t["remap_routes"])
    found: dict[str, int] = {}
    for (_, signal), count in unresolved.items():
        found[signal] = found.get(signal, 0) + count
    out = []
    for signal in sorted(set(found) | set(KNOWN_ROLE_GAPS)):
        now, before = found.get(signal, 0), KNOWN_ROLE_GAPS.get(signal, 0)
        if now > before:
            out.append(f"pinout: 語彙で覆えない {signal!r} が {before} 行から "
                       f"{now} 行に増えた（pipeline/common/signal_vocabulary.py に規則を足すか"
                       "、抽出を直す）")
        elif now < before:
            out.append(f"pinout: 語彙で覆えない {signal!r} が {before} 行から "
                       f"{now} 行に減った——KNOWN_ROLE_GAPS を更新すること")
    return out


def routes_backed_by_pins(t: dict) -> list[str]:
    """`remap_routes` の各経路が、その series の pin 表に実在するか。

    **どちらも同じ datasheet の pin 表から来るのに、通る道が違います。**
    `pin_functions` は `extract_pin_tables` が bundle から両言語版を突き合わせたもの、
    `remap_routes` は `build_all` が作った candidate 経由。**同じ事実の2つの読みが
    食い違っていないことを、ここで初めて突き合わせます。**

    これが無かったために、candidate が**別の series の pin 表**を読んでいても
    誰も気付きませんでした（2026-08-28 の監査を追って発覚）:

    - CH32V317 が `CH32V303/305/307引脚定义`（表3-1）を読み、V307 の
      `ETH_*`54 経路と `FSMC_*`34 経路が**そのまま CH32V317 の経路として**
      入っていた。88 経路が V307 と1つ違わず一致していたのが証拠で、
      CH32V317 自身の表（表3-2）には `ETH_`/`FSMC_` が1つも無い（F-50）
    - CH32X033 が `CH32X035引脚定义` を読み、series 全体の経路が別の pad 由来
    - CH32M030C8U3 が `QFN48X7_A` ではなく `QFN48` の番号列を読んでいた

    lead 番号ではなく **(pad, signal)** で見る。同じ series の型番なら封装で
    lead 番号は変わるが、pad にその signal が出るかは series の性質なので。
    """
    series_of = {r["part_number"]: r["series"] for r in t["products"]}
    backed: dict[str, set] = collections.defaultdict(set)
    for r in t["pin_functions"]:
        series = series_of.get(r["part_number"])
        if series:
            backed[series].add((r["pad"], r["signal"]))
    missing: dict[tuple[str, str], int] = collections.Counter()
    for r in t["remap_routes"]:
        if (r["pad"], r["signal"]) not in backed[r["series"]]:
            missing[(r["series"], r["signal"])] += 1
    if not missing:
        return []
    out = [f"remap_routes: pin_functions に無い (pad, signal) の経路が "
           f"{sum(missing.values())} 行ある——candidate がその series の pin 表とは"
           "別の表・別の列を読んでいる疑い（build_all.choose_table）"]
    for (series, signal), count in sorted(missing.items(), key=lambda kv: -kv[1])[:10]:
        out.append(f"  {series} の {signal}: {count} 行")
    return out


# `remap_routes` の異論（F-73）。`!<出所>(value=<値>)`。
REMAP_DISSENT = re.compile(r"\+!(?P<source>[a-z-]+)\(value=(?P<value>\d+)\)")


# `remap_fields` の異論（F-76）。`!<出所>(bits=<register>:<bit>;…)`。
FIELD_DISSENT = re.compile(r"\+!(?P<source>[a-z-]+)\(bits=(?P<bits>[^)]*)\)")


def remap_field_conflicts(t: dict) -> list[str]:
    """`remap_fields` の `conflict` が、異を唱えた出所と bits を `basis` に書いているか。

    **この表には行ごとの `confidence` を付けていない**（全行 `reference`。`conflict` を
    除く）。行が複合で、列ごとに出所が違うから——`bits`/`register`/`field` は EVT header と
    application manual の**和集合**（片方しか名指さない register は他方の抜けで食い違いでは
    ない）、`valid_values` は6つの出所の和で**下限**、`reset_value` は manual だけ。
    1つの `confidence` を付けると `valid_values` の下限まで「2つの資料が一致」と読めて
    しまう。

    **`conflict` にするのは1つだけ**: header と manual が**同じ register に違う bit**を
    言ったとき。consumer が実際に書くのは `bits` なので、そこが食い違えば値が信用でき
    ない。`bits` は header を採り、manual の言い分を `basis` に残す。
    全corpus実測（2026-09-16）で **0 件**——覚書ではなくデータに出して数で固定する。
    """
    out = []
    for r in t["remap_fields"]:
        where = f"{r['series']} の {r['selector']}"
        found = FIELD_DISSENT.search(r["basis"] or "")
        if not r["bits"]:
            out.append(f"remap_fields: {where} に bits が無い")
        if r["confidence"] == "conflict" and not found:
            out.append(f"remap_fields: {where} は conflict なのに "
                       "`basis` が異を唱えた出所を書いていない")
        if found and r["confidence"] != "conflict":
            out.append(f"remap_fields: {where} の `basis` は異論を書いているのに "
                       f"confidence が {r['confidence']!r}")
        if found and found.group("bits") == r["bits"]:
            out.append(f"remap_fields: {where} の異論の bits が採った bits と同じ"
                       "——食い違っていない")
    return out


def remap_confidence(t: dict) -> list[str]:
    """`remap_routes` の確度が `basis` の顔ぶれと揃っているか。

    **2つの資料が言っていれば `confirmed`**（F-75。datasheet の pin 表と application
    manual。manual の述べ方が格子か説明文かは問わない——食い違いが起きるのは資料の
    あいだで、同じ manual の zh/en が経路について食い違うことは全corpusで無い）。
    片方しか言っていなければ `reference`。`conflict` は別の判断なので見ない。

    確度と `basis` がずれると「2つの資料が裏付けた経路」を数えられなくなるので、
    両方向で見る。
    """
    out = []
    for r in t["remap_routes"]:
        if r["confidence"] == "conflict":
            continue
        found = re.search(r"candidates\(([^:)]*)", r["basis"] or "")
        said = set(found.group(1).split("+")) if found else set()
        both = bool(said & build_remap_sources("datasheet")) and bool(
            said & build_remap_sources("manual"))
        where = f"{r['series']} の {r['signal']} ({r['selector']}={r['value']}, {r['pad']})"
        if both and r["confidence"] != "confirmed":
            # 値を格子から採った経路は pin 表がその値を言っていないので除く。
            continue
        if not both and r["confidence"] == "confirmed":
            out.append(f"remap_routes: {where} は confirmed なのに "
                       f"`basis` が資料を1つしか名乗っていない（{sorted(said)}）")
    return out


def build_remap_sources(kind: str) -> frozenset:
    import build_remap  # noqa: PLC0415
    return (build_remap.DATASHEET_SOURCES if kind == "datasheet"
            else build_remap.MANUAL_SOURCES)


def remap_conflicts(t: dict) -> list[str]:
    """`remap_routes` の `conflict` が、異を唱えた出所と値を `basis` に書いているか。

    この表の食い違いは pin 表と RM の格子が**同じ pad に別の selector 値**を与える形
    （F-73。`CH32M030` の `ADC_ETR` は pin 表が値1・格子が値0）。散文の記録が無いので、
    `!rm-remap-grid(value=N)` を書かないと `index/conflicts.csv` の `alternative` が
    空になり、consumer からは「食い違っているのは分かるが相手の言い分が分からない」に
    なる。印と確度が両方向で揃うこと、**異論の値が採った値と違うこと**まで見る。
    """
    out = []
    for r in t["remap_routes"]:
        where = f"{r['series']} の {r['signal']} ({r['selector']}={r['value']}, {r['pad']})"
        found = REMAP_DISSENT.search(r["basis"] or "")
        if r["confidence"] == "conflict" and not found:
            out.append(f"remap_routes: {where} は conflict なのに "
                       "`basis` が異を唱えた出所を書いていない")
        if found and r["confidence"] != "conflict":
            out.append(f"remap_routes: {where} の `basis` は異論を書いているのに "
                       f"confidence が {r['confidence']!r}")
        if found and found.group("value") == r["value"]:
            out.append(f"remap_routes: {where} の異論の値が採った値と同じ"
                       "——食い違っていない")
    return out


# 条件の項（`SDIOEN=1`・`RB_UC_RST_SIE=0`）。`&` で並ぶ。
# 1つの family に USB の全速コントローラーが2種類あるとき、製品表の種類 → pin 表の周辺名。
USB_CONTROLLER_PINS = {
    ("CH32V20x", "usbd"): "USB",      # PA11/PA12 の USBDM/USBDP
    ("CH32V20x", "usbhd"): "USBFS",   # PB6/PB7 の USBFS_DM/USBFS_DP
}


def usb_controllers_have_pins(capabilities: list[dict], pinout: list[dict]) -> list[str]:
    """製品表が「ある」と言う USB の端子が、その型番の pin 表に出ているか。

    2つは別の表なので、片方の読み取りを誤ると食い違う。CH32V203F8U6 は製品表の
    割れた列を読み落として USBFS と載り、pin 表は USBD の端子だけだった（2026-12-26、
    [core] の指摘まで気づかなかった）。逆向き（端子はあるが製品表に無い）は、pin 表が
    複数の封装で共用なので誤りと言えない（CH32V203K8T6）。

    >>> cap = [{"part_number": "CH32V203F8U6", "family": "CH32V20x", "capability": "usb-fs", "qualifier": "usbhd"}]
    >>> usb_controllers_have_pins(cap, [{"part_number": "CH32V203F8U6", "peripheral": "USB"}])
    ['capabilities: CH32V203F8U6 は usb-fs/usbhd だが、pinout に USBFS の端子が無い']
    >>> usb_controllers_have_pins(cap, [{"part_number": "CH32V203F8U6", "peripheral": "USBFS"}])
    []
    """
    pinned = {(r["part_number"], r["peripheral"]) for r in pinout}
    out = []
    for r in capabilities:
        need = USB_CONTROLLER_PINS.get((r["family"], r["qualifier"]))
        if r["capability"] == "usb-fs" and need and (r["part_number"], need) not in pinned:
            out.append(f"capabilities: {r['part_number']} は usb-fs/{r['qualifier']} だが、"
                       f"pinout に {need} の端子が無い")
    return out


CONDITION_TERM = re.compile(r"^[A-Z][A-Za-z0-9_]*=[01]$")


def pin_conditions_sane(t: dict) -> list[str]:
    """`pin_conditions` が「条件で pad が決まる」表として読めるか。

    この表は **(series, signal) ごとに条件を並べて、項の多い行が勝つ**という読み方で
    しか意味を持たない（`evidence/README.md`）。読み方が成り立つことを形で確かめる:

    - 条件は `NAME=0|1` を `&` で並べたもので、**同じ名前が2回出ない**
      （`SDIOEN=1&SDIOEN=0` は成り立たない条件で、勝ち負けが決まらない）
    - `(series, signal, condition)` は一意（同じ条件に2つの pad が付かない）
    - **1つの signal に条件が2つ以上**——1つしか無い行は「条件で動く」と言えず、
      `pinout` が既に言っていることと変わらない（抽出器が畳むはずのもの）
    - pad は `P<港><番号>` か空（空＝資料が「その条件では使えない」と書いている）
    - **pin 表が裏付ける**: pad があれば (signal, pad) が、無ければ signal が、
      その series の `pin_functions` に在ること
    - `errata` が空か、`errata.csv` に在る `id` で、**その errata がこの series を
      名指している**こと（`match` は文書を限定しない綴りなので、当てるだけだと
      `v30x-dvp-d5-default-map` が CH32V407 の注記にも当たる）
    - `errata` が入るのは**注記が裏付けた行だけ**（`basis` に `ds:` を持つ行）——
      ロットの条件は「自動で pad が変わる」という注記に付くもので、既定側には付かない
    """
    series_of = {r["part_number"]: r["series"] for r in t["products"]}
    pairs: dict[str, set] = collections.defaultdict(set)
    signals: dict[str, set] = collections.defaultdict(set)
    for r in t["pin_functions"]:
        series = series_of.get(r["part_number"])
        if series:
            pairs[series].add((r["signal"], r["pad"]))
            signals[series].add(r["signal"])
    errata_series = {r["id"]: set(r["series"].split(";")) for r in t["errata"]}
    out: list[str] = []
    seen: set[tuple[str, str, str]] = set()
    per_signal: dict[tuple[str, str], int] = collections.Counter()
    for r in t["pin_conditions"]:
        where = f"{r['series']} の {r['signal']} ({r['condition']})"
        terms = r["condition"].split("&")
        if not r["condition"] or not all(CONDITION_TERM.match(x) for x in terms):
            out.append(f"pin_conditions: {where} の条件が `NAME=0|1` の連言でない")
        names = [x.split("=")[0] for x in terms]
        if len(set(names)) != len(names):
            out.append(f"pin_conditions: {where} の条件に同じビットが2回出る")
        key = (r["series"], r["signal"], r["condition"])
        if key in seen:
            out.append(f"pin_conditions: {where} が重複している")
        seen.add(key)
        per_signal[(r["series"], r["signal"])] += 1
        if r["pad"] and not GPIO_NAME.match(r["pad"]):
            out.append(f"pin_conditions: {where} の pad {r['pad']!r} が pad の形でない")
        backed = ((r["signal"], r["pad"]) in pairs[r["series"]] if r["pad"]
                  else r["signal"] in signals[r["series"]])
        if not backed:
            out.append(f"pin_conditions: {where} の pad {r['pad'] or '(なし)'} を "
                       "その series の pin_functions が裏付けない")
        if r["errata"]:
            if r["errata"] not in errata_series:
                out.append(f"pin_conditions: {where} の errata {r['errata']!r} が errata.csv にない")
            elif r["series"] not in errata_series[r["errata"]]:
                out.append(f"pin_conditions: {where} の errata {r['errata']} は "
                           "この series を名指していない")
            if "ds:" not in r["basis"]:
                out.append(f"pin_conditions: {where} に errata が付いているが、"
                           "datasheet の注記が裏付けていない（`basis` に `ds:` が無い）")
    for (series, signal), count in sorted(per_signal.items()):
        if count < 2:
            out.append(f"pin_conditions: {series} の {signal} の条件が1つしかない"
                       "——条件で pad が動くと言えない")
    return out


# `figures` が持つ図の種類。いまは `pinout` だけ（worklist C2）——
# パッケージ外形図・システムブロック図を足すならここに足す。
FIGURE_KINDS = frozenset({"pinout"})


def figures_sane(t: dict) -> list[str]:
    """`figures` が「型番からその図の版面を引く表」として読めるか。

    この表は生成 README がページ直リンクを作るためだけに在るので、**引けない行が
    1つでもあると壊れたリンクになる**。形を4つ確かめる:

    - `part_number` は目録に在り、`document` は**その型番のデータシート**
    - ページは正の整数で、`page_zh`・`page_en` のどちらかは必ず埋まっている
    - `confidence` はページの数と一致する（両版なら `confirmed`、片版なら `reference`）
    - `basis` の `p.N` が列と同じ番号を言っている（列と DSL の二重持ちが離れない）

    そして**被覆**——`index/products.csv` の全型番に `pinout` の行が在ること。
    ピン配置図を持たない型番はいま0件なので、例外はここに名前で置く決まりにする
    （資料が図を描かない型番が出てきたら、人が見てからここへ足す）。
    """
    documents = {r["part_number"]: r["datasheet"] for r in t["products"]}
    # 図を要求するのは**データシートの表がその型番を載せている**ときだけ。
    # `CH32V006K8U6` は比較表にも订购情報にも無く（EVT だけが名乗る。F-76）、
    # ピン配置図の見出しも `CH32V006K8U7` としか刷られていない——「図が無い」の
    # ほうが版面どおりで、落とすべきは「載っているのに図が引けない」型番だけ。
    drawn = {r["part_number"] for r in t["products"]
             if "products:" in r["part_number_basis"]
             or "ordering:" in r["part_number_basis"]}
    out: list[str] = []
    covered: set[str] = set()
    for r in t["figures"]:
        where = f"{r['part_number']} の {r['kind']}"
        if r["part_number"] not in documents:
            out.append(f"figures: {where} の型番が products に無い")
        elif r["document"] != documents[r["part_number"]]:
            out.append(f"figures: {where} の document {r['document']!r} が "
                       f"その型番のデータシート {documents[r['part_number']]!r} と違う")
        if r["kind"] not in FIGURE_KINDS:
            out.append(f"figures: {where} の kind が {sorted(FIGURE_KINDS)} のどれでもない")
        pages = {}
        for lang in ("zh", "en"):
            value = r[f"page_{lang}"]
            if not value:
                continue
            if not value.isdigit() or int(value) < 1:
                out.append(f"figures: {where} の page_{lang} {value!r} がページ番号でない")
            else:
                pages[lang] = int(value)
        if not pages:
            out.append(f"figures: {where} がどちらの版のページも持たない")
        want = "confirmed" if len(pages) > 1 else "reference"
        if r["confidence"] != want:
            out.append(f"figures: {where} は {len(pages)} 版が持つので "
                       f"{want} のはずだが {r['confidence']!r}")
        said = {lang: int(page) for lang, page
                in re.findall(r":(zh|en)\(p\.(\d+)\)", r["basis"])}
        if said != pages:
            out.append(f"figures: {where} の basis {r['basis']!r} が "
                       f"列のページ {pages} と違う")
        if r["kind"] == "pinout":
            covered.add(r["part_number"])
    for part in sorted(drawn):
        if part not in covered:
            out.append(f"figures: {part} のピン配置図の行が無い")
    return out


def remap_selector_coverage(t: dict) -> list[str]:
    """`remap-N` の行が selector まで辿れているか、記録した実測値と突き合わせる。

    `pinout` の `remap-N` 行は「この pad にこの signal がこの経路で出る」と
    言っているだけで、**どのレジスタ field のどの値がその経路か**は
    `remap_routes` と結合して初めて分かります。結合できなかった行は
    `selector` が空になり、consumer からは「remap すれば出るが、書くレジスタが
    分からない」に見えます。

    `pin_role_coverage` と同じ持ち方——閾値ではなく `(series, signal)` の名前で
    持つ。片方が埋まって別の穴が開いたことも、増えたことも同じ検査が言う。

    **`remap-N` の行だけを見る。** `default`/`main` の行は selector を持たなくて
    当然です——`remap-N` の N は「あるフィールドにこの値を書く」という意味なので
    selector が無ければ行が意味をなさないのに対し、`default` は「remap を触らずに
    AF モードにすれば出る」という話で、そもそも remap フィールドを持たない周辺
    （ADC・OPA、AF 番号方式の family）が大半です。実測 4,128 行あり、数えても
    穴の指標になりません（2026-08-28 に確認）。
    """
    found: dict[tuple[str, str], int] = collections.Counter()
    for r in t["index:pinout"]:
        if r["route"].startswith("remap-") and not r["selector"]:
            found[(r["series"], r["signal"])] += 1
    out = []
    for key in sorted(set(found) | set(KNOWN_SELECTOR_GAPS)):
        now, before = found.get(key, 0), KNOWN_SELECTOR_GAPS.get(key, 0)
        if now == before:
            continue
        where = f"{key[0]} の {key[1]}"
        if now > before:
            out.append(f"pinout: selector を決められない {where} が {before} 行から "
                       f"{now} 行に増えた（remap_routes に経路が無いか、"
                       "pin 表の読みが壊れている）")
        else:
            out.append(f"pinout: selector を決められない {where} が {before} 行から "
                       f"{now} 行に減った——KNOWN_SELECTOR_GAPS を更新すること")
    return out


def index_checks(t: dict) -> list[str]:
    """索引は証拠から機械生成したもので、証拠に無い行が無いこと。manifest が中身と一致すること。

    pinout の戻し方は main() にある（route だけ格子の値を採る行があるため）。
    """
    bad: list[str] = []
    # routes ⊆ remap_routes
    routes = {(r["series"], r["selector"], r["value"], r["signal"], r["pad"]) for r in t["remap_routes"]}
    for r in t["index:routes"]:
        if (r["series"], r["selector"], r["value"], r["signal"], r["pad"]) not in routes:
            bad.append(f"routes: remap_routes にない行 {r['series']} {r['selector']} 値{r['value']} {r['signal']}")
    # registers（索引）⊆ register_fields ∪ registers（証拠）
    defines = {(r["family"], r["define"]) for r in t["register_fields"]}
    regs = {(r["family"], r["type"], r["register"]) for r in t["registers"]}
    for r in t["index:registers"]:
        if r["define"]:
            if (r["family"], r["define"]) not in defines:
                bad.append(f"registers(index): register_fields にない define {r['family']} {r['define']}")
        elif (r["family"], r["type"], r["register"]) not in regs:
            bad.append(f"registers(index): registers にない {r['family']} {r['type']}.{r['register']}")
    # register_map ⊆ register_blocks × registers、address = base + offset
    base_of = {(r["family"], r["block"]): int(r["base_address"], 16) for r in t["register_blocks"]}
    for r in t["index:register_map"]:
        base = base_of.get((r["family"], r["block"]))
        if base is None:
            bad.append(f"register_map: register_blocks にない block {r['family']} {r['block']}")
        elif r["register"] and (r["family"], r["type"], r["register"]) not in regs:
            bad.append(f"register_map: registers にない {r['family']} {r['type']}.{r['register']}")
        elif r["offset"] and int(r["address"], 16) != base + int(r["offset"], 16):
            bad.append(f"register_map: {r['family']} {r['block']}.{r['register']} の address が base+offset でない")
    # dma ⊆ dma_requests（綴りそのままの列で戻す）
    requests = {(r["family"], r["variant"], r["dma"], r["channel"], r["request_id"], r["request"])
                for r in t["dma_requests"]}
    for r in t["index:dma"]:
        if (r["family"], r["variant"], r["dma"], r["channel"], r["request_id"], r["spelled"]) not in requests:
            bad.append(f"dma: dma_requests にない行 {r['family']} {r['spelled']}")
        if r["remap"] not in ("", "selectable", "default", "remap"):
            bad.append(f"dma: {r['family']} {r['request']} の remap {r['remap']!r}")
        if not r["peripheral"]:
            bad.append(f"dma: {r['family']} {r['request']} の peripheral が空")
    # timers（索引）⊆ timers（証拠）
    timers = {(r["family"], r["timer"]) for r in t["timers"]}
    for r in t["index:timers"]:
        if (r["family"], r["timer"]) not in timers:
            bad.append(f"timers(index): timers にない {r['family']} {r['timer']}")
    # parts ⊆ products
    products = {r["part_number"] for r in t["products"]}
    if {r["part_number"] for r in t["index:parts"]} != products:
        bad.append("parts: 型番の集合が products と違う")
    # **pinout は pins の (pad, lead) を全部持っている。** viewer はこれを当てにして
    # `evidence/pins.csv` を読むのをやめた（3.1MB 減った。worklist G9）ので、
    # 「pin 番号は pins にしかない」に戻ったら気付けるようにしておく。
    leads = {(r["part_number"], r["pad"], r["pin"]) for r in t["pins"]}
    in_index = {(r["part_number"], r["pad"], r["pin"]) for r in t["index:pinout"] if r["pin"]}
    if leads - in_index:
        missing = sorted(leads - in_index)
        bad.append(f"pinout: pins にある (型番, pad, lead) が索引に無い "
                   f"{len(missing)} 件（例 {missing[:3]}）——viewer は索引だけを読む")
    # conflicts は「confidence が conflict の行」を集めたものなので、数が合うこと。
    # **索引が古いと食い違いを見落とす**——増えたのに索引に無いのがいちばん困る。
    marked = sum(1 for name in paths.SOURCE_TABLES
                 for r in t[name]
                 for c, v in r.items()
                 if c and "confidence" in c and (v or "").strip() == "conflict")
    if len(t["index:conflicts"]) != marked:
        bad.append(f"conflicts: 索引が {len(t['index:conflicts'])} 行だが、"
                   f"証拠に conflict は {marked} 行——pipeline/build/build_conflicts.py を回し直す")
    for r in t["index:conflicts"]:
        if r["table"] not in paths.SOURCE_TABLES:
            bad.append(f"conflicts: 知らない表 {r['table']!r}")
        elif r["field"] and (missing := [c for c in r["field"].split(";")
                                         if c not in (t[r["table"]][0] if t[r["table"]] else {})]):
            bad.append(f"conflicts: {r['table']} に列 {missing} が無い")
    # capabilities ⊆ product_attributes。値は綴りのまま写すので値まで戻して見る。
    # **`count` は資料が素の整数を書いたときだけ**入る（読みを足していないこと）。
    attributes = {(r["part_number"], r["attribute"], r["value"].strip()) for r in t["product_attributes"]}
    for r in t["index:capabilities"]:
        if (r["part_number"], r["attribute"], r["value"]) not in attributes:
            bad.append(f"capabilities: product_attributes にない行 "
                       f"{r['part_number']} {r['attribute']}={r['value']!r}")
        if not r["capability"]:
            bad.append(f"capabilities: {r['part_number']} {r['attribute']} の capability が空")
        if r["stated"] not in ("count", "marker", "text"):
            bad.append(f"capabilities: {r['part_number']} {r['attribute']} の stated {r['stated']!r}")
        if (r["stated"] == "count") != bool(r["count"]):
            bad.append(f"capabilities: {r['part_number']} {r['attribute']} の count と stated が食い違う")
        if r["count"] and r["count"] != r["value"]:
            bad.append(f"capabilities: {r['part_number']} {r['attribute']} の count が値そのままでない")

    # debug_wiring: series ごと高々1行・padがpinoutの正規化roleに実在すること。
    series_family = {r["series"]: r["family"] for r in t["series"]}
    swd_pads: dict[tuple[str, str], set[str]] = {}
    for r in t["index:pinout"]:
        if r["role"] in ("SWDIO", "SWCLK"):
            swd_pads.setdefault((r["series"], r["role"]), set()).add(r["pad"])
    wiring: dict[str, dict] = {}
    for r in t["debug_wiring"]:
        who = f"debug_wiring: {r['series']}"
        if r["series"] in wiring:
            bad.append(f"{who} が2行ある")
        wiring[r["series"]] = r
        if r["series"] not in series_family:
            bad.append(f"{who} が series.csv に無い")
        if r["dual_support"] not in ("", "yes"):
            bad.append(f"{who} の dual_support {r['dual_support']!r}")
        if not r["swdio_pad"] or r["swdio_pad"] not in swd_pads.get((r["series"], "SWDIO"), set()):
            bad.append(f"{who} の swdio_pad {r['swdio_pad']!r} が pinout に無い")
        # swclk_padがpinoutに無いのは資料間の齟齬（V002/V004で実在）で、証拠は
        # manualの綴りのまま持つ。裁定はdebug_interfaces側（採らずに異議を記録）。

    # option_bytes: family ごとの最小 address が register_blocks の OB base と
    # 一致すること（RM の選択字表 vs EVT ヘッダの相互検査）・offset は base からの
    # 距離・補数 byte は常に value byte の隣（+1）。
    families = {r["family"] for r in t["families"]}
    ob_base = {r["family"]: int(r["base_address"], 16) for r in t["register_blocks"]
               if r["block"] == "OB"}
    ob_by_family: dict[str, list[dict]] = {}
    for r in t["option_bytes"]:
        ob_by_family.setdefault(r["family"], []).append(r)
        if r["family"] not in families:
            bad.append(f"option_bytes: {r['family']} が families.csv に無い")
    for family, rows in sorted(ob_by_family.items()):
        base = min(int(r["address"], 16) for r in rows)
        if family not in ob_base:
            bad.append(f"option_bytes: {family} の OB block が register_blocks に無い")
        elif base != ob_base[family]:
            bad.append(f"option_bytes: {family} の base 0x{base:08X} が "
                       f"register_blocks の 0x{ob_base[family]:08X} と違う")
        seen_addr: set[int] = set()
        for r in rows:
            addr = int(r["address"], 16)
            if addr in seen_addr:
                bad.append(f"option_bytes: {family} 0x{addr:08X} が2行ある")
            seen_addr.add(addr)
            if int(r["offset"], 16) != addr - base:
                bad.append(f"option_bytes: {family} 0x{addr:08X} の offset "
                           f"{r['offset']} が base からの距離でない")
            if (r["complement_address"]
                    and int(r["complement_address"], 16) != addr + 1):
                bad.append(f"option_bytes: {family} 0x{addr:08X} の補数が隣でない")

    # esig: **全 family に FLACAP と UNIID1..3 の4行**（R-35）。番地は hex、FLACAP は KiB、
    # UID の3語は FLACAP の後ろに 4 byte ずつ並ぶ（どの RM もそう書く。崩れたら表の読み違い）。
    esig: dict[str, dict[str, dict]] = collections.defaultdict(dict)
    for r in t["esig"]:
        if r["family"] not in families:
            bad.append(f"esig: {r['family']} が families.csv に無い")
        if r["register"] in esig[r["family"]]:
            bad.append(f"esig: {r['family']} {r['register']} が2行ある")
        esig[r["family"]][r["register"]] = r
        if not re.fullmatch(r"0x[0-9a-f]{8}", r["address"]):
            bad.append(f"esig: {r['family']} {r['register']} の番地 {r['address']!r} が hex でない")
    for family in sorted(families):
        got = esig.get(family, {})
        if set(got) != {"FLACAP", "UNIID1", "UNIID2", "UNIID3"}:
            bad.append(f"esig: {family} の行が FLACAP/UNIID1..3 でない（{sorted(got)}）")
            continue
        if got["FLACAP"]["unit"] != "KiB" or got["FLACAP"]["width_bits"] != "16":
            bad.append(f"esig: {family} の FLACAP が 16 bit・KiB でない")
        base = int(got["UNIID1"]["address"], 16)
        if [int(got[f"UNIID{i}"]["address"], 16) - base for i in (1, 2, 3)] != [0, 4, 8]:
            bad.append(f"esig: {family} の UNIID1..3 が 4 byte ずつ並んでいない")
    # device_id_addresses: **全familyに1行**（gap familyの読み出し番地こそR-28の
    # 依頼内容）・memory_mapがCHIPID行を持つfamilyとは番地一致（EVTの別ファイル
    # どうしの相互検査）。
    id_addr_of: dict[str, str] = {}
    for r in t["device_id_addresses"]:
        if r["family"] in id_addr_of:
            bad.append(f"device_id_addresses: {r['family']} が2行ある")
        id_addr_of[r["family"]] = r["address"]
    for family in families - set(id_addr_of):
        bad.append(f"device_id_addresses: {family} の行が無い")
    for family in set(id_addr_of) - families:
        bad.append(f"device_id_addresses: {family} が families.csv に無い")
    chipid_map = {r["family"]: r["base_address"] for r in t["memory_map"]
                  if r["region"] == "CHIPID"}
    for family, addr in chipid_map.items():
        if family in id_addr_of and int(id_addr_of[family], 16) != int(addr, 16):
            bad.append(f"device_id_addresses: {family} {id_addr_of[family]} が "
                       f"memory_map の CHIPID {addr} と違う")

    # device_ids: 型番が products にあること・id_addr がその family の番地である
    # こと・device_id の形・dont_care の語彙。
    product_family = {r["part_number"]: r["family"] for r in t["products"]}
    for r in t["device_ids"]:
        who = f"device_ids: {r['part_number']}"
        family = product_family.get(r["part_number"])
        if family is None:
            bad.append(f"{who} が products.csv に無い")
        elif int(r["id_addr"], 16) != int(id_addr_of.get(family, "0"), 16):
            bad.append(f"{who} の id_addr {r['id_addr']} が "
                       f"device_id_addresses（{family}）と違う")
        if not re.fullmatch(r"0x[0-9A-Fa-f]{8}", r["device_id"]):
            bad.append(f"{who} の device_id {r['device_id']!r} が32bit hexでない")
        if r["dont_care_bits"] != "[7:4]":
            bad.append(f"{who} の dont_care_bits {r['dont_care_bits']!r}")
        if r["id_source"] not in ("", "memory", "attach"):
            bad.append(f"{who} の id_source {r['id_source']!r}")

    # option_byte_fields: family は option_bytes にもあること・(byte,bits) が
    # family 内で一意・どの family にも RDPR の行があること。
    field_keys: dict[str, set[tuple]] = {}
    for r in t["option_byte_fields"]:
        if r["family"] not in ob_by_family:
            bad.append(f"option_byte_fields: {r['family']} が option_bytes に無い")
        key = (r["byte"], r["bits"])
        if key in field_keys.setdefault(r["family"], set()):
            bad.append(f"option_byte_fields: {r['family']} {key} が2行ある")
        field_keys[r["family"]].add(key)
    for family in ob_by_family:
        if not any(b == "RDPR" for b, _ in field_keys.get(family, set())):
            bad.append(f"option_byte_fields: {family} に RDPR の行が無い")

    # debug_interfaces: series ごと1行・features の debug 節見出しに戻せること・
    # debug_if が2つの証拠（見出しの綴り＋manualの配線）から再導出できること・
    # pads は pinout の正規化 role（SWDIO/SWCLK）の写しそのものであること。
    heads = {}
    for r in t["features"]:
        for s in r["series"].split(";"):
            heads[(s, r["section"])] = r
    if {r["series"] for r in t["index:debug_interfaces"]} != set(series_family):
        bad.append("debug_interfaces: series の集合が index/series と違う")
    for r in t["index:debug_interfaces"]:
        who = f"debug_interfaces: {r['series']}"
        if series_family.get(r["series"]) != r["family"]:
            bad.append(f"{who} の family {r['family']!r} が series.csv と違う")
        if r["debug_if"] not in ("swio", "rvswd", "both"):
            bad.append(f"{who} の debug_if {r['debug_if']!r}")
        src = heads.get((r["series"], r["section"]))
        if src is None:
            bad.append(f"{who} を features の節見出しに戻せない（{r['section']}）")
        else:
            if r["wording"] != src["feature"]:
                bad.append(f"{who} の wording {r['wording']!r} が features の綴りと違う")
            text = src["feature"] + src["feature_zh"]
            heading = ("swio" if re.search(r"1-wire|single-wire|单线", text, re.IGNORECASE)
                       else "rvswd" if re.search(r"2-wire|2线|两线|二线", text) else "")
            w = wiring.get(r["series"])
            if w and w["swclk_pad"] and w["swclk_pad"] not in swd_pads.get(
                    (r["series"], "SWCLK"), set()):
                w = None          # manualのSWCLKをpin表が裏付けない→見出し側を採る
            if w:
                derived = ("both" if w["dual_support"] == "yes"
                           else "swio" if not w["swclk_pad"] else "rvswd")
            else:
                derived = heading
            if r["debug_if"] != derived:
                bad.append(f"{who} の debug_if {r['debug_if']!r} が証拠からの導出"
                           f"（{derived!r}）と違う")
        for column, role in (("swdio_pads", "SWDIO"), ("swclk_pads", "SWCLK")):
            have = set(r[column].split(";")) - {""}
            if have != swd_pads.get((r["series"], role), set()):
                bad.append(f"{who} の {column} が pinout の {role} と違う")

    # manifest: index/ の全ファイルと sha256 が一致
    import hashlib  # noqa: PLC0415
    listed = {}
    with (paths.INDEX / "manifest.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            listed[r["path"]] = r["sha256"]
    # build_index.manifest_files と同じ範囲（index/ の CSV）。build_index は pdf 系を import
    # するので、標準ライブラリだけで動くこの検査は同じ条件を自分で書く。
    actual = {p.relative_to(paths.INDEX).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in paths.INDEX.rglob("*")
              if p.is_file() and p.suffix == ".csv"
              and p.name != "manifest.csv"}
    if listed != actual:
        changed = sorted(set(listed) ^ set(actual)) or sorted(k for k in listed if listed[k] != actual.get(k))
        bad.append(f"manifest: index/ の内容と一致しない（{len(changed)} ファイル。例 {changed[:3]}）"
                   "——pipeline/build/build_index.py を回し直す")
    return bad


# `index/columns.csv` の `format` の語彙。値を検査できるものは実データで確かめる。
COLUMN_FORMATS = re.compile(
    r"^(text|name|integer|decimal|hex|bits|reg-bits|list\(;\)|list\(,\)|list\(\|\)|url|path|enum\(.+\))$")
# 綴りではなく値を持つ列（`spelling` が空）。書式で決まるものと、書式が text/name でも値のもの。
SPELLING_FREE = {"integer", "decimal", "hex", "bits", "reg-bits", "url", "path"}
VALUE_COLUMNS = {"min", "typ", "max", "layout", "temp_range_c", "reset", "sha256", "program_word",
                 "complementary"}
FORMAT_CHECKS = {
    "integer": re.compile(r"^-?\d+$"),
    "hex": re.compile(r"^0x[0-9a-fA-F]+$"),
}


def column_dictionary() -> list[str]:
    """`index/columns.csv` が公開面の全列をちょうど1行ずつ説明し、その説明が実データと合うこと。

    列の意味は README の文章にもあるが、consumer が機械で読める形はこれだけ。**説明は人が書く**
    ので、書いたとおりかを値で確かめる——`enum(a|b)` なら値の集合がそれに収まる、`integer`/`hex` なら
    全部その形、`empty` が `never empty` なら空欄が無い。データが変わって説明が古くなればここで落ちる。
    列を足したら行も足す（足さないと落ちる）。
    """
    path = paths.INDEX / "columns.csv"
    if not path.exists():
        return ["公開面: index/columns.csv が無い"]
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["table", "column", "meaning", "format", "empty", "spelling", "role"]:
            return [f"columns.csv: ヘッダが違う（{reader.fieldnames}）"]
        described = list(reader)
    bad = []
    actual: dict[str, list[str]] = {}
    for p in sorted(paths.INDEX.glob("*.csv")):
        if p.stem == "columns":
            continue
        with p.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            actual[p.stem] = [list(reader.fieldnames or []), list(reader)]
    roles = {(r["table"], r["column"]): r["role"] for r in described}
    for name, (header, _) in actual.items():
        kinds = [roles.get((name, c)) for c in header]
        if "provenance" in kinds and "data" in kinds[kinds.index("provenance"):]:
            bad.append(f"columns.csv: {name} の provenance の列のあとにデータの列がある（出所の列は右端に置く）")
    seen = collections.Counter((r["table"], r["column"]) for r in described)
    want = {(name, c) for name, (header, _) in actual.items() for c in header}
    if dup := sorted(k for k, n in seen.items() if n > 1):
        bad.append(f"columns.csv: 同じ列が2回ある: {dup[:5]}")
    if missing := sorted(want - set(seen)):
        bad.append(f"columns.csv: 説明の無い列 {len(missing)}: {missing[:8]}")
    if extra := sorted(set(seen) - want):
        bad.append(f"columns.csv: 表に無い列 {len(extra)}: {extra[:8]}")
    cjk = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")  # 公開する表に日本語・中国語を入れない
    for r in described:
        where = f"columns.csv: {r['table']}.{r['column']}"
        if any(cjk.search(v) for v in r.values()):
            bad.append(f"{where} にCJKがある（公開面は英語）")
        if not r["meaning"].strip() or not r["empty"].strip():
            bad.append(f"{where} の meaning か empty が空")
        # `spelling`: 綴りを誰が決めるか（2026-10-01、core の相談）。`fixed` はこの repository が
        # 決める鍵・識別子・語彙で、既存の綴りを変えるのは壊す変更（commit の説明に書く）。`as-printed` は資料・EVT の
        # 綴りのままで、資料の改版で変わりうる。`prose` は照合に使わない文。空は値の列。
        if r["spelling"] not in ("fixed", "as-printed", "prose", ""):
            bad.append(f"{where} の spelling {r['spelling']!r} が語彙に無い")
        if (r["spelling"] == "") != (r["format"] in SPELLING_FREE or r["column"] in VALUE_COLUMNS):
            bad.append(f"{where}: spelling が空なのは値の列（数・番地・印・URL・path・min/typ/max ほか）だけ")
        # `role`: data はデータの列、provenance は確度と出所の列。provenance は表の右端に並ぶ。
        if r["role"] not in ("data", "provenance"):
            bad.append(f"{where} の role {r['role']!r} が語彙に無い")
        if not COLUMN_FORMATS.match(r["format"]):
            bad.append(f"{where} の format {r['format']!r} が語彙に無い")
            continue
        if r["table"] not in actual or r["column"] not in actual[r["table"]][0]:
            continue
        values = [row[r["column"]] for row in actual[r["table"]][1]]
        present = [v for v in values if v != ""]
        if r["empty"].strip() == "never empty" and len(present) != len(values):
            bad.append(f"{where} は never empty と書いてあるが空欄が {len(values) - len(present)} 行ある")
        if r["format"].startswith("enum("):
            allowed = set(r["format"][len("enum("):-1].split("|"))
            if stray := sorted(set(present) - allowed):
                bad.append(f"{where} の値 {stray[:5]} が enum に無い")
        elif (check := FORMAT_CHECKS.get(r["format"])) and (
                wrong := sorted({v for v in present if not check.match(v)})):
            bad.append(f"{where} は {r['format']} なのに {wrong[:3]}")
    return bad


# RM が冒頭の表で定義する access の語（CH32H417RM.en p.2 ほか、どの RM も同じ）。
ACCESS_VOCABULARY = {"RO", "RZ", "WO", "WA", "WZ", "RW", "RWA", "RW1", "RW0", "RW1Z"}
# **定義に無い綴りを資料がそのまま刷っている field**（2026-10-01 に全数を原文で確かめた）。
# 証拠は資料の綴りを訂正しないので、名前と数で固定する——増えても減っても落とす。
# `0` と `O` の取り違え（`R0`=RO?、`RWO`=RW0?、`W0`=WO?）と、定義に無い `W1`。
# 両版とも同じ誤植なのが 12 件、zh だけが誤り en は定義どおりなのが 4 件
# （H417 `VIO18_SR`/`RMVF`、V205 `FWAKE_FLAG` は `rm_access_confidence=conflict`）。
KNOWN_ACCESS_MISPRINTS = {
    ("CH32H417", "PWR_CSR", "VIO18_SR"): "R0",
    ("CH32H417", "RCC_RSTSCKR", "RMVF"): "W0",
    # 2026-11-17 に RM の `R32_` 付きの register 名を照合できるようにして見えた（zh p.362・p.834）。
    ("CH32H417", "I3C_CFGR", "CFLUSH"): "W0",
    ("CH32H417", "I3C_CFGR", "TSFSET"): "W0",
    **{("CH32H417", "LTDC_CDSR", f): "R0" for f in ("VDES", "HDES", "HSYNCS")},
    ("CH32L103", "FLASH_STATR", "FWAKE_FLAG"): "RWO",  # 説明は「写0清零」＝RW0
    **{("CH32L103", "LPTIM_ICR", f): "W1"
       for f in ("CMPMCF", "ARRMCF", "EXTTRIGCF", "CMPOKCF", "ARROKCF", "UPCF", "DOWNCF")},
    ("CH32V003", "SPI_HSCR", "HSRXEN"): "W0",
    ("CH32V003", "SPI_STATR", "OVR"): "RWO",
    ("CH32V006", "CMP_KEY", "CMP_KEY"): "W0",  # 鍵＝書き込み専用（WO）
    ("CH32V006", "POLL_KEY", "POLL_KEY"): "W0",
    ("CH32V103", "SPI_STATR", "OVR"): "RWO",
    ("CH32V205", "FLASH_STATR", "FWAKE_FLAG"): "RWO",  # en は RW0
}


def access_vocabulary(t: dict) -> list[str]:
    """`register_fields.rm_access` が RM の定義する語か、名前で固定した誤植か。

    access は RM 自身が語彙を定義しているので、定義に無い綴りは誤植と言える（bit の位置と違い、
    資料どうしを比べなくても分かる）。新しい誤植は台帳に足すまで落ち、資料が直ったら台帳から外す。
    `rm_access_confidence` は en 版と照合した結果で、conflict なら basis に en の綴りがある。
    """
    bad = []
    seen = {}
    for r in t["register_fields"]:
        access = r["rm_access"]
        if not access or access in ACCESS_VOCABULARY:
            continue
        key = (r["family"], r["register"], r["field"])
        seen[key] = access
        if KNOWN_ACCESS_MISPRINTS.get(key) != access:
            bad.append(f"register_fields: {'/'.join(key)} の access {access!r} は RM の語彙に無い"
                       "——原文で確かめて KNOWN_ACCESS_MISPRINTS に足すか、抽出を直す")
    for key in sorted(set(KNOWN_ACCESS_MISPRINTS) - set(seen)):
        bad.append(f"register_fields: {'/'.join(key)} の誤植が消えた——資料が直ったなら"
                   " KNOWN_ACCESS_MISPRINTS から外す")
    for r in t["register_fields"]:
        if r["rm_access_confidence"] == "conflict" and "+!" not in r["rm_access_basis"]:
            bad.append(f"register_fields: {r['family']}/{r['register']}/{r['field']} は access が"
                       " conflict なのに basis に en の綴りが無い")
        if bool(r["rm_access"]) != bool(r["rm_access_confidence"]):
            bad.append(f"register_fields: {r['family']}/{r['register']}/{r['field']} の access と"
                       " その確度の片方だけが埋まっている")
    return bad


def basis_syntax(t: dict, documents: set[str]) -> list[str]:
    """全表の `basis` 列（`*_basis` も）が文法どおりであること（pipeline/common/basis_grammar.py）。

    文法は公開面の約束。`!` の項は食い違う列を `(列=値)` で名指し、文書は `[kind:]<文書>[:言語][(p.N)]`
    で書く（mirror の PDF のそのページに対応する）。知らない kind や目録に無い文書も落とす。
    """
    import basis_grammar  # noqa: PLC0415
    bad = []
    for name, rows in t.items():
        for r in rows:
            for column, value in r.items():
                if column and (column == "basis" or column.endswith("_basis")) and value:
                    for problem in basis_grammar.problems(value, documents):
                        bad.append(f"{name}.{column}: {problem}")
    return bad[:20] + ([f"…ほか {len(bad) - 20} 件"] if len(bad) > 20 else [])


def published_surface(tables: Path | None) -> list[str]:
    """index/ が公開面の全部であること（docs/public-surface.ja.md）。

    - そのまま公開する目録・証拠の表（`paths.PUBLISHED`）は index/ に在り、catalog/・evidence/ に
      同じ名前の表が残っていない（公開面の表は1つだけ）
    - index/ に在る CSV は、索引の表か公開する表のどちらか。名前の無いファイルは公開面に紛れない
    """
    bad = []
    for name in paths.PUBLISHED:
        if not paths.index(name).exists():
            bad.append(f"公開面: index/{name}.csv が無い——その表の生成器を回す")
        for stale in (paths.CATALOG / f"{name}.csv", paths.EVIDENCE / f"{name}.csv"):
            if stale.exists():
                bad.append(f"公開面: {stale.relative_to(paths.REPO)} が残っている——表は index/ にだけ置く")
    known = set(paths.INDEX_TABLES) | set(paths.PUBLISHED) | {"manifest", "columns"}
    for p in sorted(paths.INDEX.glob("*.csv")):
        if p.stem not in known:
            bad.append(f"公開面: index/{p.name} は索引の表でも公開する表でもない（paths.py に無い）")
    bad += column_dictionary()
    stray = sorted(p.name for p in paths.INDEX.iterdir()
                   if p.is_file() and p.suffix not in (".csv", ".md"))
    if stray:
        bad.append(f"公開面: index/ に CSV と README 以外のファイルがある {stray}——版の番号はデータに持たない")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tables", type=Path, default=None,
                    help="catalog/evidence の表を読むディレクトリ（試験用の上書き）")
    args = ap.parse_args()
    # 目録と証拠は名前で、索引は `index:` を付けて持つ（`registers`・`timers` が
    # 証拠と索引の両方にあるので）。
    t = {name: load(args.tables, name)
         for name in paths.SOURCE_TABLES}
    for name in paths.INDEX_TABLES:
        t[f"index:{name}"] = load_index(name)
    if len(t) != len(paths.SOURCE_TABLES) + len(paths.INDEX_TABLES):
        raise SystemExit("paths.py の表の名前が重複している")

    families = {r["family"] for r in t["families"]}
    series = {r["series"] for r in t["series"]}
    products = {r["part_number"] for r in t["products"]}
    packages = {r["package"] for r in t["packages"]}
    cores = {r["core"] for r in t["cores"]}
    documents = {r["document"] for r in t["documents"]}
    pin_pads = {(r["part_number"], r["pad"]) for r in t["pins"]}

    bad: list[str] = []

    def check(table: str, row_key: str, value: str, target: set, target_name: str,
              split: str | None = None) -> None:
        values = [v.strip() for v in value.split(split)] if split else [value]
        for v in values:
            if v and v not in target:
                bad.append(f"{table}: {row_key} の {v!r} が {target_name} にない")

    for r in t["series"]:
        check("series", r["series"], r["family"], families, "families")
        check("series", r["series"], r["datasheets"], documents, "documents", ";")
        check("series", r["series"], r["core"], cores, "cores", " + ")
    for r in t["products"]:
        check("products", r["part_number"], r["family"], families, "families")
        check("products", r["part_number"], r["series"], series, "series")
        check("products", r["part_number"], r["package"], packages, "packages")
        check("products", r["part_number"], r["datasheet"], documents, "documents")
    for r in t["packages"]:
        check("packages", r["package"], r["families"], families, "families", ";")
    for r in t["families"]:
        for column in ("datasheets", "reference_manuals", "evt"):
            check("families", r["family"], r[column], documents, "documents", ";")
        # family の定義: WCH の EVT パッケージの単位で、名前は `<family>EVT.ZIP` から取る。
        if r["evt"] != f"{r['family']}EVT.ZIP":
            bad.append(f"families: {r['family']} の evt が {r['family']}EVT.ZIP でない（{r['evt']!r}）"
                       "——family は EVT パッケージの名前から取る")
        for token in r["cores"].split(";"):
            check("families", r["family"], token, cores, "cores", " + ")
    for r in t["cores"]:
        check("cores", r["core"], r["manual"], documents, "documents")

    # toolchains は上流（MounRiver）が「いま最新」と言っている配布物の一覧で、
    # 毎週 build_toolchains.py が取り直す（結合先を持たない目録なので、見るのは形）。
    # 語彙・重複・日付・URL の宛先まで。実体があるかは生成時に配信側を HEAD して見る。
    toolchain_files: set[str] = set()
    for r in t["toolchains"]:
        if r["kind"] not in TOOLCHAIN_KINDS:
            bad.append(f"toolchains: {r['file']} の kind {r['kind']!r} が語彙にない")
        if r["os"] not in TOOLCHAIN_OSES:
            bad.append(f"toolchains: {r['file']} の os {r['os']!r} が語彙にない")
        if r["arch"] not in TOOLCHAIN_ARCHES:
            bad.append(f"toolchains: {r['file']} の arch {r['arch']!r} が語彙にない")
        if not r["file"] or not r["version"]:
            bad.append(f"toolchains: file か version が空: {r!r}")
        if r["file"] in toolchain_files:
            bad.append(f"toolchains: {r['file']} が重複している")
        toolchain_files.add(r["file"])
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["released"]):
            bad.append(f"toolchains: {r['file']} の released {r['released']!r}")
        # サイズは配信側の HEAD で埋まる。空でよいのは配信側が Content-Length を
        # 言わなかった行（basis がそう名乗る）と、配信側を見ていない行だけ。
        sized = r["confidence"] == "confirmed" and "head(no size)" not in r["basis"]
        if not re.fullmatch(r"[1-9]\d*", r["size_bytes"]) and (sized or r["size_bytes"]):
            bad.append(f"toolchains: {r['file']} の size_bytes {r['size_bytes']!r}")
        if not (r["download_api"].startswith(TOOLCHAIN_API) and "resourceId=" in r["download_api"]):
            bad.append(f"toolchains: {r['file']} の download_api {r['download_api'][:60]!r}")
        if r["confidence"] not in ("confirmed", "reference", "conflict"):
            bad.append(f"toolchains: {r['file']} の confidence {r['confidence']!r}")
    kinds = collections.Counter(r["kind"] for r in t["toolchains"])
    # 上流の仕様変更は「空の表」として現れる。**使う側が当てにする形**を数で固定する。
    if kinds["toolchain"] < 1 or kinds["ide"] < 3:
        bad.append(f"toolchains: 行が足りない（上流の取得が壊れた？）: {dict(kinds)}")
    # 実測した不良の版は、配布物の表にある device と mcu のもの。target は目録の型番。
    devices = {(r["device"], r["mcu"]) for r in t["link_firmware"]}
    for r in t["link_firmware_issues"]:
        if (r["device"], r["mcu"]) not in devices:
            bad.append(f"link_firmware_issues: {r['device']}/{r['mcu']} が link_firmware に無い")
        check("link_firmware_issues", r["version"], r["target"], products, "products")
        if not re.fullmatch(r"measured:\d{4}-\d{2}-\d{2}\(.+\)", r["basis"]):
            bad.append(f"link_firmware_issues: {r['device']} {r['version']} の basis が measured:<日付>(<記録>) でない")
    for r in t["errata"]:
        check("errata", r["id"], r["series"], series, "series", ";")
    for r in t["evt_examples"]:
        check("evt_examples", r["example"], r["family"], families, "families")
    for r in t["operating_conditions"]:
        check("operating_conditions", r["symbol"], r["series"], series, "series", ";")
    for r in t["absolute_maximum_ratings"]:
        check("absolute_maximum_ratings", r["symbol"], r["series"], series, "series", ";")
        check("absolute_maximum_ratings", r["symbol"], r["datasheet"], documents, "documents")
    for name in ("pins", "pin_functions"):
        for r in t[name]:
            check(name, r["part_number"], r["part_number"], products, "products")
            check(name, r["part_number"], r["datasheet"], documents, "documents")
    for r in t["pin_functions"]:
        if (r["part_number"], r["pad"]) not in pin_pads:
            bad.append(f"pin_functions: {r['part_number']} の pad {r['pad']!r} が pins にない")
    # `route=alias` は「pad 名に資料が括弧で添えた GPIO 名」（CH32M007 の `LO1 (PA0)`）。
    # signal は GPIO 名、pad は GPIO 名でない、pad ごとに1つ——それ以外の形で
    # 出たら抽出の読み違い。
    alias_of: dict[tuple[str, str], set[str]] = {}
    for r in t["pin_functions"]:
        if r["route"] != "alias":
            continue
        if not GPIO_NAME.match(r["signal"]) or GPIO_NAME.match(r["pad"]):
            bad.append(f"pin_functions: alias 行の形が違う {r['part_number']} "
                       f"{r['pad']!r} -> {r['signal']!r}（GPIO 名の別名だけを許す）")
        alias_of.setdefault((r["part_number"], r["pad"]), set()).add(r["signal"])
    for key, names in alias_of.items():
        if len(names) > 1:
            bad.append(f"pin_functions: {key} に alias が複数 {sorted(names)}")
    # **1本の足に2つの pad が出る行**（内部で短絡された IO ペア、共用の電源
    # 節点）。番号が一致していることが「同じ足」そのもので、内部接続を別の列で
    # 持たない代わりに、その形が壊れていないことをここで見る。
    # 表のヘッダと生成器の列定義。中身の鮮度は見られないが、列のずれは分かる。
    bad += column_drift(t)
    bad += published_surface(args.tables)
    bad += basis_syntax(t, {r["document"] for r in t["documents"]})
    bad += access_vocabulary(t)
    # 生成器が --full の順序に載っているか。載らない生成器は原本が動いても走らない。
    bad += regeneration_coverage()
    bad += out_option(t)
    bad += conflict_keys(t)
    bad += shared_leads(t)
    bad += ordered_values(t)
    bad += timer_channels(t)
    bad += workflow_ledger()
    # 封装の公称 lead 数と番号の連番。pin 表とは別の出所で読みを測る。
    bad += pin_numbering(t)

    for r in t["product_attributes"]:
        check("product_attributes", r["attribute"], r["part_number"], products, "products")

    # 索引 pinout は pins × pin_functions を語彙で言い換えたもので、**新しい事実は
    # 足さない**。行が pin_functions に戻せること（route だけは RM 格子の値を採る
    # 行があり、その場合 basis に `!rm-remap-grid(route=その値)` があること）、lead が
    # pins にあること、覆えなかった数が増えていないことを見る。
    lead_of = {(r["part_number"], r["pad"], r["pin"]) for r in t["pins"]}
    grid_route = {}
    for r in t["pin_functions"]:
        m = build_index_grid(r["basis"])
        if m:
            grid_route[(r["part_number"], r["pad"], r["signal"], r["route"])] = m
    verbatim = {(r["part_number"], r["pad"], r["route"], r["signal"])
                for r in t["pin_functions"]}
    invented = []
    for r in t["index:pinout"]:
        check("pinout", r["part_number"], r["part_number"], products, "products")
        check("pinout", r["part_number"], r["series"], series, "series")
        if (r["part_number"], r["pad"], r["pin"]) not in lead_of:
            bad.append(f"pinout: {r['part_number']} の lead {r['pin']} pad {r['pad']!r} が pins にない")
        if not r["signal"]:
            continue
        key = (r["part_number"], r["pad"], r["route"], r["signal"])
        if key in verbatim:
            continue
        stated = [k for k in verbatim if k[:2] == key[:2] and k[3] == key[3]]
        # 格子が値を2つ以上に置くと `route=remap-2;remap-3` で、索引はその1つずつを1行にする。
        if not any(r["route"] in (grid_route.get((k[0], k[1], k[3], k[2])) or "").split(";")
                   for k in stated):
            invented.append(key)
    if invented:
        bad.append(f"pinout: pin_functions にない行が {len(invented)} 件ある"
                   f"（索引は言い換えるだけで足さない）: {sorted(invented)[:3]}")
    bad += pin_role_coverage(t)
    # 語彙で読めても selector まで辿れない `remap-N` 行が残る。別の数として持つ。
    bad += remap_selector_coverage(t)
    # 経路の pad と signal が、その series の pin 表にあること（別の表を読んでいない）。
    bad += routes_backed_by_pins(t)
    # 有効化ビットで pad が動く行（F-61）。条件の形と、pin 表が裏付けること。
    bad += pin_conditions_sane(t)
    # 製品表の USB の種類と pin 表の端子（別々の表の突き合わせ）。
    bad += usb_controllers_have_pins(t["index:capabilities"], t["index:pinout"])
    bad += figures_sane(t)
    # 格子と pin 表が同じ pad に別の値を与える食い違い（F-73）。
    bad += remap_conflicts(t)
    # 2つの資料が言っていれば confirmed（F-75）。
    bad += remap_confidence(t)
    # bits が空でないことと、conflict が異論を書いていること（F-76）。
    bad += remap_field_conflicts(t)

    # register_*: EVT header から機械的に集めたレジスタマップ（R-20 の機械収集ぶん）。
    # blocks の型は layouts にあること、registers/fields の (family, 型) も layouts に
    # あること、bits/mask/kind の書式、layout key が (family, 型) で一意であること。
    layouts = {(r["family"], r["type"]): r["layout"] for r in t["index:register_layouts"]}
    if len(layouts) != len(t["index:register_layouts"]):
        bad.append("register_layouts: (family, type) が重複している")
    for r in t["index:register_layouts"]:
        check("register_layouts", r["type"], r["family"], families, "families")
    for r in t["register_blocks"]:
        check("register_blocks", r["block"], r["family"], families, "families")
        # 型の構造体が header に無い block（V407/X315 の `USBHSH`——別 header の型）は
        # layout が空。base address は事実なので行は残す。
        if r["layout"] and (r["family"], r["type"]) not in layouts:
            bad.append(f"register_blocks: {r['family']} {r['block']} の型 {r['type']} が register_layouts にない")
        elif r["layout"] and r["layout"] != layouts[(r["family"], r["type"])]:
            bad.append(f"register_blocks: {r['family']} {r['block']} の layout が register_layouts と違う")
        if not re.fullmatch(r"0x[0-9a-f]{8}", r["base_address"]):
            bad.append(f"register_blocks: {r['family']} {r['block']} の base_address {r['base_address']!r}")
    for r in t["registers"]:
        if (r["family"], r["type"]) not in layouts:
            bad.append(f"registers: {r['family']} {r['type']}.{r['register']} の型が register_layouts にない")
        if not re.fullmatch(r"0x[0-9a-f]+", r["offset"]) or r["width_bits"] not in ("8", "16", "32", "64"):
            bad.append(f"registers: {r['family']} {r['type']}.{r['register']} の offset/width {r['offset']!r}/{r['width_bits']!r}")
    for r in t["register_fields"]:
        check("register_fields", r["register"], r["family"], families, "families")
        if r["kind"] not in ("field", "value"):
            bad.append(f"register_fields: {r['family']} {r['register']}.{r['field']} の kind {r['kind']!r}")
        if r["bits"] and not re.fullmatch(r"\d+(?::\d+)?", r["bits"]):
            bad.append(f"register_fields: {r['family']} {r['register']}.{r['field']} の bits {r['bits']!r}")
        if not re.fullmatch(r"0x[0-9a-f]+", r["mask"]):
            bad.append(f"register_fields: {r['family']} {r['register']}.{r['field']} の mask {r['mask']!r}")
        if r["kind"] == "field" and not r["bits"] and r["mask"] != "0x0":
            # 連続しない mask の field（bits が空）は許すが数は見える形にしておく
            pass
        if r["member"] and (r["family"], r["member"].split(".")[0]) not in layouts:
            bad.append(f"register_fields: {r['family']} {r['register']} の member {r['member']} の"
                       "構造体が register_layouts にない")

    # dma_requests: 格子（dma+channel）か DMAMUX（request_id）のどちらか一方を持つこと。
    # variant は evt_variants の macro（`|` 区切り）にあること。remap の値。
    macros = {r["macro"] for r in t["evt_variants"]} if t.get("evt_variants") else set()
    # (DMA, channel) は EVT header に `DMAx_ChannelN` のブロックが実在すること。CH32V407 の
    # DMA1 ch8〜13 が DMA2 として載っていた（header の DMA2 は ch11 まで。2026-10-27）。
    dma_channels = {(r["family"], r["block"]) for r in t["register_blocks"]
                    if re.fullmatch(r"DMA\d_Channel\d+", r["block"])}
    dma_families = {f for f, _ in dma_channels}
    for r in t["dma_requests"]:
        if (r["family"] in dma_families and r["dma"] and r["channel"].isdigit()
                and (r["family"], f"{r['dma']}_Channel{r['channel']}") not in dma_channels):
            bad.append(f"dma_requests: {r['family']} {r['request']} の {r['dma']} ch{r['channel']} が "
                       "register_blocks に無い（header にそのチャネルが無い）")
    for r in t["dma_requests"]:
        check("dma_requests", r["request"], r["family"], families, "families")
        has_channel = bool(r["dma"]) and r["channel"].isdigit()
        has_mux = r["request_id"].isdigit()
        if has_channel == has_mux:
            bad.append(f"dma_requests: {r['family']} {r['request']} は dma+channel か request_id の"
                       f"どちらか一方を持つこと（dma={r['dma']!r} channel={r['channel']!r} "
                       f"request_id={r['request_id']!r}）")
        if not r["request"]:
            bad.append(f"dma_requests: {r['family']} の request が空")
        for macro in filter(None, r["variant"].split("|")):
            if macros and macro not in macros:
                bad.append(f"dma_requests: {r['family']} の variant {macro!r} が evt_variants にない")

    # debug_data は family ごと1行。data1 は data0 の次の word、番地は DM の 0xE0000000 台。
    # 番地が空なのは確度も空の行だけ（どの出所も番地を言わない family）。
    for r in t["debug_data"]:
        check("debug_data", r["family"], r["family"], families, "families")
        if not r["confidence"]:
            if r["dm_data0_addr"] or r["dm_data1_addr"]:
                bad.append(f"debug_data: {r['family']} は確度が空なのに番地がある")
            continue
        for column in ("dm_data0_addr", "dm_data1_addr"):
            if not re.fullmatch(r"0xE000[0-9A-F]{4}", r[column]):
                bad.append(f"debug_data: {r['family']} の {column} {r[column]!r}")
        if (r["dm_data0_addr"] and r["dm_data1_addr"]
                and int(r["dm_data1_addr"], 16) != int(r["dm_data0_addr"], 16) + 4):
            bad.append(f"debug_data: {r['family']} の data1 が data0+4 でない")

    # flash_geometry は family ごと1行。参照と、幾何の常識的な不変量
    # （fast page は標準 page より小さい・2の冪）を見る。
    for r in t["flash_geometry"]:
        check("flash_geometry", r["family"], r["family"], families, "families")
        for column in ("page_erase_bytes", "fast_erase_bytes",
                       "fast_program_bytes", "block_erase_bytes",
                       "page_erase_bytes_dual", "block_erase_bytes_dual"):
            value = r[column]
            if value and (not value.isdigit() or int(value) & (int(value) - 1)):
                bad.append(f"flash_geometry: {r['family']} の {column}={value!r} が"
                           "2の冪でない")
        if (r["page_erase_bytes"] and r["fast_erase_bytes"]
                and int(r["fast_erase_bytes"]) >= int(r["page_erase_bytes"])):
            bad.append(f"flash_geometry: {r['family']} の fast_erase が標準 page 以上")
        # flash モードで寸法が変わる family（ch32rv 0010）。`*_dual` は切り替える bit が
        # 名指されているときだけ在り、bit=0 の値より大きい（同じなら列を分ける意味が無い）。
        dual = [c for c in ("page_erase_bytes_dual", "block_erase_bytes_dual") if r[c]]
        if bool(dual) != bool(r["flash_mode_bit"]):
            bad.append(f"flash_geometry: {r['family']} の flash_mode_bit と *_dual の有無が揃わない")
        if r["flash_mode_bit"] and not re.fullmatch(r"[A-Z0-9_]+\.[A-Z0-9_]+\[\d+\]", r["flash_mode_bit"]):
            bad.append(f"flash_geometry: {r['family']} の flash_mode_bit={r['flash_mode_bit']!r} が "
                       "`REGISTER.FIELD[bit]` でない")
        for column in dual:
            single = r[column.removesuffix("_dual")]
            if r[column].isdigit() and (not single or int(r[column]) <= int(single)):
                bad.append(f"flash_geometry: {r['family']} の {column} が bit=0 の値より大きくない")
        # 消去後の読み出し値（R-31）。RMの原文のままなので幅は正規化しないが、
        # **16進リテラルであること**と、**幅の広い順に矛盾しないこと**は見る。
        for column in ("erased_read_word", "erased_read_half",
                       "erased_read_byte_even", "erased_read_byte_odd",
                       "blank_check_word"):
            value = r[column]
            if value and not re.fullmatch(r"0x[0-9a-fA-F]+", value):
                bad.append(f"flash_geometry: {r['family']} の {column}={value!r} が"
                           "16進リテラルでない")
        # half/byte はwordがあるときだけ在りうる（RMがwordしか書かないfamilyは空）。
        for column in ("erased_read_half", "erased_read_byte_even", "erased_read_byte_odd"):
            if r[column] and not r["erased_read_word"]:
                bad.append(f"flash_geometry: {r['family']} の {column} が word 無しで在る")
        # blank判定値はwordなので8桁。RMのwordと食い違うときは、RMが8bit幅で書いた
        # family（`0xFF`）だけが許される——それ以外の食い違いは取り違えの印。
        blank, word = r["blank_check_word"], r["erased_read_word"]
        if blank and len(blank) != 10:
            bad.append(f"flash_geometry: {r['family']} の blank_check_word={blank!r} が word 幅でない")
        if blank and word and blank.lower() != word.lower() and word.lower() != "0xff":
            bad.append(f"flash_geometry: {r['family']} の blank_check_word={blank!r} が "
                       f"erased_read_word={word!r} と食い違う")

    # flash_program_method は family ごと1行。参照と、手順の語彙が register_fields の
    # 綴りと矛盾しないこと（consumer が join する列なので）を見る。
    ctlr_fields: dict[str, set[str]] = {}
    for r in t["register_fields"]:
        if "FLASH_CTLR" in r["register"]:
            ctlr_fields.setdefault(r["family"], set()).add(r["field"])
    for r in t["flash_program_method"]:
        check("flash_program_method", r["family"], r["family"], families, "families")
        for name in filter(None, r["ctlr_bit_names"].split(";")):
            if name not in ctlr_fields.get(r["family"], set()):
                bad.append(f"flash_program_method: {r['family']} の ctlr_bit_names={name!r} が"
                           "register_fields の FLASH_CTLR に無い")
        if r["program_method"] and not r["program_commit"]:
            bad.append(f"flash_program_method: {r['family']} に program_method があるのに"
                       "program_commit が無い")
        # bufferの幅（32/64/128）。**方式の文字列と列が同じ幅を言うこと**を見る——
        # 幅を満たさない単位で積むとエラー無しで内容が壊れるので、ここがずれると
        # consumer 側が黙って壊れる（依頼0004のフィードバック）。
        bits = r["program_buffer_load_bits"]
        buffered = "buffer writes" in r["program_method"]
        if bits and bits not in ("32", "64", "128"):
            bad.append(f"flash_program_method: {r['family']} の "
                       f"program_buffer_load_bits={bits!r} が 32/64/128 でない")
        if buffered != bool(bits):
            bad.append(f"flash_program_method: {r['family']} の "
                       f"program_buffer_load_bits と program_method が食い違う")
        if bits and f"{bits}-bit buffer writes" not in r["program_method"]:
            bad.append(f"flash_program_method: {r['family']} の program_method の幅が"
                       f" program_buffer_load_bits={bits} と違う")

    # opa_cmp_registers は EVT header の構造体＋bit define。address が memory_map の
    # block base と整合すること（base + offset）、mask と bits が同じことを言う
    # ことを見る。
    block_base = {(r["family"], r["region"]): int(r["base_address"], 16)
                  for r in t["memory_map"] if r["kind"] == "peripheral"}
    for r in t["opa_cmp_registers"]:
        check("opa_cmp_registers", r["field"], r["family"], families, "families")
        base = block_base.get((r["family"], r["block"]))
        if base is not None and r["address"]:
            if int(r["address"], 16) != base + int(r["offset"], 16):
                bad.append(f"opa_cmp_registers: {r['family']} {r['block']}.{r['register']} の "
                           f"address {r['address']} が memory_map の base+offset と合わない")
        mask = int(r["mask"], 16)
        if r["bits"]:
            hi, _, lo = r["bits"].partition(":")
            lo = lo or hi
            expected = ((1 << (int(hi) + 1)) - 1) ^ ((1 << int(lo)) - 1)
            if expected != mask:
                bad.append(f"opa_cmp_registers: {r['family']} {r['register']}.{r['field']} の "
                           f"bits {r['bits']} と mask {r['mask']} が合わない")

    # clock_enables: family と、RCC の base + offset が memory_map と整合すること。
    rcc_base = {r["family"]: int(r["base_address"], 16) for r in t["memory_map"]
                if r["kind"] == "peripheral" and r["region"] == "RCC"}
    for r in t["clock_enables"]:
        check("clock_enables", r["macro"], r["family"], families, "families")
        base = rcc_base.get(r["family"])
        if base is not None and r["address"] and int(r["address"], 16) != base + int(r["offset"], 16):
            bad.append(f"clock_enables: {r['family']} {r['register']} の address が "
                       "memory_map の RCC base+offset と合わない")
    # adc_internal: family と、チャネル番号が数であること。
    for r in t["adc_internal"]:
        check("adc_internal", r["source"], r["family"], families, "families")
        if r["channel"] and not r["channel"].isdigit():
            bad.append(f"adc_internal: {r['family']} {r['source']} の channel が数でない")
    # adc_triggers: family、値が field の幅に収まること、remap の bit が register_fields に在ること。
    header_fields = {(r["family"], f"{r['register']}.{r['field']}") for r in t["register_fields"]}
    for r in t["adc_triggers"]:
        check("adc_triggers", r["trigger"], r["family"], families, "families")
        hi, _, lo = r["bits"].partition(":")
        if not (r["value"].isdigit() and int(r["value"]) < 1 << (int(hi) - int(lo) + 1)):
            bad.append(f"adc_triggers: {r['family']} {r['field']}={r['value']} が {r['bits']} に収まらない")
        if r["remap_field"] and (r["family"], r["remap_field"]) not in header_fields:
            bad.append(f"adc_triggers: {r['family']} の remap_field {r['remap_field']} が register_fields にない")
        if bool(r["remap_field"]) != (r["remap_value"] != ""):
            bad.append(f"adc_triggers: {r['family']} {r['field']}={r['value']} の remap_field と remap_value の片方だけがある")
    # exti_lines: family、ベクタが interrupts に在ること。
    vectors = {(r["family"], r["name"], r["number"]) for r in t["interrupts"]}
    for r in t["exti_lines"]:
        check("exti_lines", r["source"], r["family"], families, "families")
        if r["vector"] and (r["family"], r["vector"], r["irq"]) not in vectors:
            bad.append(f"exti_lines: {r['family']} 線{r['line']} のベクタ {r['vector']}({r['irq']}) が interrupts にない")
    # pvd_levels: datasheet が目録に在り、series が series に在ること。
    datasheets = {r["document"] for r in t["documents"]}
    for r in t["pvd_levels"]:
        check("pvd_levels", r["pls"], r["datasheet"], datasheets, "documents")
        for s in r["series"].split(";"):
            check("pvd_levels", r["pls"], s, series, "series")
    # timer_itr: family、従タイマがその family の timers に在り、ITR が 0〜3。
    family_timers = {(r["family"], r["timer"]) for r in t["timers"]}
    for r in t["timer_itr"]:
        check("timer_itr", r["slave"], r["family"], families, "families")
        if (r["family"], r["slave"]) not in family_timers:
            bad.append(f"timer_itr: {r['family']} の {r['slave']} が timers にない")
        if r["itr"] not in {"0", "1", "2", "3"}:
            bad.append(f"timer_itr: {r['family']} {r['slave']} の ITR {r['itr']} が 0〜3 でない")
    # opa_cmp_selects: family、値が field の幅に収まること、target の語彙。
    for r in t["opa_cmp_selects"]:
        check("opa_cmp_selects", r["field"], r["family"], families, "families")
        hi, _, lo = r["bits"].partition(":")
        width = int(hi) - int(lo or hi) + 1
        if not (r["value"].isdigit() and int(r["value"]) < 1 << max(width, 2)):
            bad.append(f"opa_cmp_selects: {r['family']} {r['field']}={r['value']} が {r['bits']} に収まらない")
        for token in r["target"].split(";"):
            if not re.fullmatch(r"P[A-F]\d{1,2}|OPA\d_OUT|DAC_OUT|PGA|OFF|GND|VREF", token):
                bad.append(f"opa_cmp_selects: {r['family']} {r['field']}={r['value']} の target {token!r} が語彙に無い")
    # dac_triggers: family、field が register_fields に在り bits が一致し、値が幅に収まること、
    # 主タイマの TRGO はその family の timers に在ること。
    field_bits = {(r["family"], r["register"], r["field"]): r["bits"] for r in t["register_fields"]
                  if r["kind"] == "field"}
    for r in t["dac_triggers"]:
        check("dac_triggers", r["trigger"], r["family"], families, "families")
        if field_bits.get((r["family"], r["register"], r["field"])) != r["bits"]:
            bad.append(f"dac_triggers: {r['family']} {r['register']}.{r['field']} の bits {r['bits']} が register_fields と合わない")
        hi, _, lo = r["bits"].partition(":")
        if not (r["value"].isdigit() and int(r["value"]) < 1 << (int(hi) - int(lo or hi) + 1)):
            bad.append(f"dac_triggers: {r['family']} {r['field']}={r['value']} が {r['bits']} に収まらない")
        m = re.fullmatch(r"(TIM\d+)_TRGO", r["trigger"])
        if m and (r["family"], m.group(1)) not in family_timers:
            bad.append(f"dac_triggers: {r['family']} {r['field']}={r['value']} の {m.group(1)} が timers にない")
        if not m and r["trigger"] not in {"SWTRIG"} and not re.fullmatch(r"EXTI\d+", r["trigger"]):
            bad.append(f"dac_triggers: {r['family']} {r['field']}={r['value']} の trigger {r['trigger']!r} が語彙に無い")
    # adc_dual_modes: family、field と bits が register_fields と一致、値が幅に収まること、mode の語彙。
    for r in t["adc_dual_modes"]:
        check("adc_dual_modes", r["mode"], r["family"], families, "families")
        if field_bits.get((r["family"], r["register"], r["field"])) != r["bits"]:
            bad.append(f"adc_dual_modes: {r['family']} {r['register']}.{r['field']} の bits {r['bits']} が register_fields と合わない")
        hi, _, lo = r["bits"].partition(":")
        if not (r["value"].isdigit() and int(r["value"]) < 1 << (int(hi) - int(lo or hi) + 1)):
            bad.append(f"adc_dual_modes: {r['family']} {r['field']}={r['value']} が {r['bits']} に収まらない")
        for part in r["mode"].split("+"):
            if part not in {"independent", "regular_simultaneous", "injected_simultaneous",
                            "fast_interleaved", "slow_interleaved", "alternate_trigger"}:
                bad.append(f"adc_dual_modes: {r['family']} {r['field']}={r['value']} の mode {part!r} が語彙に無い")
    # usbpd_plumbing: clock_enables の USBPD 行と一致すること。
    enable_bits = {(r["family"], r["peripheral"]): (r["register"], r["bit"])
                   for r in t["clock_enables"]}
    for r in t["usbpd_plumbing"]:
        check("usbpd_plumbing", r["peripheral"], r["family"], families, "families")
        if enable_bits.get((r["family"], r["peripheral"])) != (r["rcc_register"], r["rcc_bit"]):
            bad.append(f"usbpd_plumbing: {r['family']} {r['peripheral']} の RCC が "
                       "clock_enables と合わない")

    # timers.csv は RM の register 見出しから読む。**周辺として実在すること**と、
    # 更新割り込みが interrupts.csv にあることを見る。
    irq_names = {(r["family"], r["name"]) for r in t["interrupts"]}
    variant_macros = {(r["family"], r["macro"]) for r in t["evt_variants"]}
    for r in t["timers"]:
        check("timers", r["timer"], r["family"], families, "families")
        if r["update_vector"] and (r["family"], r["update_vector"]) not in irq_names:
            bad.append(f"timers: {r['family']} の {r['timer']} が指す割り込み "
                       f"{r['update_vector']!r} が interrupts にない")
        for macro in (m for m in r["condition"].split("|") if m):
            if (r["family"], macro) not in variant_macros:
                bad.append(f"timers: {r['family']} の condition が呼ぶ {macro} が "
                           "evt_variants にない")
    # The two remap tables have to agree with each other as well as join, because
    # the ways they can disagree are the ways a consumer writes the wrong register
    # and gets a different route with no error at all.
    remap_fields = {(r["series"], r["selector"]) for r in t["remap_fields"]}
    field_by_key: dict[tuple[str, str], dict] = {}
    for r in t["remap_fields"]:
        check("remap_fields", r["selector"], r["series"], series, "series")
        where = f"{r['series']} {r['selector']}"
        field_by_key[(r["series"], r["selector"])] = r

        bits = [b for b in r["bits"].split(";") if b]
        if not bits:
            bad.append(f"remap_fields: {where} に bits がない")
            continue
        if any(not re.fullmatch(r"[A-Z][A-Z0-9]*:(?:[0-9]|[12][0-9]|3[01])", b) for b in bits):
            bad.append(f"remap_fields: {where} の bits が register:bit 形式でない: {r['bits']}")
            continue
        if len(set(bits)) != len(bits):
            bad.append(f"remap_fields: {where} の bits に重複がある: {r['bits']}")
        named = list(dict.fromkeys(b.split(":")[0] for b in bits))
        if r["register"] != "|".join(named):
            bad.append(
                f"remap_fields: {where} の register {r['register']!r} が bits の register と一致しない"
            )

        values = [int(v) for v in r["valid_values"].split(";") if v != ""]
        if not values:
            bad.append(f"remap_fields: {where} に valid_values がない")
            continue
        # A value wider than the field cannot be written. Where this fired it was
        # never a bad value: it was a field whose upper bits live in a second
        # register that the row failed to name.
        limit = 1 << len(bits)
        outside = [v for v in values if v >= limit]
        if outside:
            bad.append(
                f"remap_fields: {where} の valid_values {outside} が bits {len(bits)}bit に収まらない"
            )
        if r["reset_value"] and int(r["reset_value"]) not in values:
            bad.append(f"remap_fields: {where} の reset_value が valid_values にない")

    for r in t["remap_routes"]:
        where = f"{r['series']} {r['selector']} 値{r['value']}"
        field = field_by_key.get((r["series"], r["selector"]))
        if field is None:
            bad.append(f"remap_routes: ({r['series']}, {r['selector']}) が remap_fields にない")
            continue
        values = {int(v) for v in field["valid_values"].split(";") if v != ""}
        if int(r["value"]) not in values:
            bad.append(f"remap_routes: {where} が remap_fields の valid_values にない")

    # A route must sit on the selector its own peripheral owns. The ways it can
    # end up elsewhere are silent: a manual's grid split across two pages reads
    # as one table and puts TIM4's routes under TIM3_RM, and matching a route on
    # (pad, value) picks whichever peripheral sharing the pad the manual happened
    # to describe. Both produce a row a consumer would write the wrong register
    # for. Only refutable cases are reported -- either the peripheral has a
    # selector of its own in this series, or it differs from the selector's
    # peripheral in the instance number alone -- which is what leaves the
    # genuinely shared fields alone: CH32V407's I2S3_WS really is routed by
    # SPI3_REMAP, and nothing on that silicon is named I2S3.
    owners: dict[str, set[str]] = {}
    for r in t["remap_fields"]:
        key = signal_vocabulary.canonical_field(r["field"])
        owners.setdefault(r["series"], set()).add(key.split("_")[0])
    def same_name_other_instance(a: str, b: str) -> bool:
        # The same rule build_candidate refutes an answer with, read from the
        # one module that owns how a peripheral name is spelled.
        ma, mb = (signal_vocabulary.INSTANCE.match(a),
                  signal_vocabulary.INSTANCE.match(b))
        return bool(ma and mb and ma.group(1) == mb.group(1)
                    and ma.group(2) != mb.group(2))

    for r in t["index:routes"]:
        peripheral = r.get("peripheral")
        field = field_by_key.get((r["series"], r["selector"]))
        # An empty pair means the vocabulary has no rule for that spelling, which
        # is a recorded gap. One half filled is a bug in the rule.
        if bool(r.get("peripheral")) != bool(r.get("role")):
            bad.append(f"routes: {r['series']} {r['selector']} 値{r['value']} の peripheral と role が片方だけ埋まっている")
        if not peripheral or field is None:
            continue
        key = signal_vocabulary.canonical_field(field["field"])
        if key == peripheral or key.split("_")[0] == peripheral:
            continue
        if (peripheral in owners.get(r["series"], set())
                or same_name_other_instance(key, peripheral)):
            bad.append(f"routes: {r['series']} {r['selector']} 値{r['value']} の "
                       f"{r['signal']} ({r['pad']}) は {peripheral} の信号なので "
                       f"{key} の selector には載らない")

    bad += index_checks(t)

    # The clock tables come from EVT's system_ch32*.c, one row per configuration
    # and #if branch. What can be checked without EVT is that they join, that a
    # divider a configuration selects is one the family actually encodes, and
    # that the frequencies parse.
    prescalers = {(r["family"], r["field"], r["divider"]) for r in t["clock_prescalers"]}
    for r in t["clock_prescalers"]:
        check("clock_prescalers", r["field"], r["family"], families, "families")
        if not r["divider"].isdigit() or int(r["divider"]) < 1:
            bad.append(f"clock_prescalers: {r['family']} {r['field']} の divider "
                       f"{r['divider']!r} が分周比でない")
    for r in t["clock_sources"]:
        check("clock_sources", r["consumer"], r["family"], families, "families")
        if not r["value"].isdigit() or not r["shift"].isdigit():
            bad.append(f"clock_sources: {r['family']} {r['consumer']} の value/shift が数でない")
    for r in t["clock_configs"]:
        where = f"{r['family']} {r['config']}"
        check("clock_configs", r["config"], r["family"], families, "families")
        for column, field in (("hpre", "HPRE"), ("ppre1", "PPRE1"), ("ppre2", "PPRE2")):
            divider = r[column]
            if divider and (r["family"], field, divider) not in prescalers:
                bad.append(f"clock_configs: {where} の {column}={divider} が "
                           f"clock_prescalers に無い")
        for domain in (d for d in r["domains"].split(";") if d):
            name, _, hz = domain.partition("=")
            if not name or not hz.isdigit():
                bad.append(f"clock_configs: {where} の domains {domain!r} が "
                           "名前=Hz の形でない")
        # `SYSCLK=` は本当の SYSCLK。HPRE が分周するなら、その後の周波数を別の名前で
        # 持つ（`HCLK=`、H417 は `CoreCLK[V5F]=`）。2026-10-22 まで `SetSysClockToN` の
        # N（HCLK）を SYSCLK と書いていて、consumer が M030 を 144MHz で走らせた。
        names = {d.partition("=")[0] for d in r["domains"].split(";") if d}
        if (r["hpre"] not in ("", "1") and "SYSCLK" in names
                and not any(n == "HCLK" or n.startswith("CoreCLK") for n in names)):
            bad.append(f"clock_configs: {where} は hpre={r['hpre']} なのに domains が "
                       "HCLK も CoreCLK も持たない（SYSCLK= に分周後の値が入っている疑い）")
        if r["flash_latency"] and not r["flash_latency"].isdigit():
            bad.append(f"clock_configs: {where} の flash_latency が数でない")
        # A flash clock divider, not a wait count. Keeping it out of
        # flash_latency is the whole point, so it has to look like a divider.
        div = r["flash_sck_div"]
        if div and not (div.isdigit() and int(div) >= 1
                        and int(div) & (int(div) - 1) == 0):
            bad.append(f"clock_configs: {where} の flash_sck_div {div!r} が"
                       "2のべき乗の分周比でない")
        if div and r["flash_latency"]:
            bad.append(f"clock_configs: {where} が flash_latency と flash_sck_div の"
                       "両方を持つ（単位が違うので同時には書けない）")

    # A `pll` or `outside_rcc` cell names symbols. Without clock_symbols the
    # name is all there is, and the name does not give the number away:
    # CH32V307's RCC_PLLMULL18 is 0x003C0000 and RCC_PLLMULL18_EXTEN is 0.
    address = re.compile(r"^0x[0-9a-f]{8}$")
    symbols = {(r["family"], r["symbol"]) for r in t["clock_symbols"]}
    # A prescaler symbol is in two tables, keyed differently: clock_prescalers
    # enumerates the header's whole divider table, clock_symbols records what a
    # configuration wrote. Where they overlap they have to say the same number,
    # which is a real cross-check because the two are built from different reads.
    prescaler_value = {(r["family"], r["field"], r["divider"]): r["value"]
                       for r in t["clock_prescalers"]}
    prescaler_symbol = re.compile(r"^RCC_(?P<field>[A-Za-z0-9]+?)_[Dd]iv(?P<divider>\d+)$")
    for r in t["clock_symbols"]:
        check("clock_symbols", r["symbol"], r["family"], families, "families")
        if r["role"] not in ("value", "mask", "poll"):
            bad.append(f"clock_symbols: {r['family']} {r['symbol']} の role "
                       f"{r['role']!r} が value/mask/poll でない")
        if not r["value"].isdigit():
            bad.append(f"clock_symbols: {r['family']} {r['symbol']} の value が数でない")
        if r["address"] and not address.match(r["address"]):
            bad.append(f"clock_symbols: {r['family']} {r['symbol']} の address "
                       f"{r['address']!r} が 0x のあと8桁でない")
        if "->" not in r["register"]:
            bad.append(f"clock_symbols: {r['family']} {r['symbol']} の register "
                       f"{r['register']!r} が BLOCK->REGISTER の形でない")
        m = prescaler_symbol.match(r["symbol"])
        if m:
            key = (r["family"], m.group("field").upper(), m.group("divider"))
            other = prescaler_value.get(key)
            if other is not None and other != r["value"]:
                bad.append(f"clock_symbols: {r['family']} {r['symbol']} の value "
                           f"{r['value']} が clock_prescalers の {other} と違う")
    for r in t["clock_configs"]:
        for cell in (r["pll"], r["outside_rcc"]):
            for entry in (e for e in cell.split(";") if e):
                # `RCC_SYSPLL_SEL=0` は「その field を 0 にする」。引くのは field の記号。
                symbol = entry.split(" ")[-1].removesuffix("=0")
                if (r["family"], symbol) not in symbols:
                    bad.append(f"clock_configs: {r['family']} {r['config']} が呼ぶ "
                               f"{symbol} が clock_symbols にない")

    # SystemInit's steps. The order is the fact here, so it has to be a dense
    # run per (family, function) -- a gap means a line the reader dropped.
    init_steps: dict[tuple[str, str], list[int]] = {}
    # function は SystemInit か、その family の clock_configs の設定（2026-10-27 から設定の
    # 関数の手順も写す）。step は関数ごとに 0 から連番。
    configs_of = {(r["family"], r["config"]) for r in t["clock_configs"]}
    numbered: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    for r in t["clock_init"]:
        if r["function"] != "SystemInit" and (r["family"], r["function"]) not in configs_of:
            bad.append(f"clock_init: {r['family']} {r['function']} が clock_configs の設定に無い")
        if r["step"].isdigit():
            numbered[(r["family"], r["function"])].append(int(r["step"]))
    for (family, function), found in numbered.items():
        if sorted(found) != list(range(len(found))):
            bad.append(f"clock_init: {family} {function} の step が 0 からの連番でない")
    for r in t["clock_init"]:
        check("clock_init", r["function"], r["family"], families, "families")
        if r["action"] not in ("set", "clear", "write", "poll", "trim"):
            bad.append(f"clock_init: {r['family']} {r['function']} の action "
                       f"{r['action']!r} が set/clear/write/poll/trim でない")
        if not r["value"].isdigit() or not r["step"].isdigit():
            bad.append(f"clock_init: {r['family']} {r['function']} の value/step が数でない")
            continue
        if r["register"] and "->" not in r["register"]:
            bad.append(f"clock_init: {r['family']} {r['function']} の register "
                       f"{r['register']!r} が BLOCK->REGISTER の形でない")
        if r["address"] and not address.match(r["address"]):
            bad.append(f"clock_init: {r['family']} {r['function']} の address "
                       f"{r['address']!r} が 0x のあと8桁でない")
        # Only a trim reads from somewhere; a register step's address is the
        # register itself and naming a source as well would be two answers.
        if bool(r["source"]) and r["action"] != "trim":
            bad.append(f"clock_init: {r['family']} {r['function']} の "
                       f"{r['action']} が source を持っている")
        init_steps.setdefault((r["family"], r["function"]), []).append(int(r["step"]))
        # A poll condition or a trim source that names a symbol is a reference
        # to clock_symbols, and a reference to a row that does not exist leaves
        # the consumer to guess the bit. CH32X315's RCC_HSIRDY was exactly that.
        for symbol in re.findall(r"\b(?:RCC|FLASH|EXTEN)_[A-Za-z0-9_]+", r["condition"]):
            if (r["family"], symbol) not in symbols:
                bad.append(f"clock_init: {r['family']} {r['function']} の condition が呼ぶ "
                           f"{symbol} が clock_symbols にない")
    for (family, function), steps in init_steps.items():
        if sorted(steps) != list(range(min(steps), min(steps) + len(steps))):
            bad.append(f"clock_init: {family} {function} の step が連番でない: "
                       f"{sorted(steps)}")

    # SysTick's layout. The one thing a consumer must not get wrong is where the
    # compare register is, so the offsets have to be a consistent non-overlapping
    # map and the write granularity has to divide the width.
    seen_offsets: dict[tuple[str, str], set[int]] = {}
    for r in t["systick"]:
        check("systick", r["register"], r["family"], families, "families")
        where = f"{r['family']} {r['block']} {r['register']}"
        try:
            at, width, writable = (int(r["offset"], 16), int(r["width_bits"]),
                                   int(r["write_bits"]))
        except ValueError:
            bad.append(f"systick: {where} の offset/width_bits/write_bits が数でない")
            continue
        if width % writable:
            bad.append(f"systick: {where} の write_bits {writable} が "
                       f"width_bits {width} を割り切らない")
        if r["address"] and not address.match(r["address"]):
            bad.append(f"systick: {where} の address {r['address']!r} が "
                       "0x のあと8桁でない")
        if r["address"] and int(r["address"], 16) % 4:
            bad.append(f"systick: {where} の address が4byte境界にない")
        occupied = seen_offsets.setdefault((r["family"], r["block"]), set())
        span = set(range(at, at + width // 8))
        if span & occupied:
            bad.append(f"systick: {where} の offset {at:#x} が同じ block の"
                       "他の register と重なる")
        occupied |= span

    # AF番号の書き込み先。**af-N の行があるのに書き込み先が無いと、経路の情報が
    # そこで行き止まりになる**（F-10/F-12 がまさにそれだった）ので、pin_functions
    # の af-N と (family, pad) で結合できることを見る。pad は "PA0-WKUP" のように
    # 役割つきで書かれることがあるので、頭の P?? だけで突き合わせる。
    pad_head = re.compile(r"^(P[A-H]\d{1,2})")
    alternate = {(r["family"], r["pad"]) for r in t["pin_alternate"]}
    family_of = {r["part_number"]: r["family"] for r in t["products"]}
    seen_bits: dict[tuple[str, str], set[int]] = {}
    for r in t["pin_alternate"]:
        check("pin_alternate", r["pad"], r["family"], families, "families")
        where = f"{r['family']} {r['pad']}"
        if not pad_head.fullmatch(r["pad"]):
            bad.append(f"pin_alternate: {where} の pad が P<port><pin> でない")
        bits = [b for b in r["bits"].split(";") if b]
        if len(bits) != int(r["width_bits"]):
            bad.append(f"pin_alternate: {where} の bits が {len(bits)} 個で "
                       f"width_bits {r['width_bits']} と合わない")
        indices = set()
        for bit in bits:
            register, _, index = bit.partition(":")
            if register != r["register"] or not index.isdigit() or int(index) > 31:
                bad.append(f"pin_alternate: {where} の bits {bit!r} が "
                           f"{r['register']} の 0-31 でない")
            else:
                indices.add(int(index))
        occupied = seen_bits.setdefault((r["family"], r["register"]), set())
        if indices & occupied:
            bad.append(f"pin_alternate: {where} の bit が同じ register の"
                       "他の pad と重なる")
        occupied |= indices
        if not address.match(r["address"]) or int(r["address"], 16) % 4:
            bad.append(f"pin_alternate: {where} の address が 0x8桁の4byte境界でない")
    for r in t["pin_functions"]:
        if not r["route"].startswith("af-"):
            continue
        head = pad_head.match(r["pad"])
        family = family_of.get(r["part_number"])
        if head and family and (family, head.group(1)) not in alternate:
            bad.append(f"pin_functions: {r['part_number']} {r['pad']} の "
                       f"{r['route']} を書く先が pin_alternate にない")

    # FLASH/SRAM の可変な分割。**間違えると linker script が黙って壊れる**ので、
    # ここで見るのは (1) 出荷時の1組が products.csv と一致すること、(2) 符号が
    # 互いに排他であること、(3) フィールド幅が符号を表せること。
    sram_of = {r["part_number"]: r["sram_bytes"] for r in t["products"]}
    flash_of = {r["part_number"]: r["flash_bytes"] for r in t["products"]}
    by_part: dict[str, list[dict]] = {}
    for r in t["memory_configs"]:
        check("memory_configs", r["part_number"], r["part_number"], products, "products")
        by_part.setdefault(r["part_number"], []).append(r)
        if not re.fullmatch(r"[01x]+", r["value"]):
            bad.append(f"memory_configs: {r['part_number']} の value "
                       f"{r['value']!r} が 0/1/x でない")
        for column in ("code_bytes", "sram_bytes"):
            if not r[column].isdigit() or int(r[column]) <= 0:
                bad.append(f"memory_configs: {r['part_number']} の {column} が正の数でない")
    span = re.compile(r"^\[(\d+):(\d+)\]$")
    for part, rows in sorted(by_part.items()):
        # 「既定」と呼べる1組は資料が決めていない（extract_memory.py の説明）。
        # 列が言うのは「datasheet の比較表が載せる組」だけで、それは1つ。
        quoted = [r for r in rows if r["datasheet_value"]]
        if len(quoted) != 1:
            bad.append(f"memory_configs: {part} の datasheet_value が "
                       f"{len(quoted)} 行ある（比較表が載せる組は1つ）")
        if len(quoted) == 1:
            if quoted[0]["sram_bytes"] != sram_of.get(part):
                bad.append(f"memory_configs: {part} の datasheet_value の sram_bytes "
                           f"{quoted[0]['sram_bytes']} が products.csv の "
                           f"{sram_of.get(part)} と違う")
            elif quoted[0]["code_bytes"] != flash_of.get(part):
                # ここが合わないのは products.csv が零等待領域ではなく総容量を
                # 取っているとき（worklist の F-14）。linker script が壊れる。
                bad.append(f"memory_configs: {part} の datasheet_value の code_bytes "
                           f"{quoted[0]['code_bytes']} が products.csv の "
                           f"flash_bytes {flash_of.get(part)} と違う")
        # 2つの符号が同じビット並びに当たってはいけない。x は don't care なので
        # 桁ごとに「どちらかが x」なら重なる。
        values = [r["value"] for r in rows]
        for i, one in enumerate(values):
            for other in values[i + 1:]:
                if all(a == b or "x" in (a, b) for a, b in zip(one, other)):
                    bad.append(f"memory_configs: {part} の符号 {one} と {other} が"
                               "同じ値に当たる")
        needed = max(len(v.rstrip("x")) for v in values)
        for column in ("option_byte_bits", "obr_bits"):
            cell = rows[0][column]
            if not cell:
                continue
            found = span.match(cell)
            if not found:
                bad.append(f"memory_configs: {part} の {column} {cell!r} が [hi:lo] でない")
                continue
            hi, lo = int(found.group(1)), int(found.group(2))
            if hi - lo + 1 < needed:
                bad.append(f"memory_configs: {part} の {column} {cell} は "
                           f"{hi - lo + 1}bit だが符号は {needed}bit 要る")

    # 機能の索引。1 series 1 タグで、precision がどちらの読みかを言う。
    seen_tag: set[tuple[str, str]] = set()
    for r in t["index:features"]:
        check("feature_tags", r["tag"], r["family"], families, "families")
        check("feature_tags", r["tag"], r["series"], series, "series")
        if r["precision"] not in ("part", "datasheet"):
            bad.append(f"feature_tags: {r['tag']} の precision "
                       f"{r['precision']!r} が part/datasheet でない")
        if r["parent"] and r["parent"] not in {x["tag"] for x in t["index:features"]}:
            bad.append(f"feature_tags: {r['tag']} の parent {r['parent']} が"
                       "タグとして存在しない")
        key = (r["tag"], r["series"])
        if key in seen_tag:
            bad.append(f"feature_tags: {r['tag']} / {r['series']} が重複")
        seen_tag.add(key)

    # 評価ボード。`parts` は空でもよい（catalogue に無い型番の板が3枚ある）が、
    # 書いてあるなら products.csv に居ること。同じ板が2行あってはいけない。
    seen_board: set[tuple[str, str, str]] = set()
    for r in t["eval_boards"]:
        check("eval_boards", r["path"], r["family"], families, "families")
        check("eval_boards", r["path"], r["parts"], products, "products", ";")
        if r["kind"] not in ("board", "board-variant", "board-manual:en",
                             "board-manual:zh", "schematic-pdf"):
            bad.append(f"eval_boards: {r['path']} の kind {r['kind']!r} が想定外")
        if r["revision"] and not r["revision"].isdigit():
            bad.append(f"eval_boards: {r['board']} の revision "
                       f"{r['revision']!r} が数でない")
        key = (r["family"], r["kind"], r["path"])
        if key in seen_board:
            bad.append(f"eval_boards: {r['family']} の {r['path']} が重複")
        seen_board.add(key)

    # 読んだ原典の版。全 family が揃っていないと、生成物の差分の原因を
    # 「入力が変わった」と「再生成を忘れた」に切り分けられない。
    recorded = {r["family"] for r in t["sources"]}
    for family in families - recorded:
        bad.append(f"sources: {family} の版が記録されていない"
                   "——差分の原因を切り分けられなくなる")
    for r in t["sources"]:
        check("sources", r["family"], r["family"], families, "families")
        if not re.fullmatch(r"[0-9a-f]{40}", r["commit"]):
            bad.append(f"sources: {r['family']} の commit "
                       f"{r['commit']!r} が 40 桁の hash でない")
        if r["dirty"]:
            bad.append(f"sources: {r['family']} の mirror に未コミットの変更が"
                       "あった——commit は読んだ中身を説明しない")

    # アドレス空間の地図。番地は 0x 付きの 32bit、同じ (family, kind, region) は1行。
    span = re.compile(r"^0x[0-9a-f]{8}$")
    seen_region: set[tuple[str, str, str, str]] = set()
    for r in t["memory_map"]:
        check("memory_map", r["region"], r["family"], families, "families")
        if not span.match(r["base_address"]):
            bad.append(f"memory_map: {r['family']} {r['region']} の base_address "
                       f"{r['base_address']!r} が 0x8桁でない")
        key = (r["family"], r["kind"], r["region"], r["condition"])
        if key in seen_region:
            bad.append(f"memory_map: {r['family']} の {r['kind']}/{r['region']} が重複")
        seen_region.add(key)

    # 機能の一覧は datasheet が覆う series の事実。節番号は1冊の中でだけ一意なので、
    # (series群, section) で重ならないこと。
    seen_feature: set[tuple[str, str]] = set()
    for r in t["features"]:
        check("features", r["section"], r["family"], families, "families")
        check("features", r["section"], r["series"], series, "series", ";")
        check("features", r["section"], r["datasheet"], documents, "documents")
        if not r["feature"] and not r["feature_zh"]:
            bad.append(f"features: {r['series']} {r['section']} が両言語とも空")
        key = (r["series"], r["section"])
        if key in seen_feature:
            bad.append(f"features: {r['series']} の節 {r['section']} が重複")
        seen_feature.add(key)

    # 割り込みは family ごとに1つの列挙で、番号は variant で入れ替わる。
    # 同じ (family, condition) の中では番号が1つの名前しか指さないこと。
    # **逆向きも見る**——同じ名前が2つの番号に出るのも、1つの割り込みが2行に
    # なった印（番号→名前だけだと、名前が重なる側を捕まえられない）。
    # 全corpus実測（2026-09-15）: どちらの向きも重複0。
    seen_irq: dict[tuple[str, int, str], str] = {}
    seen_name: dict[tuple[str, str, str], str] = {}
    for r in t["interrupts"]:
        check("interrupts", r["name"], r["family"], families, "families")
        if r["kind"] not in ("exception", "irq"):
            bad.append(f"interrupts: {r['family']} {r['name']} の kind "
                       f"{r['kind']!r} が exception/irq でない")
        if not r["number"].isdigit():
            bad.append(f"interrupts: {r['family']} {r['name']} の number が数でない")
            continue
        key = (r["family"], int(r["number"]), r["condition"])
        if key in seen_irq and seen_irq[key] != r["name"]:
            bad.append(f"interrupts: {r['family']} の {r['number']} 番が "
                       f"{seen_irq[key]} と {r['name']} で重なる"
                       f"（condition={r['condition'] or 'なし'}）")
        seen_irq[key] = r["name"]
        by_name = (r["family"], r["name"], r["condition"])
        if by_name in seen_name and seen_name[by_name] != r["number"]:
            bad.append(f"interrupts: {r['family']} の {r['name']} が "
                       f"{seen_name[by_name]} 番と {r['number']} 番の両方に出る"
                       f"（condition={r['condition'] or 'なし'}）")
        seen_name[by_name] = r["number"]
    # 例外の番号は全部、周辺割り込みの番号より小さい。境目の番号は family で
    # 違う（CH32H417 は 32 番から。IPC と HSEM がプロセッサ側の枠にいる）ので、
    # 番号そのものではなく2群が交ざらないことを見る。
    for family in {r["family"] for r in t["interrupts"]}:
        mine = [r for r in t["interrupts"] if r["family"] == family
                and r["number"].isdigit()]
        highest = [int(r["number"]) for r in mine if r["kind"] == "exception"]
        lowest = [int(r["number"]) for r in mine if r["kind"] == "irq"]
        if highest and lowest and max(highest) >= min(lowest):
            bad.append(f"interrupts: {family} の例外 {max(highest)} 番が "
                       f"周辺割り込みの最小 {min(lowest)} 番以上")

    # A `condition` naming a compile-time variant macro is unresolvable for a
    # part unless evt_variants says which parts set it.
    macros = {(r["family"], r["macro"]) for r in t["evt_variants"]}
    for r in t["evt_variants"]:
        check("evt_variants", r["macro"], r["family"], families, "families")
        check("evt_variants", r["macro"], r["part_number"], products, "products")
    named = re.compile(r"\bCH32[A-Za-z0-9_]+\b")
    for table in ("clock_configs", "clock_sources", "interrupts"):
        for r in t[table]:
            for macro in named.findall(r["condition"]):
                if (r["family"], macro) not in macros:
                    bad.append(f"{table}: {r['family']} の condition が呼ぶ "
                               f"{macro} が evt_variants にない")

    # No Japanese anywhere, and no Chinese outside the columns that quote the
    # source: the tables are published data. Chinese readings live in `*_zh`
    # columns (`label_zh`, `features_zh`); `path` is a file name that exists in
    # Chinese in the EVT tree (`EVT/PUB/CH32V30x评估板说明书.pdf`) and is an
    # identifier, not a displayed value. Everything else -- data columns and the
    # provenance columns right of `#` alike -- is English. A leak means the
    # translation dictionary in curated/translations.json is missing an entry,
    # a curated basis string was written in Japanese, or an extractor let prose
    # fragments through.
    cjk = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
    LITERAL = ("path",)
    for name, rows in t.items():
        if not rows:
            continue
        columns = [c for c in rows[0] if not c.endswith("_zh") and c not in LITERAL]
        for r in rows:
            for column in columns:
                value = r.get(column, "")
                if value and cjk.search(value):
                    bad.append(f"{name}: {column} にCJKが残っている: {value[:40]!r}")

    counts = {name: len(rows) for name, rows in t.items()}
    print("行数:", counts, file=sys.stderr)
    if bad:
        seen: list[str] = []
        for b in bad:
            if b not in seen:
                seen.append(b)
        print(f"結合できない参照 {len(seen)} 種:", file=sys.stderr)
        for b in seen[:40]:
            print(f"  - {b}", file=sys.stderr)
        return 1
    print("全テーブルの参照が結合可能です", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
