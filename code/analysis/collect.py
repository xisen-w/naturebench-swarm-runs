#!/usr/bin/env python3
"""collect.py [--hosts nb2,nb4] [--analyse]: series c1 runs, from the operator host.

For every c1-* run on the given machines:
  - a finished run (nb-result.json) without a verdict is judged with the official judge (kit/judge-run.py)
  - its small files are copied to collab/results/<label>/ (nb-result, launch, goal, submissions, verdict, machine.csv,
    envd.ndjson, room.ndjson, episode.json, attempts/*.json, board.md, claims.jsonl, val.jsonl)
With --analyse, every arm (labels without the -tNN suffix) whose runs have all finished is scored with
collab/unitscore.py splithalf on its machine (ground truth stays there) and the JSON is copied to
collab/results/arms/<arm>.json. Then collab/results/summary.tsv is rewritten.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

R = Path('/srv/workspace/runs/naturebench-20261127')
OUT = R / 'collab' / 'results'
CFG = str(Path.home() / '.config/prometheus/qcc-run-ssh/config')
SSH = ['ssh', '-F', CFG, '-o', 'ConnectTimeout=20']
TASK_DIR = {'molprop': 's42256-022-00447-x', 'smlm': 's41467-025-65557-7', 'cf': 's42256-023-00611-x',
            'lasso': 's41467-025-63412-3', 'zeolite': 's43588-025-00842-5'}


def ssh(host, cmd, timeout=600):
    r = subprocess.run(SSH + [host, cmd], capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout


def collect(host):
    code, out = ssh(host, 'cd ~/nb/runs && for d in c[0-9]-*/; do l=${d%/}; [ -f $l/ABORTED ] && continue; [ -f $l/nb-result.json ] && echo "DONE $l $([ -f $l/judge_verdict.json ] && echo judged || echo unjudged)" || echo "LIVE $l"; done')
    if code != 0:
        print(host, 'unreachable'); return []
    rows = [line.split() for line in out.splitlines() if line.strip()]
    for kind, label, *rest in rows:
        if kind != 'DONE' or label.startswith('c1-smoke'):
            continue
        if rest and rest[0] == 'unjudged':
            ssh(host, f'cd ~/nb/kit && timeout 1500 ~/nb/conda/bin/conda run --no-capture-output -n naturebench python judge-run.py {label}', timeout=1600)
        target = OUT / label
        if (target / 'judge_verdict.json').exists():
            continue
        (target / 'attempts').mkdir(parents=True, exist_ok=True)
        files = ['nb-result.json', 'launch.json', 'goal.txt', 'submissions.jsonl', 'judge_verdict.json', 'machine.csv', 'envd.ndjson',
                 'record/room.ndjson', 'record/episode.json', 'workspace/.nb/board.md', 'workspace/.nb/claims.jsonl', 'workspace/.nb/val.jsonl']
        for name in files:
            subprocess.run(['scp', '-q', '-F', CFG, f'{host}:nb/runs/{label}/{name}', str(target / Path(name).name)], capture_output=True, timeout=120)
        subprocess.run(['rsync', '-a', '-e', f'ssh -F {CFG}', '--include=*.json', '--exclude=*', f'{host}:nb/runs/{label}/workspace/.nb/attempts/', str(target / 'attempts/')],
                       capture_output=True, timeout=300)
    return rows


def arm_of(label):
    return re.sub(r'-t\d\d$', '', label)


def analyse(host, rows):
    arms = {}
    for kind, label, *rest in rows:
        if not label.startswith('c1-smoke'):
            arms.setdefault(arm_of(label), []).append(kind)
    for arm, kinds in arms.items():
        target = OUT / 'arms' / f'{arm}.json'
        if 'LIVE' in kinds or target.exists():
            continue
        if arm.split('-')[1] != 'molprop':   # splithalf reads MolProp's per-unit output.csv only (series c2: official + judge only)
            continue
        task = TASK_DIR[arm.split('-')[1]]
        code, out = ssh(host, f'cd ~/nb && conda/envs/naturebench/bin/python collab/unitscore.py splithalf data/tasks/{task} {arm} runs/{arm}-t[0-9][0-9] --splits 40 2>/dev/null', timeout=3000)
        if code == 0 and out.strip().startswith('{'):
            target.parent.mkdir(parents=True, exist_ok=True); target.write_text(out)
            print('analysed', arm)
        else:
            print('analysis failed', arm, code, out[-300:])
            continue
        # Every arm also without merge attempts (the environment's and any seat's attempt whose note says merge): the
        # merges' per-unit choices were made on the full test set, so the honest single-line numbers leave them out.
        code, out = ssh(host, f'cd ~/nb && conda/envs/naturebench/bin/python collab/unitscore.py splithalf data/tasks/{task} {arm} runs/{arm}-t[0-9][0-9] --splits 40 '
                              f'--exclude-who environment-merge --exclude-note merg 2>/dev/null', timeout=3000)
        if code == 0 and out.strip().startswith('{'):
            (target.parent / f'{arm}.nomerge.json').write_text(out)


def summary():
    import time
    lines = ['label\tarm\tseats\tbest_g\tjudge\tattempts\tended_by\tminutes\tfresh_tokens\tcached_tokens\troom_messages']
    for res in sorted(OUT.glob('c[0-9]-*/nb-result.json')):
        d = json.loads(res.read_text()); label = res.parent.name
        load = lambda n: json.loads((res.parent / n).read_text()) if (res.parent / n).exists() else {}
        e, launch, j = load('episode.json'), load('launch.json'), load('judge_verdict.json') or (d.get('judge') or {})
        t = e.get('totals') or {}
        minutes = ''
        try:
            minutes = round((time.mktime(time.strptime(d['ended_at'][:19], '%Y-%m-%dT%H:%M:%S')) - time.mktime(time.strptime(launch['started_at'][:19], '%Y-%m-%dT%H:%M:%S'))) / 60)
        except (KeyError, ValueError):
            pass
        verdict = {True: 'valid', False: 'invalid'}.get(j.get('is_valid'), 'not judged')
        lines.append('\t'.join(map(str, [label, arm_of(label), d.get('seats'), d.get('best_aggregate_improvement'), verdict, d.get('attempts_recorded'),
                                         (e.get('ended_by') or {}).get('trigger', ''), minutes, t.get('tokens', ''), t.get('cached_tokens', ''), t.get('messages', '')])))
    (OUT / 'summary.tsv').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--hosts', default='nb1,nb2,nb3,nb4,nb5'); p.add_argument('--analyse', action='store_true')
    a = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for h in a.hosts.split(','):
        rows = collect(h)
        if a.analyse and rows:
            analyse(h, rows)
    summary()
