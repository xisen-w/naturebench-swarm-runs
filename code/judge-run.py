#!/usr/bin/env python3
"""judge-run.py <label> [<label> ...]: the official NatureBench validity judge on runs made by launch-nb.mjs.

Run it in the naturebench conda environment. The judge is the official code (judge.py, unchanged). What this adds is
the transcript: the official run has one Codex session, a team has one per seat, so every seat's session records are
merged in time order into <run>/.codex_state/sessions/rollout-team.jsonl, the place the official Codex adapter reads.
Claude Code seats (12-03, models claude-*): their ~/.claude/projects/**/*.jsonl records are merged the same way into
<run>/.claude_state/projects/team/team.jsonl and the judge runs with agent_name='claude' (the official Claude adapter).
Model and key come from ~/nb/secrets/judge.env (JUDGE_MODEL, JUDGE_API_KEY, JUDGE_OPENAI_BASE_URL), or the environment.
The verdict goes to <run>/judge_verdict.json and into nb-result.json.
"""
import glob
import json
import os
import sys
from pathlib import Path

NB = Path(os.environ.get('NB', Path.home() / 'nb'))
env_file = NB / 'secrets' / 'judge.env'
if env_file.exists():
    for line in env_file.read_text().splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            key, value = line.split('=', 1)
            os.environ.setdefault(key.strip(), value.strip())
sys.path.insert(0, str(NB / 'NatureBench'))
from judge import judge_task_v2  # noqa: E402

for label in sys.argv[1:]:
    run = NB / 'runs' / label
    launch = json.loads((run / 'launch.json').read_text())
    task = launch['task']
    claude = all(str(model).startswith('claude-') for model in launch.get('models') or [])
    pattern = ('.claude', 'projects', '**', '*.jsonl') if claude else ('.codex', 'sessions', '**', 'rollout-*.jsonl')
    records = []
    for path in glob.glob(str(run.joinpath('record', 'agents', '*', 'home', *pattern)), recursive=True):
        seat = Path(path).relative_to(run / 'record' / 'agents').parts[0]
        with open(path, encoding='utf-8', errors='replace') as handle:
            for line in handle:
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(record, dict):
                    record['seat'] = seat
                    records.append(record)
    records.sort(key=lambda record: str(record.get('timestamp', '')))
    target = run / ('.claude_state/projects/team' if claude else '.codex_state/sessions')
    target.mkdir(parents=True, exist_ok=True)
    with open(target / ('team.jsonl' if claude else 'rollout-team.jsonl'), 'w', encoding='utf-8') as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + '\n')
    verdict = judge_task_v2(task, run, NB / 'data' / 'tasks' / task / 'problem', agent_name='claude' if claude else 'codex')
    (run / 'judge_verdict.json').write_text(json.dumps(verdict, indent=1, ensure_ascii=False) + '\n')
    result_path = run / 'nb-result.json'
    if result_path.exists():
        result = json.loads(result_path.read_text())
        result['judge'] = verdict
        result['transcript_records'] = len(records)
        result_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(label, 'valid' if verdict.get('is_valid') is True else 'invalid' if verdict.get('is_valid') is False else 'judge error', '|', str(verdict.get('reason'))[:300])
