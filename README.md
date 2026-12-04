# NatureBench agent-team runs (Systemind, Nov–Dec 2026)

Every NatureBench run we made with teams of coding agents (SharedNet goal run, Codex or Claude Code seats in Docker,
one machine per run), scored by the official NatureBench evaluation service and judged by the official validity judge
(gpt-5.5). 141 runs, about 150 MB.

## What is here

| folder | what |
|---|---|
| `runs/baseline/` | 79 runs of the plain team harness: 5 tasks × 1/4/16/64/128 seats × gpt-6-luna and gpt-6.2-sol, 240 min (series b2 = API access, b3 = subscription login; `-r2b` = rerun). |
| `runs/collab/` | 62 runs of the collaboration study: c1 = MolProp, 16 Luna seats, five arms (B plain team, I 4 teams of 4, S 16 singles, H board + environment merge, HB board); c2 = board vs B on SMLM, CF, Zeolite; c3 = board vs B on MolProp with Claude Sonnet seats. One run = one folder `<label>-tNN` (I and S arms have 4 or 16 folders per repeat). |
| `runs/baseline-summary.tsv`, `runs/collab-summary.tsv` | One row per run: best official score, judge verdict, attempts, how it ended, minutes, fresh and cached tokens, Room messages. Start here. |
| `analysis/split-half/` | Per arm: best official score, per-unit merge, and split-half estimates that remove test-set selection (see below). |
| `writeups/` | Our results notes: c1 rounds and final (`c1-RESULTS.md`), c2/c3 (`c2-c3-RESULTS.md`). |
| `code/` | The launcher, goal text builder, the board harness (`harness/`: `nb-board`, `nb-val`, `nb-eval`, `nb-envd.py`, `make-units.py`), the judge wrapper and the analysis scripts. |

Tasks (NatureBench ids): MolProp `s42256-022-00447-x` (13 units), SMLM `s41467-025-65557-7` (4), CF
`s42256-023-00611-x` (4), Lasso `s41467-025-63412-3` (2), Zeolite `s43588-025-00842-5` (1). Score = mean over units
of direction × (score − paper SOTA) / |SOTA|; a missing unit counts −1. Higher is better.

## Files in one run folder

| file | what |
|---|---|
| `launch.json` | Exact setting: seats, models, minutes, harness, machine, client and NatureBench commits, the full goal-run command. |
| `goal.txt` | The task prompt every seat got (evaluation token removed). Board runs add one section at the end. |
| `episode.json` | Goal-run summary: how it ended, per-seat turns, fresh/cached tokens. |
| `room.ndjson` | Every Room message in order (`sequence`, `created_at`, `sender.name`, `content`). |
| `submissions.jsonl` | Every evaluation call and the service's per-unit answer. |
| `nb-result.json` | Best attempt, its per-unit improvements and raw metrics. |
| `judge_verdict.json` | Official validity judge: `is_valid`, `reason`. |
| `machine.csv` | CPU / memory / GPU samples during the run. |
| `attempts/NNNN.json` (collab) | Each attempt: who, note, time, per-unit answer. |
| `board.md`, `claims.jsonl`, `val.jsonl`, `envd.ndjson` (board runs) | Final unit board, unit claims, validation-tool calls, environment log. |

## How to analyse

```python
import csv, json, glob
rows = list(csv.DictReader(open('runs/baseline-summary.tsv'), delimiter='\t'))   # scaling curves
best = {r['label']: float(r['best_g']) for r in rows if r['judge'] == 'valid'}

# per-unit gains of the board arm over the plain team (c1, MolProp)
per = lambda d: json.load(open(f'runs/collab/{d}/nb-result.json'))['best']['best_per_instance_improvement']
board = [per(f'c1-molprop-hb16-r{i}-t01') for i in (1, 2, 3)]
plain = [per(f'c1-molprop-b16-r{i}-t01') for i in (1, 2, 3)]

# how fast a team gets its first score: minutes from launch.json started_at to the first attempts/*.json
```

- Scaling: `runs/baseline-summary.tsv` by task, model and seats (`agents`); use only `judge == valid`.
- Collaboration: `analysis/split-half/<arm>.json` has `best_single_full` (official), `merged_full` (each unit's best on
  the full test set, optimistic), `single_half` and `merged_half` (choose on half the test rows, score on the other
  half, 40 splits; honest). `.nomerge` files leave out environment merges. `code/analysis/unitscore.py` computes them;
  it needs the hidden test labels, which are not published.
- Process: `code/analysis/activity.py <run folder>...` prints seats active per hour, last sign of work, DONE messages.
  Room messages and attempts give division of labour (who claims and submits which unit), time to first score, and
  how many distinct experiments a team ran.

## What was removed or changed

- Evaluation tokens → `<EVAL_TOKEN>`; host paths → `/home/operator`, `/srv/workspace`; IP addresses → `<ip>`;
  e-mail addresses → `<email>`.
- SharedNet ids (`p_`, `i_`, `rom_`, `msg_` …) are replaced by stable pseudonyms of the same shape, consistent across
  all files, so joins between files still work.
- Not included: per-seat agent transcripts and work folders (they stay on the run machines' disks), test labels,
  prediction files.

## Main results so far

- Plain team (B), MolProp, Luna: 1 → 4 → 16 seats raises the score (0.055 → 0.069 → 0.11); 64 and 128 seats on the
  same single 32-vCPU machine score lower (compute per seat confounds this).
- Board harness (unit board + claims + validation tool + code snapshots) vs B at 16 seats: MolProp Luna 0.133 vs 0.089
  (3 runs each), MolProp Sonnet 0.118 vs 0.097 (1 each), SMLM higher in both pairs; CF at a ceiling (no difference).
  The gain is as large on units with 2,000–13,000 test molecules as on small ones, so it is not test-set selection.
- Open: board, validation tool and snapshots are not separated; the board was never run above 16 seats.
