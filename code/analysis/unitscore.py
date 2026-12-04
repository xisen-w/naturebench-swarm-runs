#!/usr/bin/env python3
"""unitscore.py: per-unit scoring of NatureBench attempts with the task's own evaluator (series c1).

  splithalf <task dir> <arm name> <run dir>... [--splits 40] [--out file.json]
      Every attempt kept by nb-eval in <run dir>/workspace/.nb/attempts/NNNN.output of the given runs is one candidate.
      Reports, for the runs taken together as one arm:
        best_single_full   the best attempt's official aggregate (what the benchmark reports for one run; the max over
                           runs when several runs form the arm)
        merged_full        each unit's best attempt on the full test set, averaged (optimistic: selected on test)
        single_half        choose the best attempt by aggregate on half A of every unit's test rows, score it on half B
        merged_half        choose each unit's attempt on half A, score those on half B   (honest merge)
      Halves are random 50/50 splits of each unit's test rows; both directions, averaged over --splits splits.
  val <task dir> <folder>
      Scores <folder>/<unit>/output.csv against the labelled validation split (problem/data/<unit>/valid.csv).
      Prints the per-unit metric and improvement over the paper's SOTA, as the official service computes it.

The metric code is the task's evaluation/evaluator.py (imported, not copied); improvements use the service's own
_get_per_instance_primaries and _compute_improvements (NatureBench/eval_service.py).
"""
import argparse
import re
import hashlib
import importlib.util
import json
import os
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NB = Path(os.environ.get('NB', Path.home() / 'nb'))
sys.path.insert(0, str(NB / 'NatureBench'))
import eval_service as service  # noqa: E402


