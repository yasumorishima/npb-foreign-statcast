# CLAUDE.md — npb-foreign-statcast

Working rules for Claude Code (cloud or local). This file is the source of truth for this project; the owner's local notes are not visible to cloud sessions.

## Session protocol (cloud)
This project is worked on in Claude Code cloud. The owner starts a session with just 「続き」/「つづきから」.
1. Read this file first, then take the first unfinished item of "Next tasks".
2. Before ending, record what you did and what comes next **in this file** (update "Next task(s)" and add a dated line to "Progress log" below). This file is the only memory that survives between cloud sessions.
3. Cloud can push only its session branch: open a PR to `main` and merge it yourself (own repo) so the next session sees the update. Report the merged commit.
4. Write replies to the owner in Japanese (です/ます). Do not claim anything you did not run in this session.

## Progress log
- 2026-09-24: moved to cloud; the repo alone reproduces the recorded results on x86_64.
- 2026-09-25: rebuilt all pillar-1 inputs in cloud (new `src/fetch_bdata.py`), ana1.py reproduced RESULTS_pillar1_run1.txt exactly; ran S1v2 once: bat AUCw wOBA 0.333 / xwOBA 0.609 (p_BA .022, B vs 0.5 p .14), pit K−BB% 0.610 / CSW% 0.585 (p .63) → registered rule not met. Next: 2b, or task 1 once the season ends.
- 2026-09-24 (session 2): season not over (9/23: 134–136 games). Froze S1v2 prereg + amendment 1 (md5 in MD5SUMS_prereg.txt), wrote and reviewed `src/s1v2.py`; not run on real data (feature files not rebuilt). Next: run S1v2 (task 2) or pillar-2 prereg (2b); final 2026 scoring once every team has 143 games.
- 2026-11-23 (cloud): added "Evaluation practice (評価の作法, 2026-11 addition)" from Anthropic "Building strong safety evaluations" (owner: 「今後の評価の糧にしたい」); no other section changed. Same addition made in mlb-win-probability, npb-foreign-statcast, baseball-bayes, npb-prediction, mlb-data-pipeline, jev-baseball (mlb-pitch-forecast is not attached to this session).
- 2026-12-03 (cloud, owner: 「各レポジトリ、非エンジニアでも分かるように…」): README に「ひと目でわかる」節（問い・分かったこと・用語の説明）、図 `docs/images/pillar1_error.png`（`docs/make_readme_figs.py` が `results/RESULTS_pillar1_run1.txt` の H1/H2/Y2–Y4/P2–P3 行を読んで描く、手入力の数値なし）、Mermaid の流れ図を追加。既存の結果の記述・凍結ファイルは変更なし。
- 2026-12-26 (cloud, owner: 「引き続き」): **2026 arrivals scored once** on the final npb.jp pages (sha256 in `results/final/sources.json`). Rules, script and hashes merged first (PR #6, `a9f58fa`) after an Opus review (nothing blocking; three registered statistics had been missing and were added). H1 batters n 6: C .0870 / A .0829 / B .0612, A−B +.0217 [+.0035, +.0384], p .004, met the registered rule; with 6 batters that rule is met too easily, not a confirmation (sign-flip p .063). H2 pitchers n 9: .0399 / .0378 / .0429, not supported. Layer 2 tests not due (fewer than 10). The per-player block was taken out of the committed `final26.json`. Next: 2b or 3, only with the owner's go-ahead.

## What this is
Does MLB/AAA Statcast *process* data (xwOBA, whiff, chase, barrel, CSW%) predict a foreign player's first NPB season better than MLB *result* data (wOBA, K%, BB%, HR rate, K−BB%)? See `README.md` for current results.

## Non-negotiable discipline
1. **Pre-register, then run once.** Definitions go into `prereg/` before any outcome is read. A gap found before a run goes into a new `prereg/AMENDMENTS*.md` *before* the run. Never change code or definitions after seeing results.
2. **Freeze = md5.** Frozen files are listed in `MD5SUMS_prereg.txt` / `MD5SUMS_results.txt`. Every scoring script asserts those md5s first. Never edit a frozen file; never regenerate `results/pred26_*.csv` or `results/layer2/pred26L2_*.csv`.
3. **Commit frozen artifacts here before the event they predict** (commit time is the public proof).
4. Code that produces a result gets an independent review before it runs; review claims are verified against the code/data before being accepted.
5. Report nulls as facts. Write summaries in Japanese.

## Evaluation practice (評価の作法, 2026-11 addition)
Lessons taken from Anthropic, "Building strong safety evaluations" (2026-11-13), kept only where they change what the next evaluation here does; rules above that already cover a point are not repeated.
- **State the resolution before registering.** With ~49 batters / ~63 pitchers per cohort, write in the PREREG the interval half-width expected from the earlier run (e.g. S1v2) and the smallest difference that could be read; a result inside that range is "indistinguishable", said with that number.
- **Paired per player.** Process vs result arms are compared on the same players: the interval is on the per-player difference, not on two separate AUCs / MAEs.
- **Several process metrics = several comparisons.** When more than one of xwOBA / whiff / chase / barrel / CSW% is read as a decision, declare the correction (e.g. Holm) in the PREREG.
- **Report every slice, changed or not:** batters / pitchers, MLB vs AAA source, playing-time band in the first NPB season — in one table.
- **Write the construct before data** (what "predicts the first NPB season" means for this metric) and check that a do-nothing arm (league mean, previous-league result only) cannot score well on it.
- **A surprising number is a harness suspect first** (name matching, innings notation, `*`/`+` marks): re-check the inputs before any reading.

## Next tasks (in order)
1. **Final 2026 scoring: DONE 2026-12-26, never re-run** (`prereg/SCORING_2026.md`, `src/final26.py`, `results/final/`). The script refuses while `results/final/final26.json` exists; never delete it. Carry over to the 2027 cohort for the Layer 2 tests: AAA-only 2 batters / 4 pitchers, both-defined 6 batters / 9 pitchers (each test runs once, at 10).
2. **S1 replacement: done** (2026-09-25, `results/RESULTS_S1v2_run1.txt`, null by the registered rule for both roles). Do not rerun.
   Cloud rebuild recipe (worked 2026-09-25, ~2.5 h mostly fetching; `pip install pyarrow "scikit-learn<1.10"`): Chadwick `people-{0..f}.csv` from raw.githubusercontent.com into `~/claude-scratch/npbid/`; in a scratch dir run `fetch_bdata.py`, `fetch_npb_pages.py` (~1 h), `link_foreign.py` (now 313 rows / 312 players vs original 312/311, Chadwick grew; no effect on entrants), `mkdir mlb; fetch_mlb.py` (653 files, ~1 h), then `ana1.py` with `PREREG_pillar1.md` copied in — its output must equal `results/RESULTS_pillar1_run1.txt` (it did). Network needs `huggingface.co` + `us.aws.cdn.hf.co`.
2b. Pillar 2: form research questions that use only what NPB+ displays (pitch speed, spin rate, exit velocity, launch angle, etc.), built on MLB Statcast now so they transfer if NPB Hawk-Eye data is ever published. Write them as a pre-registration before any analysis. Do not propose scraping the NPB+ app.
3. **Before 2027 opening day:** identify 2027 arrivals from rosters (`src/r26_*.py` pattern; left-handed marks `<sup>*</sup>` must be handled), compute δ(2026) from 2026 league-wide AAA/MLB pitch data (`src/fetch_lg.py`, `src/l2_*.py`), predict, freeze and commit **before the first NPB game**.

## Data access (cloud network allowlist needed)
`npb.jp`, `baseballsavant.mlb.com`, `statsapi.mlb.com`, `huggingface.co` (+ `cdn-lfs.huggingface.co`), `baseball-data.com`, `raw.githubusercontent.com` (Chadwick Register).
- Savant minors: must pass `minors=true&hfLevel=AAA|`, otherwise it silently returns MLB data.
- Raw pitch-level data (~1.2 GB: per-player MLB files ~370 MB, league-wide AAA/MLB ~860 MB) is **not** in the repo; re-fetch per session. Do not commit raw data or baseball-data.com tables (credit required; no redistribution of their tables).
- Interim/final NPB outcome rules: OPS_rel with OBP = (H+BB+HBP)/(PA−SH), SLG = TB/AB, league = non-pitcher hitters (a hitter counts as a pitcher only if on the same team's pitching page AND BF ≥ his PA); K−BB% = (SO−BB)/BF; innings cell `53.1` = 53⅓, `+` = 0 outs; strip `*`/`+` name marks.

## Credits (keep in README)
Baseball Savant (MLBAM), MLB Stats API via HF `yasumorishima/mlb-stats`, baseball-data.com, npb.jp, Chadwick Register (ODC-By 1.0).

## 一時ファイルの置き方（2026-12-20）

- 一時ファイル（確認用スクリプト・画面写真・ログ・PR の本文の下書き）はリポジトリに置かず、セッションの一時フォルダ（クラウドは scratchpad、ローカルは決めた作業用フォルダ）に置く。
- 一時フォルダの直下にはファイルを置かない。`tasks/<作業名>/` を作り、その中だけに置く。何度も使う道具は `bin/`、終わった作業は `archive/` に移す。
- 一時フォルダの `README.md` にこの決まりを書いておき、作業の前に読む。

## 確認の量とレビュー（2026-12-23）

- このリポジトリに別の決まりがあるときは、そちらを優先する。
- 変えた所のテストを 1 回、最後に全体を 1 回。通ったテストの走らせ直しや、頼まれていない新旧の速度比較はしない。再現しにくいバグ、DB の移行、本番・認証が絡む変更、研究の測定は、必要なだけ確かめる。
- レビュー（サブエージェント・ほかのセッション・CodeRabbit）の意見は、実コード・実データで確かめてから採るか決める。反対されただけで止まらない。
- 人に見せる図・ページ・動画は、作っていないサブエージェントに厳しく見てもらって直す（最大 2 回）。渡すときに、弱い所と確かめられなかった所を書く。

## 頼み方と確かめ方（2026-12-24）

- このリポジトリに別の決まりがあるときは、そちらを優先する。凍結した研究のコードや事前登録の手順は変えない。
- サブエージェントや定期実行に頼むときは、結果・範囲・根拠にするデータ・終わりの条件を書く。細かい手順は、外すと壊れるものだけ書く。
- 画面やアプリを変えたら、テストだけで済ませず、実際に動かして結果を見る。起動や確認に手間がかかるなら、動かして確かめた手順・操作の流れ・合格の条件・証拠の出し方を `.claude/skills/verify/SKILL.md` に残す（鍵や個人情報は書かない）。
- 速さや大きさを直すときは、先に数値の目標を決め、測って直すのを繰り返す。
- 判断を誤ったら、何を知っていれば正しくできたかを考え、このリポジトリの文書に足す。
