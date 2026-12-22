# 公開面の方針

consumer 向けの約束の本文は [index/README の「consumer の契約」](../index/README.ja.md#consumer-の契約)
（[英語](../index/README.md#contract-for-consumers)）。この文書は、何を公開し、どう守るかの保守者向けの判断です。

## 原則

1. **公開面は `index/` の下で、その下は全部が契約**。consumer は path の接頭辞だけで「契約の内か」を判定できる
2. **置くのは、このリポジトリが保証でき、保守し続けられる表だけ**。保証するのは次の4つで、**行の真偽ではない**
   （資料が誤っていれば行も誤る。そのことは `confidence` と `basis` で言う）
   - 列の名前・意味・書式が固定されている（[`columns.csv`](../index/columns.csv)。`check_tables` が実データと突き合わせる）
   - 全行に出所がある（`confidence`・`basis`。`parts` は値の列ごと）
   - 不変条件が機械検査に載っている（結合・書式・数）
   - 原本が更新されたら `regenerate.py` で作り直せる（人手の入力は `curated/` にあり、検査が見張る）
3. **`catalog/` と `evidence/` は契約にしない**。資料の綴りを残す層なので、形が変わってよい。公開する表は `index/` に
   置き、生成器がそこへ直接書く。二重には持たない
4. **consumer ごとの専用表は作らない**。欲しい列が既存の表にあればその表を公開し、無ければ抽出を直してから公開する

## データの依頼を受けたとき

consumer が依頼 → 保証・保守できる形に整えて公開 → consumer がそこを読む。consumer が `evidence/` を直接読んで
先に済ませる道は無い。公開の前に要るときは、consumer 側に手持ちで置いてもらう。

表を足す手順: 生成器を書く → `pipeline/common/paths.py` の `PUBLISHED`（引くための表なら `INDEX_TABLES`）に足す →
`index/columns.csv` に全列の説明を書く → index/README の一覧（日英）に足す。どれが欠けても検査が落ちる。

公開していないもの:

- `catalog/documents`・`sources`・`toolchains`: mirror の運用と生成の出所。mirror は `manifests/documents.json` を読む
- `evidence/` の表: 語彙で揃えた形が `index/` にある（`pins`・`pin_functions` → `pinout`、`remap_*` → `routes`、
  `register_fields` → `registers` など）か、まだ依頼が無い

## 変更と版

- 表・列・行を足すのは壊す変更ではない
- **壊す変更**は、列の削除・改名、列の書き方の変更、鍵や `fixed` の値の改名。組にしてブランチで用意し、
  consumer と時期を合わせて main に入れ、リリースノートに書く
- データの中に版の番号は持たない。リリースは tag で名付ける（手順は [handoff の「リリース」](handoff.ja.md#リリース)）
- consumer は commit か tag と、`index/manifest.csv` の sha256 で固定する

## 守らせ方

- `check_tables.published_surface`: `index/` に一覧に無い CSV が無いこと、公開する表が `catalog/`・`evidence/` に
  重複していないこと
- `check_docs.check_stable_lists`: index/README（日英）の一覧と `paths.PUBLISHED` が一致すること
- `check_baseline`: 公開面を含む全表の行数と sha256 が、凍結台帳（`pipeline/baseline/tables.csv`）と一致すること
- consumer: 読む path が全部 `index/` で始まることを、consumer 自身の検査に入れてもらう