def load_evaluator(task_dir):
    os.environ.setdefault('OUTPUT_DIR', '/nonexistent')
    spec = importlib.util.spec_from_file_location('task_evaluator', Path(task_dir) / 'evaluation' / 'evaluator.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Task:
    def __init__(self, task_dir):
        self.dir = Path(task_dir)
        self.ev = load_evaluator(task_dir)
        self.table, _ = service._get_per_instance_primaries(self.dir / 'metadata.json')
        self.units = [u for u in self.ev.INSTANCES if u in self.table]

    def metric(self, unit, pred_df, gt_df):
        ev = self.ev
        if unit in ev.CLASSIFICATION_INSTANCES:
            out = ev.calculate_classification_metrics(pred_df, gt_df, ev.CLASSIFICATION_INSTANCES[unit])
        else:
            info = ev.REGRESSION_INSTANCES[unit]
            out = ev.calculate_regression_metrics(pred_df, gt_df, info['targets'], info['metric'])
        return out

    def improvement(self, unit, value):
        info = self.table[unit]
        if value is None or not np.isfinite(value):
            return -1.0
        direction = 1.0 if info['higher_is_better'] else -1.0
        return direction * (value - info['sota']) / abs(info['sota'])

    def unit_improvement(self, unit, pred_df, gt_df):
        out = self.metric(unit, pred_df, gt_df)
        value = out.get(self.table[unit]['metric'])
        return self.improvement(unit, value)

    def read_pred(self, folder, unit):
        self.ev.OUTPUT_DIR = str(folder)
        if unit in self.ev.CLASSIFICATION_INSTANCES:
            return self.ev.load_and_validate_classification(unit)
        return self.ev.load_and_validate_regression(unit)


def attempts_of(run_dirs):
    """(label, attempt number, folder, official answer) for every kept attempt with a copy of its files."""
    found = []
    for run in run_dirs:
        box = Path(run) / 'workspace' / '.nb' / 'attempts'
        for record in sorted(box.glob('*.json')):
            folder = record.with_suffix('.output')
            if not folder.is_dir():
                continue
            try:
                data = json.loads(record.read_text())
            except ValueError:
                continue
            answer = data.get('answer') if isinstance(data.get('answer'), dict) else {}
            found.append((Path(run).name, data.get('attempt'), folder, answer, data.get('who'), data.get('note')))
    return found


def splithalf(args):
    task = Task(args.task_dir)
    found = attempts_of(args.runs)
    gt = {u: pd.read_csv(task.dir / 'evaluation' / 'ground_truth' / u / 'y_ref.csv') for u in task.units}
    # Unique predictions per unit (many attempts reuse a unit's file unchanged).
    preds, cand = {u: {} for u in task.units}, []   # cand: per attempt, per unit -> key of its prediction
    skip = re.compile(args.exclude_note, re.I) if args.exclude_note else None
    excluded = 0
    for label, number, folder, answer, who, note in found:
        if who in (args.exclude_who or []) or (skip and skip.search(note or '')):
            excluded += 1
            continue
        keys = {}
        for u in task.units:
            path = folder / u / 'output.csv'
            if not path.exists():
                keys[u] = None
                continue
            key = hashlib.sha1(path.read_bytes()).hexdigest()
            if key not in preds[u]:
                try:
                    df = task.read_pred(folder, u)
                    merged = gt[u].merge(df, on='smiles', suffixes=('_gt', '_pred'))
                    preds[u][key] = df if len(merged) == len(gt[u]) else None
                except Exception:
                    preds[u][key] = None
            keys[u] = key if preds[u][key] is not None else None
        cand.append({'label': label, 'attempt': number, 'who': who, 'note': (note or '')[:120],
                     'official': answer.get('aggregate_improvement'), 'keys': keys})
    if not cand:
        sys.exit('no attempts with kept files')

    def unit_scores(rows_by_unit):
        """improvement of every unique prediction on the given rows, per unit; missing = -1."""
        out = {}
        for u in task.units:
            sub = gt[u].iloc[rows_by_unit[u]] if rows_by_unit is not None else gt[u]
            out[u] = {}
            for key, df in preds[u].items():
                if df is None:
                    continue
                try:
                    out[u][key] = task.unit_improvement(u, df, sub.reset_index(drop=True))
                except Exception:
                    out[u][key] = -1.0
        return out

    def score_of(c, scores, u):
        k = c['keys'][u]
        return scores[u].get(k, -1.0) if k else -1.0

    full = unit_scores(None)
    agg_full = [np.mean([score_of(c, full, u) for u in task.units]) for c in cand]
    best_single_full = float(max(agg_full))
    merged_full = float(np.mean([max(score_of(c, full, u) for c in cand) for u in task.units]))

    rng = random.Random(args.seed)
    singles, merges, owners = [], [], {}
    for _ in range(args.splits):
        rows_a, rows_b = {}, {}
        for u in task.units:
            idx = list(range(len(gt[u]))); rng.shuffle(idx)
            half = len(idx) // 2
            rows_a[u], rows_b[u] = sorted(idx[:half]), sorted(idx[half:])
        sa, sb = unit_scores(rows_a), unit_scores(rows_b)
        for pick, report in ((sa, sb), (sb, sa)):
            agg_pick = [np.mean([score_of(c, pick, u) for u in task.units]) for c in cand]
            chosen = int(np.argmax(agg_pick))
            singles.append(np.mean([score_of(cand[chosen], report, u) for u in task.units]))
            per_unit = []
            for u in task.units:
                j = max(range(len(cand)), key=lambda i: score_of(cand[i], pick, u))
                owners.setdefault(u, {}).setdefault(cand[j]['label'], 0)
                owners[u][cand[j]['label']] += 1
                per_unit.append(score_of(cand[j], report, u))
            merges.append(np.mean(per_unit))
    result = {
        'arm': args.arm, 'runs': [Path(r).name for r in args.runs], 'attempts_with_files': len(cand), 'excluded': excluded, 'exclude': {'who': args.exclude_who or [], 'note': args.exclude_note},
        'unique_predictions_per_unit': {u: len(v) for u, v in preds.items()},
        'best_single_full': round(best_single_full, 4), 'merged_full': round(merged_full, 4),
        'single_half': round(float(np.mean(singles)), 4), 'merged_half': round(float(np.mean(merges)), 4),
        'merge_gain_half': round(float(np.mean(merges) - np.mean(singles)), 4),
        'merge_gain_half_sd': round(float(np.std(np.array(merges) - np.array(singles))), 4),
        'splits': args.splits,
        'unit_owner_share': {u: {k: round(v / (2 * args.splits), 2) for k, v in sorted(o.items(), key=lambda kv: -kv[1])} for u, o in owners.items()},
    }
    text = json.dumps(result, indent=1)
    if args.out:
        Path(args.out).write_text(text + '\n')
    print(text)


def val(args):
    task = Task(args.task_dir)
    out, imps = {}, []
    for u in task.units:
        gt = pd.read_csv(task.dir / 'problem' / 'data' / u / 'valid.csv')
        try:
            df = task.read_pred(args.folder, u)
            m = task.metric(u, df, gt)
            value = m.get(task.table[u]['metric'])
            imp = task.improvement(u, value)
            out[u] = {task.table[u]['metric']: value, 'improvement_vs_sota': round(imp, 4)}
        except Exception as error:
            imp = -1.0
            out[u] = {'error': str(error)[:200], 'improvement_vs_sota': -1.0}
        imps.append(imp)
    print(json.dumps({'validation': out, 'aggregate_improvement_on_validation': round(float(np.mean(imps)), 4)}, indent=1))


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('splithalf'); s.add_argument('task_dir'); s.add_argument('arm'); s.add_argument('runs', nargs='+')
    s.add_argument('--splits', type=int, default=40); s.add_argument('--seed', type=int, default=7); s.add_argument('--out')
    s.add_argument('--exclude-who', nargs='*', help='leave out attempts by these seats, e.g. environment-merge')
    s.add_argument('--exclude-note', help='leave out attempts whose note matches this regex, e.g. merge')
    v = sub.add_parser('val'); v.add_argument('task_dir'); v.add_argument('folder')
    a = p.parse_args()
    splithalf(a) if a.cmd == 'splithalf' else val(a)


if __name__ == '__main__':
    main()
