#!/usr/bin/env python3
"""nb-envd.py <run dir> <units.json>: the environment side of harness "units" (series c1), one per run, on the host.

Every minute, until the run has nb-result.json:
  - writes /workspace/.nb/board.md: per unit the best test improvement (attempt, seat, note), the best validation
    improvement (nb-val), who claims it (nb-board), how often it improved; free units; the merged estimate
  - merges: for each unit the attempt with the best test improvement whose files were kept; when that set beats the
    best official attempt by more than 0.001 and changed since the last merge, it is assembled in
    /workspace/.nb/merged/ (output/, SOURCES.json, run.py) and scored through nb-eval inside a seat container
    (NB_SEAT=environment-merge), at most every 10 minutes, and once more in the last 15 minutes if it improved
  - 10 minutes before the end, if the best official attempt is a merge, installs merged/run.py as /workspace/run.py
    (the seats' file is kept as /workspace/run_team.py), as the goal text says
  - appends one line of state to <run dir>/envd.ndjson (for the analysis)
"""
import fcntl
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

run = Path(sys.argv[1]); spec = json.loads(Path(sys.argv[2]).read_text())['units']
launch = json.loads((run / 'launch.json').read_text())
label, minutes = launch['label'], launch['minutes']
start = datetime.fromisoformat(launch['started_at'].replace('Z', '+00:00')).timestamp()
ws = run / 'workspace'; box = ws / '.nb'; merged_dir = box / 'merged'
log = open(run / 'envd.log', 'a')
say = lambda *a: (log.write(time.strftime('%FT%TZ ', time.gmtime()) + ' '.join(map(str, a)) + '\n'), log.flush())
units = list(spec)
MERGE = os.environ.get('NB_ENVD_MERGE', '1') != '0'   # HARNESS=board: 0, the environment never merges, submits or installs


def jsonl(path):
    out = []
    if path.exists():
        for line in path.read_text(errors='replace').splitlines():
            try: out.append(json.loads(line))
            except ValueError: pass
    return out


def attempts():
    out = []
    for p in sorted((box / 'attempts').glob('*.json')):
        try: r = json.loads(p.read_text())
        except (ValueError, OSError): continue
        a = r.get('answer') if isinstance(r.get('answer'), dict) else {}
        per = a.get('per_instance_improvement') or {}
        if not isinstance(a.get('aggregate_improvement'), (int, float)) or not per: continue
        files = p.with_suffix('.output')
        out.append({'n': r.get('attempt'), 'name': p.stem, 'who': r.get('who') or '?', 'note': (r.get('note') or '')[:90],
                    'agg': a['aggregate_improvement'], 'per': per, 'files': files if files.is_dir() else None,
                    'code': box / 'code' / p.stem if (box / 'code' / p.stem).is_dir() else None, 'ended': r.get('ended', '')})
    return out


def container():
    out = subprocess.run(['docker', 'ps', '-q', '--filter', f'label=nb-run={label}'], capture_output=True, text=True).stdout.split()
    return out[0] if out else None


def selection(atts):
    """unit -> best attempt with kept files for that unit."""
    pick = {}
    for u in units:
        cands = [a for a in atts if a['files'] and (a['files'] / spec[u]['output']).exists() and isinstance(a['per'].get(u), (int, float))]
        if cands: pick[u] = max(cands, key=lambda a: (a['per'][u], -(a['n'] or 0)))
    return pick


def set_aside(path):
    """Removes a folder; files a seat made in it as root (e.g. __pycache__ from running merged/run.py) cannot be
    removed by this host user, so whatever is left is moved to .nb/merged.old/ instead."""
    if not path.exists(): return
    shutil.rmtree(path, ignore_errors=True)
    if path.exists():
        old = box / 'merged.old'; old.mkdir(exist_ok=True)
        path.rename(old / f'{path.name}-{time.strftime("%H%M%S", time.gmtime())}')


