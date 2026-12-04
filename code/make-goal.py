#!/usr/bin/env python3
"""Writes the goal text of one NatureBench run.

The first part is the official NatureBench prompt for Codex (CODEX_BASE_PROMPT in agent/codex.py, read with ast, never
imported), word for word, without its "Session Rules" block (that block is for one-shot `codex exec`; here the runner
keeps the seat going). The second part states what differs from the official single-agent run: the team, the shared
machine, and that evaluations go through `nb-eval`. The same text for every team size except the team sentences.
How seats wake each other is not said here: the runner states its own loop and routing rules to every seat.
"""
import argparse
import ast
import re
import sys

p = argparse.ArgumentParser()
p.add_argument('--repo', required=True)
p.add_argument('--seats', type=int, required=True)
p.add_argument('--minutes', type=int, required=True)
p.add_argument('--url', required=True)
p.add_argument('--token', required=True)
p.add_argument('--cpus', type=int, required=True)
p.add_argument('--memory-gb', type=int, required=True)
p.add_argument('--gpu', required=True, help='for example "one NVIDIA L4 GPU (24 GB)" or "no GPU"')
p.add_argument('--harness', default='', help='"units" = series c1 harness: unit board, merge by the environment, nb-val; "board" = the same without the merge; empty = the baseline text')
p.add_argument('--units', default='', help='comma-separated unit names, with --harness units')
p.add_argument('--no-val', action='store_true', help='with --harness board: the task has no labelled validation split, so no nb-val line')
p.add_argument('--prompt', choices=['codex', 'claude'], default='codex', help='which official base prompt: CODEX_BASE_PROMPT (agent/codex.py, default) or CLAUDE_BASE_PROMPT (agent/claude.py) for Claude Code seats')
p.add_argument('--others', type=int, default=0, help='agents of other, separate runs on the same machine (series c1); 0 = the baseline text')
a = p.parse_args()

source, name = ('agent/claude.py', 'CLAUDE_BASE_PROMPT') if a.prompt == 'claude' else ('agent/codex.py', 'CODEX_BASE_PROMPT')
tree = ast.parse(open(f'{a.repo}/{source}', encoding='utf-8').read())
base = None
for node in tree.body:
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
        base = ast.literal_eval(node.value)
if base is None:
    sys.exit(f'{name} not found')
base = re.sub(r'^# Session Rules.*?(?=\n# Role & Objective)', '', base, count=1, flags=re.S).lstrip('\n')
official = base.format(eval_service_url=a.url, eval_token=a.token, time_limit_minutes=a.minutes)

n = a.seats
alone = n == 1
team = ('You work alone on this task.' if alone else
        f'You are one of {n} agents working on this task as one team, in one Room. Nobody has been given a role and there is no plan: '
        'read what the others have said, decide among yourselves who does what, and do not repeat work a teammate already did.')
shared = 'yours alone' if alone else f'shared by all {n} agents'
whoever = '' if alone else ', whoever made them'
machine_users = shared if a.others == 0 else (
    (f'shared with {a.others} other agents' if alone else f'shared by all {n} agents and by {a.others} other agents') +
    ' who work on the same task separately, in their own rooms and folders; you cannot see their work or talk to them')
extra = f"""
# This run: the team, the machine, and how to evaluate
{team}
- `/workspace` is one folder, {shared}. There is one evaluation token, and the score of the run is the best `aggregate_improvement` over all evaluations made during the run{whoever}.
- The Evaluation Service reads the single folder `/workspace/output`. Do not write predictions into it yourself and do not call `/evaluate` with curl. Use the command `nb-eval` instead; it replaces the curl call shown above:
      nb-eval <folder with your prediction files> "one line saying what this attempt is"
  First write the predictions into a folder of your own, for example by running your code with `OUTPUT_DIR=/workspace/work/<your name>/output`. `nb-eval` waits for its turn, copies that folder to `/workspace/output`, calls `/evaluate` and prints the JSON answer. Every attempt, with its answer and a copy of its files, is kept in `/workspace/.nb/attempts/` and can be read by everyone.
- When the run closes, `/workspace/run.py` must be the entry point that reproduces the best attempt: the judge reads the code behind the best score.
- The machine has {a.cpus} CPU cores, {a.memory_gb} GB of memory and {a.gpu}, {machine_users}. Nothing schedules them for you; `nvidia-smi` and `top` show what is in use.
- The run closes {a.minutes} minutes after it started, by the clock on the wall. `/time_remaining` can show a little more, because the service stops its own clock while it evaluates; plan by the wall clock. Use the time: the run ends earlier only if every agent agrees it is finished (the runner states that rule).
- Web search is off. The rules under "Scientific Validity" apply to every agent.
"""
if a.harness == 'units':
    names = [u for u in a.units.split(',') if u]
    extra += f"""
# This run: units, the board and the merge (the environment)
The task is scored per unit ({len(names)} units: {', '.join(names)}); `aggregate_improvement` is their mean. In this run the environment adds the units up:
- The score of the run is the merged set: for each unit, the predictions of the attempt that scored best on that unit, whoever made it. Every few minutes the environment assembles that set in `/workspace/.nb/merged/` and, when it beats the best single attempt, scores it with `nb-eval` as `environment-merge`. An attempt that improves one unit counts even if its other units are worse.
- `nb-eval <folder> "note" [<code folder>]` also keeps the source files of `<code folder>` (default: the folder above `<folder>`) with the attempt, so each unit's predictions can be rebuilt from the code that made them. Keep an entry point `run.py` in your code folder that writes your predictions under `$OUTPUT_DIR`. Ten minutes before the end, if the merged set is the best attempt, the environment installs `/workspace/.nb/merged/run.py` (it runs each source attempt's own `run.py` and takes each unit from its source) as `/workspace/run.py`, and keeps the previous file as `/workspace/run_team.py`.
- `nb-val <folder>` scores predictions for the validation molecules (`/task/problem/data/<unit>/valid.csv`, files `<folder>/<unit>/output.csv`) per unit, at once, without the lock and without the test set. Use it as often as you like.
- `nb-board` shows the unit board (`/workspace/.nb/board.md`, rewritten every minute): per unit the best test and validation scores and who made them, who works on it, and the units nobody works on. `nb-board claim <unit> "<approach>"` and `nb-board release <unit>` tell the others what you work on; a claim is a note, not a lock.
"""
if a.harness == 'board':
    names = [u for u in a.units.split(',') if u]
    VAL_LINE = '' if a.no_val else ('- `nb-val <folder>` scores predictions for the validation molecules (`/task/problem/data/<unit>/valid.csv`, files `<folder>/<unit>/output.csv`) per unit, at once, without the lock and without the test set. Use it as often as you like.\n')
    BOARD_SCORES = 'the best test score and who made it' if a.no_val else 'the best test and validation scores and who made them'
    extra += f"""
# This run: units and the board
The task is scored per unit ({len(names)} units: {', '.join(names)}); `aggregate_improvement` is their mean. Each unit's best predictions can come from a different attempt.
- `nb-eval <folder> "note" [<code folder>]` also keeps the source files of `<code folder>` (default: the folder above `<folder>`) with the attempt in `/workspace/.nb/code/<attempt>/`, so each unit's predictions can be rebuilt from the code that made them.
{VAL_LINE}- `nb-board` shows the unit board (`/workspace/.nb/board.md`, rewritten every minute): per unit {BOARD_SCORES}, who works on it, and the units nobody works on. `nb-board claim <unit> "<approach>"` and `nb-board release <unit>` tell the others what you work on; a claim is a note, not a lock.
"""
sys.stdout.write(official.rstrip('\n') + '\n' + extra)
