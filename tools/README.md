# Tools

文書が [`AGENTS.md`](../AGENTS.md) の規約に沿っているかを機械的に確かめるスクリプトを置く。判断が要る検査（出典の質や主張の正しさ）は対象外で、スキル側で扱う。

## doc_lint.py

AGENTS.md のうち、機械的に判定できる規則を検査する。依存は Python 3.9 以上の標準ライブラリと git だけである。

```sh
python3 tools/doc_lint.py                # 追跡中の全文書
python3 tools/doc_lint.py software/apis  # ファイルまたはディレクトリを指定
python3 tools/doc_lint.py --changed      # main との merge base 以降に変わった文書だけ
python3 tools/doc_lint.py --stale 3      # 最新の Accessed 日付が古い順に 3 本
python3 tools/doc_lint.py --stale 3 --by oldest  # 最古の Accessed 日付が古い順に 3 本
python3 tools/doc_lint.py --changed --list  # 検査せず、対象のファイルだけを出す
```

出力は 1 行 1 件の `path:line [規則] メッセージ` である。1 件でも違反があれば終了コード 1 を返す。

| 規則 | 検査内容 | AGENTS.md |
|---|---|---|
| `sections` | 必須節がそろい、順序どおりか。H2 が `## 日本語 (English)` 形式か。最後の H2 が参考文献か。`foundations/` は Foundations の様式、それ以外は Analysis の様式で判定する。`engineering/` ではセキュリティ考察を分野に合った考察の節（安全、信頼性など）に置き換えてよい | §3 |
| `index` | 文書が最も近い README から参照されているか。サブディレクトリの README が親の README から参照されているか。リンクと `` `name.md` `` 形式の列挙のどちらでもよい | §1 |
| `links` | 相対リンクの参照先が存在するか（コードブロック内は除く） | — |
| `citation` | 参考文献節の Web 出典に `— Accessed: YYYY-MM-DD` があるか。日付の書式が正しいか、未来の日付でないか。論文形式（`著者 (年).`）の出典と、`**一次資料** — Accessed: ...` のように見出し行で日付をまとめたリストは対象外とする | §4 |
| `placeholder` | 本文に TODO、TBD、FIXME が残っていないか。「TBD」のように括弧で引用した語は除く | §6 |
| `naming` | ファイル名とディレクトリ名が小文字とハイフンだけでできているか | §1 |

`--stale` の出力は文書ごとの最新と最古の `Accessed:` 日付、および出典数である。最新の日付を「最後に誰かが出典を確認した日」とみなし、古い順に並べる。鮮度監査の対象を選ぶのに使う。一部の出典だけを確認し直した文書では、古い出典が残っていても最新の日付は新しくなる。そうした文書を探すときは `--by oldest` を付け、最古の日付で並べる。

## テスト

```sh
python3 tools/test_doc_lint.py
```

各規則について、既知の誤りで検出されることと、正しい文書では何も出ないことを確かめる。規則を変えたらテストも更新する。規則を足すときは過去に実際にあった誤りをテストに使い、その誤りが検出されることを確かめる。

## CI

PR と `main` への push のたびに、GitHub Actions（[`doc-lint.yml`](../.github/workflows/doc-lint.yml)）がテストと全文書の検査を実行する。実行するコマンドは手元と同じである。`Accessed:` の日付は日本時間で書くため、CI の時刻帯も日本時間にしている。

使う action のコミットは [`actions.lock`](../.github/workflows/actions.lock) で固定する。このファイルは手で編集せず、ワークフローの追加や `uses:` の変更のあとに次のコマンドで作り直す。action は自動では更新しない。新しい版にするときは `uses:` の版を書き換えてから lock を作り直す。

```sh
gh extension install github/gh-actions-lock  # 初回だけ
gh actions-lock                              # lock を作り直す
gh actions-lock --verify                     # 書き換えずに検証する
```