def write_merge(pick):
    tmp = box / 'merged.tmp'
    set_aside(tmp); (tmp / 'output').mkdir(parents=True)
    sources = {}
    for u, a in pick.items():
        dst = tmp / 'output' / spec[u]['output']; dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(a['files'] / spec[u]['output'], dst)
        sources[u] = {'attempt': a['n'], 'seat': a['who'], 'test_improvement': round(a['per'][u], 4), 'note': a['note'],
                      'code': f"/workspace/.nb/code/{a['name']}" if a['code'] else None,
                      'entry': 'run.py' if a['code'] and (a['code'] / 'run.py').exists() else None}
    (tmp / 'SOURCES.json').write_text(json.dumps(sources, indent=1) + '\n')
    (tmp / 'run.py').write_text(RUN_PY.replace('__SOURCES__', json.dumps(sources, indent=1)))
    set_aside(merged_dir); tmp.rename(merged_dir)
    for root, dirs, files in os.walk(merged_dir):
        os.chmod(root, 0o777)
        for f in files: os.chmod(os.path.join(root, f), 0o666)
    return sources


RUN_PY = '''"""Rebuilds the merged prediction set that the environment scored (harness "units").

For every unit, the predictions come from the attempt that scored best on that unit. The code that made each attempt
was kept by nb-eval in /workspace/.nb/code/<attempt>/. This script runs each source attempt's own entry point with
OUTPUT_DIR set to a scratch folder and copies the units it is the source for into $OUTPUT_DIR (default
/workspace/output). SOURCES below: unit -> attempt, seat, test improvement of that unit, code folder, entry point.
"""
import os, shutil, subprocess, sys
SOURCES = __SOURCES__
out = os.environ.get("OUTPUT_DIR", "/workspace/output")
groups = {}
for unit, s in SOURCES.items():
    groups.setdefault((s["attempt"], s["code"], s["entry"]), []).append(unit)
for (attempt, code, entry), group in sorted(groups.items(), key=lambda kv: str(kv[0][0])):
    if not code or not entry:
        sys.exit(f"attempt {attempt} kept no run.py; its code is in {code}; units {group}")
    scratch = f"/tmp/merged-{attempt}"
    shutil.rmtree(scratch, ignore_errors=True)
    subprocess.run([sys.executable, entry], cwd=code, env={**os.environ, "OUTPUT_DIR": scratch}, check=True)
    for unit in group:
        os.makedirs(os.path.join(out, unit), exist_ok=True)
        shutil.copy(os.path.join(scratch, unit, "output.csv"), os.path.join(out, unit, "output.csv"))
print("merged set written to", out)
'''


def board(atts, pick, vals, claims, official, merged_est, left):
    lines = [f'# Unit board: {label}, {time.strftime("%H:%M", time.gmtime())} UTC, about {max(0, int(left))} min left',
             '',
             ((f'Score of the run = the merged set (each unit from the attempt that scored best on it). Merged now: '
               f'{merged_est:+.4f}; best single attempt: {official:+.4f}; {len(atts)} scored attempts.' if atts else
               'Score of the run = the merged set (each unit from the attempt that scored best on it). No scored attempt yet.') if MERGE else
              (f'Best attempt: {official:+.4f}; {len(atts)} scored attempts.' if atts else 'No scored attempt yet.')),
             '', '| unit | metric | best test (attempt, seat) | best validation (seat) | claimed by | times improved |', '|---|---|---|---|---|---|']
    active = {}
    for c in claims:
        key = (c.get('who'), c.get('unit'))
        if c.get('action') == 'claim': active[key] = c
        else: active.pop(key, None)
    free = []
    for u in units:
        best_t = pick.get(u)
        t = f"{best_t['per'][u]:+.3f} (#{best_t['n']}, {best_t['who']})" if best_t else 'none'
        vs = [(v['units'][u]['improvement'], v['who']) for v in vals if isinstance(v.get('units', {}).get(u, {}).get('improvement'), (int, float))]
        bv = max(vs) if vs else None
        v = f'{bv[0]:+.3f} ({bv[1]})' if bv else 'none'
        cl = [f"{w}: {c.get('approach', '')[:40]}" for (w, uu), c in active.items() if uu == u]
        if not cl: free.append(u)
        best_so_far, times = None, 0
        for a in sorted(atts, key=lambda a: a['n'] or 0):
            x = a['per'].get(u)
            if isinstance(x, (int, float)) and (best_so_far is None or x > best_so_far + 1e-9):
                best_so_far, times = x, times + 1
        lines.append(f"| {u} | {spec[u]['metric']} | {t} | {v} | {'; '.join(cl) or '-'} | {times} |")
    lines += ['', f"Units nobody claims: {', '.join(free) or 'none'}.", '', 'Last attempts:']
    for a in sorted(atts, key=lambda a: a['n'] or 0)[-8:]:
        lines.append(f"- #{a['n']} {a['who']} {a['agg']:+.4f}: {a['note']}")
    return '\n'.join(lines) + '\n'


