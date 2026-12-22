# データの区分・形式・置き場所

表は「誰が何のために作るか」で3つに分けます。置き場所は `pipeline/common/paths.py` だけが決めます。
consumer との約束は [index/README の「consumer の契約」](../index/README.ja.md#consumer-の契約)、公開するかどうかの
判断は [public-surface.ja.md](public-surface.ja.md)。

## 区分

| 区分 | 答える問い | 綴り | 読む人 |
|---|---|---|---|
| **目録** `catalog/` | 何が存在し、何と呼ぶか。どの文書・mirror・上流ツールから作ったか | repository が決めた名前。資料の表記は別列 | 保守者 |
| **証拠** `evidence/` | 資料は何と書いているか（索引の材料） | **原典のまま**。型だけ揃える（数・hex・単位） | 正しさを確かめる人 |
| **公開面** `index/` | この型番・family について知りたいことは何か | 下の2種類で違う | 利用者（人・generator） |
| （表示）`generated/`・`pins.html` | 読みやすく見せる | 公開面に従う | 人 |

`index/` の表は2種類です。

- **引くための表**（`paths.INDEX_TABLES`）: 目録・証拠・下の表**だけ**から `build_index.py` が組む
- **資料の事実をそのまま公開する表**（`paths.PUBLISHED`）: 鍵の表（`families`・`series`・`packages`・`cores`）と、
  綴りを揃えたり結合したりしなくても使える事実。それぞれの生成器が直接書く。`index/` にあるものが
  唯一の正本で、`catalog/`・`evidence/` に同じ表は置かない

引くための表のうち `features`・`registers`・`timers` は、材料になる証拠の表と名前が同じです。綴りを揃えて列を
足した別の表なので、consumer が読むのは `index/` の方です。

ほかに、`curated/` は人手の入力（人が確認した事実・実測・抽出の規則）、`.cache/` は中間生成物（commit しない）です。

## 規則

**目録と鍵の表**
- 名前の追加・改名は全表に波及するので、[worklist](worklist.ja.md) に記録して行う
- `toolchains` は鍵ではなく上流の配布物の写しで、結合先を持たない

**証拠**
- 資料の綴り・値のまま。資料が間違っていると判断しても**値は書き換えない**。食い違えば `conflict` にし、両方を `basis` に残す
- **付与識別子は持ってよい**（remap の selector、比較表の属性など、資料が名前を付けていないものに付けた鍵）。
  資料の綴りが同じ行に残っていることが条件
- **語彙で導出した列は持たない**（`peripheral`・`role`・`port`・`gpio`、pin から数えた `channels`）。それは引くための表の仕事

**引くための表**
- **事実を足さない**。証拠に無い行は `check_tables` が落とす
- 元の綴りを隣の列に残し、証拠へ戻れるようにする
- 資料側の訂正（RM の格子と datasheet が食い違えば格子を採る、など）は**ここで**適用し、規則を index/README に書く

## 形式

- **CSV、1表1ファイル**（全型番・全family）。1行＝1事実なので、抽出の変化を diff で review できる。型番ごとに切った
  コピーは作らない。人が型番や機能で絞って見るのは viewer（`pins.html`）の仕事
- データの列が先、確度と根拠の列（`confidence`・`basis`）が後。並びは決定的で、生成は冪等
- 公開する情報は英語。中国語は `*_zh` 列だけ
