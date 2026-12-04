#!/usr/bin/env python3
"""make-units.py <task dir>: the task's scored units as JSON (series c1, harness "units").

Reads the task's own evaluator (evaluation/evaluator.py: instance names, target columns, metric) and the service's
primary-metric table from metadata.json (SOTA value and direction). Nothing about the test set is written: the seats get
this file, and it holds only what the task README already states.
"""
import importlib.util, json, os, sys
from pathlib import Path
task = Path(sys.argv[1])
nb = Path(os.environ.get('NB', Path.home() / 'nb'))
sys.path.insert(0, str(nb / 'NatureBench'))
import eval_service as service  # noqa: E402
os.environ.setdefault('OUTPUT_DIR', '/nonexistent')
spec = importlib.util.spec_from_file_location('task_evaluator', task / 'evaluation' / 'evaluator.py')
ev = importlib.util.module_from_spec(spec); spec.loader.exec_module(ev)
table, _ = service._get_per_instance_primaries(task / 'metadata.json')
units = {}
for name in ev.INSTANCES:
    if name not in table:
        continue
    if name in getattr(ev, 'CLASSIFICATION_INSTANCES', {}):
        kind, targets, metric = 'classification', ev.CLASSIFICATION_INSTANCES[name], 'ROC-AUC (%)'
    elif name in getattr(ev, 'REGRESSION_INSTANCES', {}):
        info = ev.REGRESSION_INSTANCES[name]
        kind, targets, metric = 'regression', info['targets'], info['metric']
    else:   # any other task (12-03): the unit is the instance folder; metric as metadata.json names it; no validation tool
        units[name] = {'kind': 'instance', 'targets': [], 'metric': table[name].get('metric', ''), 'higher_is_better': table[name]['higher_is_better'],
                       'sota': table[name]['sota'], 'output': f'{name}/', 'validation': None}
        continue
    units[name] = {'kind': kind, 'targets': targets, 'metric': metric, 'higher_is_better': table[name]['higher_is_better'],
                   'sota': table[name]['sota'], 'output': f'{name}/output.csv', 'validation': f'/task/problem/data/{name}/valid.csv'}
print(json.dumps({'task': task.name, 'units': units}, indent=1))