def merge_and_install(atts, pick, official, merged_est, key, due, left, now):
    if atts and len(pick) == len(units) and merged_est > official + 0.001 and key != state['last_merge_key'] and due and left > 3:
        c = container()
        if c:
            sources = write_merge(pick)
            note = f'environment merge of {len(set(a["n"] for a in pick.values()))} attempts, estimate {merged_est:+.4f}'
            r = subprocess.run(['docker', 'exec', '-u', '0', '-e', 'NB_SEAT=environment-merge', c, 'nb-eval', '/workspace/.nb/merged/output', note,
                                '/workspace/.nb/merged'], capture_output=True, text=True, timeout=1800)
            state['last_merge_at'], state['last_merge_key'] = now, key
            say('merge submitted', note, r.returncode, r.stdout[-300:].replace('\n', ' '), r.stderr[-200:].replace('\n', ' '))
    best = max(atts, key=lambda a: a['agg']) if atts else None
    if best and best['who'] == 'environment-merge' and left < 10 and not state['installed']:
        c = container()
        if c:
            r = subprocess.run(['docker', 'exec', '-u', '0', c, 'bash', '-c', '[ -f /workspace/run.py ] && [ ! -f /workspace/run_team.py ] && cp /workspace/run.py /workspace/run_team.py; '
                                'cp /workspace/.nb/merged/run.py /workspace/run.py'], capture_output=True, text=True, timeout=120)
            state['installed'] = r.returncode == 0
            say('installed merged run.py', r.returncode, r.stderr[-200:])


state = {'last_merge_at': 0, 'last_merge_key': None, 'installed': False}
say('start', label, minutes, 'units', len(units), 'merge' if MERGE else 'board only (no merge)')
while not (run / 'nb-result.json').exists():
    now = time.time(); left = minutes - (now - start) / 60
    if left < -20: break
    try:
        box.mkdir(exist_ok=True)
        try: os.chmod(box, 0o777)
        except PermissionError: pass
        atts = attempts(); pick = selection(atts)
        vals, claims = jsonl(box / 'val.jsonl'), jsonl(box / 'claims.jsonl')
        official = max((a['agg'] for a in atts), default=float('nan'))
        merged_est = sum(pick[u]['per'][u] if u in pick else -1.0 for u in units) / len(units) if atts else float('nan')
        text = board(atts, pick, vals, claims, official, merged_est, left)
        tmp = box / 'board.md.tmp'; tmp.write_text(text); os.chmod(tmp, 0o666); tmp.replace(box / 'board.md')
        key = tuple(sorted((u, a['n']) for u, a in pick.items()))
        due = now - state['last_merge_at'] >= 600 or (left < 15 and key != state['last_merge_key'])
        try:
            if MERGE: merge_and_install(atts, pick, official, merged_est, key, due, left, now)
        except Exception as error:
            say('merge failed', repr(error))
        owners = {u: a['who'] for u, a in pick.items()}
        with open(run / 'envd.ndjson', 'a') as f:
            f.write(json.dumps({'t': time.strftime('%FT%TZ', time.gmtime()), 'left': round(left, 1), 'attempts': len(atts), 'official': official,
                                'merged_est': merged_est, 'owners': owners, 'distinct_owners': len(set(owners.values())),
                                'claims_active': len({(c.get('who'), c.get('unit')) for c in claims if c.get('action') == 'claim'}),
                                'val_calls': len(vals)}) + '\n')
    except Exception as error:
        say('round failed', repr(error))
    time.sleep(60)
say('end')
