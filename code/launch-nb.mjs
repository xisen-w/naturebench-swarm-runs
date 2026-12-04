// node launch-nb.mjs <label> <task id> <seats> <minutes> [models]
//
// One NatureBench task solved by one SharedNet Room (`sharednet goal run`), on this machine:
//   - every seat is a container of the task's official image (naturebench-task-<id>:base), as root like the official
//     run, with /task/problem read-only, one shared /workspace, the machine's GPU, and the official evaluation service
//   - the default (PRESET=baseline) is the baseline team harness Xisen fixed on 2026-11-27 for NatureBench and
//     SWE-sweep alike: --loop self --rest 2m, --message-routing mentions-only --mention-gate, no roles, web search
//     off, no per-turn limit; the Room closes when every agent has said DONE and stands by it (--said-by all), or
//     at the official time limit
//   - the client is ~/nb/client and must be sharednet-client main 01becf8 or later (--loop self #94, no agent limit
//     #102, --said-by all #104); c79b8b0 has no --said-by and refuses the baseline preset's options
//   - the run is registered with the official evaluation service under its own token; the score is that
//     service's best_aggregate_improvement, written to runs/<label>/nb-result.json when the Room closes
//
// models: one model for every seat ("gpt-6-luna"), or a ratio such as "gpt-6.1-sol:1,gpt-6-luna:3"
//         (seats are dealt in that proportion, in the order given). A model named claude-* (12-03, for example
//         claude-sonnet-5-5) is a Claude Code seat signed in with ~/nb/secrets/claude-oauth-token (a subscription token,
//         chmod 600); when every seat is Claude the goal text starts from the official CLAUDE_BASE_PROMPT instead.
// Settings in the environment:
//   REST=2m          rest between a seat's own turns          LOOP=self|wake
//   ROUTING=mentions-only|mentions|broadcast                  TOPOLOGY=all|islands:<K>
//   PRESET=baseline|s1|swesweep   EFFORT=<reasoning effort>   TURN_LIMIT=<duration>   EXTRA="<more goal run options>"   DRY=1 (write the goal text, start nothing)
// Model access: see ~/nb/access.json below. Gateway = ~/nb/secrets/model.env with OPENAI_API_KEY and NB_MODEL_API (an OpenAI-compatible Responses API,
// for example the AgentPort gateway); without that file, this machine's Codex login (~/.codex/auth.json).
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createHash, randomBytes } from 'node:crypto';
import { execFileSync, spawn } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import os from 'node:os';

const kit = dirname(fileURLToPath(import.meta.url));
const NB = process.env.NB ?? join(os.homedir(), 'nb');
const client = process.env.NB_CLIENT ?? join(NB, 'client'), official = join(NB, 'NatureBench');   // NB_CLIENT: another checkout of sharednet-client, for a smoke run of a candidate
const { runCli } = await import(`${client}/packages/cli/src/cli.ts`);
const { dockerRunner } = await import(`${client}/packages/cli/src/goal-run.ts`);

const [label, task, seatsText, minutesText, modelsText = 'gpt-6-luna'] = process.argv.slice(2);
const seats = Number(seatsText), minutes = Number(minutesText);
if (!/^[a-z0-9][a-z0-9-]{2,60}$/.test(label ?? '') || !/^[A-Za-z0-9][A-Za-z0-9._-]*$/.test(task ?? '') || !Number.isInteger(seats) || seats < 1 || !Number.isInteger(minutes) || minutes < 1) {
  throw new Error('Usage: node launch-nb.mjs <label> <task id> <seats> <minutes> [models]');
}
const taskDir = join(NB, 'data', 'tasks', task), image = process.env.IMAGE ?? `naturebench-task-${task}:base`;
if (!existsSync(join(taskDir, 'metadata.json'))) throw new Error(`Task ${task} is not downloaded under ${taskDir}`);
const run = join(NB, 'runs', label), work = join(run, 'workspace'), record = join(run, 'record');
if (existsSync(run)) throw new Error(`Refusing to overwrite an existing run: ${run}`);
const sha = (value) => createHash('sha256').update(value).digest('hex');
const sh = (file, args) => execFileSync(file, args, { encoding: 'utf8' }).trim();

// The seats' models, dealt in the given proportion.
const parts = modelsText.split(',').map((part) => { const [model, weight = '1'] = part.split(':'); return { model, weight: Number(weight) }; });
if (parts.some((part) => !part.model || !Number.isInteger(part.weight) || part.weight < 1)) throw new Error('models is "model" or "model:weight,model:weight"');
const cycle = parts.flatMap((part) => Array(part.weight).fill(part.model));
const models = Array.from({ length: seats }, (_, index) => cycle[index % cycle.length]);

// How the seats reach their models. ~/nb/access.json (or ACCESS=login|gateway) decides:
//   { "access": "login", "models": { "gpt-6.1-sol": "gpt-6.2-sol" } }
// login = this machine's Codex login (~/.codex/auth.json, a subscription); gateway = the key in secrets/model.env.
// "models" renames a plan's model for this access (the gateway has no 6.2 Sol; the login has).
const accessFile = join(NB, 'access.json');
const accessConfig = existsSync(accessFile) ? JSON.parse(readFileSync(accessFile, 'utf8')) : {};
const access = process.env.ACCESS ?? accessConfig.access ?? (existsSync(join(NB, 'secrets', 'model.env')) ? 'gateway' : 'login');
if (!['login', 'gateway'].includes(access)) throw new Error('access is login or gateway');
const isClaude = (model) => model.startsWith('claude-');
const codexSeats = models.filter((model) => !isClaude(model)).length, claudeSeats = models.length - codexSeats;
const claudeTokenFile = join(NB, 'secrets', 'claude-oauth-token');
if (claudeSeats && !existsSync(claudeTokenFile)) throw new Error('claude-* seats need ~/nb/secrets/claude-oauth-token');
if (access === 'login' && codexSeats) {
  if (!existsSync(join(os.homedir(), '.codex', 'auth.json'))) throw new Error('access is login but ~/.codex/auth.json is missing');
  for (let index = 0; index < models.length; index += 1) models[index] = accessConfig.models?.[models[index]] ?? models[index];
}

// A subscription has a weekly meter. Before a run on the login, read the newest meter the earlier runs here recorded;
// when the week is used up and no credits are left, wait (touch ~/nb/RESUME to go on) instead of burning hours of
// machine time on seats that cannot call their model.
if (access === 'login' && codexSeats && !process.env.DRY) {   // the Codex meter; Claude seats have their own subscription
  // Readings from before ~/nb/METER_SINCE (an ISO time) belong to an earlier subscription window and are ignored.
  const meterSince = existsSync(join(NB, 'METER_SINCE')) ? readFileSync(join(NB, 'METER_SINCE'), 'utf8').trim() : '';
  const newestMeter = () => {
    let best = null;
    let files = [];
    try { files = sh('bash', ['-c', `ls -t ${join(NB, 'runs')}/*/record/agents/*/home/.codex/sessions/*/*/*/rollout-*.jsonl 2>/dev/null | head -24`]).split('\n').filter(Boolean); } catch { /* no earlier runs */ }
    for (const file of files) {
      for (const line of readFileSync(file, 'utf8').split('\n')) {
        if (!line.includes('"rate_limits"')) continue;
        try {
          const row = JSON.parse(line), limits = row.payload?.rate_limits;
          if (row.payload?.type === 'token_count' && limits?.primary && row.timestamp >= meterSince && (best === null || row.timestamp > best.at)) {
            best = { at: row.timestamp, used: limits.primary.used_percent, resets_at: limits.primary.resets_at ?? null, credits: Number(limits.credits?.balance ?? 0) };
          }
        } catch { /* not a record */ }
      }
    }
    return best;
  };
  const waitFile = join(NB, 'WAITING'), resumeFile = join(NB, 'RESUME');
  for (;;) {
    const meter = newestMeter();
    const spent = meter !== null && meter.used >= Number(process.env.METER_STOP ?? 97) && (meter.resets_at === null || Date.now() / 1000 < meter.resets_at);   // 2026-11-29: do not start a run that would be paid from credits (b3 spent about 19,500 credits after the week ran out)
    if (!spent || existsSync(resumeFile)) { try { execFileSync('rm', ['-f', waitFile, resumeFile]); } catch { /* nothing to remove */ } break; }
    writeFileSync(waitFile, `${new Date().toISOString()} ${label}: the Codex week is at ${meter.used}% with ${meter.credits} credits; waiting. touch ~/nb/RESUME to go on.\n`);
    await new Promise((resolve) => setTimeout(resolve, 600_000));
  }
}

// The machine, as the goal text states it.
const cpus = os.cpus().length, memoryGb = Math.round(os.totalmem() / 2 ** 30);
let gpu = 'no GPU', hasGpu = false;
try {
  const cards = sh('nvidia-smi', ['--query-gpu=name,memory.total', '--format=csv,noheader']).split('\n').filter(Boolean);
  if (cards.length) { hasGpu = true; const [name, memory] = cards[0].split(',').map((text) => text.trim()); gpu = `${cards.length === 1 ? 'one' : cards.length} ${name} GPU${cards.length === 1 ? '' : 's'} (${Math.round(parseInt(memory, 10) / 1024)} GB${cards.length === 1 ? '' : ' each'})`; }
} catch { /* a machine without a GPU */ }
if (process.env.REQUIRE_GPU && !hasGpu) throw new Error('REQUIRE_GPU is set and this machine has no GPU');

const service = 'http://localhost:8321', seatService = 'http://host.docker.internal:8321';
const token = randomBytes(24).toString('hex');
mkdirSync(work, { recursive: true }); mkdirSync(record, { recursive: true });
execFileSync('chmod', ['777', work]);
// MACHINE_AGENTS (series c1): all agents on this machine when several separate runs share it; the goal text says so and
// the memory ceiling below is computed from it. Unset = this run is alone on the machine (the baseline).
const machineAgents = Number(process.env.MACHINE_AGENTS ?? seats);
if (!Number.isInteger(machineAgents) || machineAgents < seats) throw new Error('MACHINE_AGENTS is a whole number, at least the seats of this run');
// HARNESS=units (series c1, opt-in): the task's units as JSON for the seats' tools and the environment process.
// HARNESS=board: the same tools and board, but the environment never merges, submits or installs anything (h16-r1 was
// judged invalid because the environment's test-best merge took units the seats had flagged as test-tuned).
const HARNESS = process.env.HARNESS ?? '';
if (!['', 'units', 'board'].includes(HARNESS)) throw new Error('HARNESS is empty, units or board');
let unitNames = [];
let noVal = false;   // HARNESS=board on a task without a labelled validation split (units.json validation null): no nb-val line
if (HARNESS) {
  mkdirSync(join(run, 'harness'), { recursive: true });
  const unitsJson = sh(join(NB, 'conda', 'envs', 'naturebench', 'bin', 'python'), [join(kit, 'harness', 'make-units.py'), taskDir]);
  writeFileSync(join(run, 'harness', 'units.json'), unitsJson + '\n');
  unitNames = Object.keys(JSON.parse(unitsJson).units);
  noVal = Object.values(JSON.parse(unitsJson).units).every((u) => !u.validation);
}
const goal = sh('python3', [join(kit, 'make-goal.py'), '--repo', official, '--seats', String(seats), '--minutes', String(minutes), '--url', seatService, '--token', token,
  '--cpus', String(cpus), '--memory-gb', String(memoryGb), '--gpu', gpu, ...(machineAgents > seats ? ['--others', String(machineAgents - seats)] : []),
  ...(HARNESS ? ['--harness', HARNESS, '--units', unitNames.join(','), ...(HARNESS === 'board' && noVal ? ['--no-val'] : [])] : []),
  ...(codexSeats === 0 ? ['--prompt', 'claude'] : [])]) + '\n';
writeFileSync(join(run, 'goal.txt'), goal);
if (process.env.DRY) { console.log('DRY', label, sha(goal.replaceAll(token, 'TOKEN'))); process.exit(0); }

// Register the run with the official evaluation service: it scores <out_dir>/workspace/output and appends to <out_dir>/submissions.jsonl.
const control = readFileSync(join(official, 'eval_logs', 'eval_control_token'), 'utf8').trim();
const post = async (path, body) => {
  const response = await fetch(service + path, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-NatureBench-Control-Token': control }, body: JSON.stringify(body) });
  return { status: response.status, body: await response.json().catch(() => null) };
};
const registered = await post('/register', { task_name: task, data_dir: taskDir, timeout: minutes * 60, out_dir: run, batch_name: label, eval_token: token, force: true });
if (registered.status !== 200) throw new Error(`The evaluation service refused the run: ${registered.status} ${JSON.stringify(registered.body)}`);

// Model access.
const env = { ...process.env, SHAREDNET_WAKE: 'off', CODEX_SESSION_ID: `naturebench-${label}` };
for (const key of ['OPENAI_API_KEY', 'OPENROUTER_API_KEY', 'JUDGE_API_KEY', 'ANTHROPIC_API_KEY', 'SHAREDNET_API_KEY', 'NB_MODEL_API']) delete env[key];
let modelApi = null;
const secrets = join(NB, 'secrets', 'model.env');
if (access === 'gateway' && existsSync(secrets)) {
  for (const line of readFileSync(secrets, 'utf8').split('\n')) {
    const match = line.match(/^\s*([A-Z_]+)=(.*)$/);
    if (match && match[1] === 'OPENAI_API_KEY') env.OPENAI_API_KEY = match[2].trim();
    if (match && match[1] === 'NB_MODEL_API') modelApi = match[2].trim();
  }
}
if (claudeSeats) env.CLAUDE_CODE_OAUTH_TOKEN = readFileSync(claudeTokenFile, 'utf8').trim();

// What every seat container gets on top of what goal run gives it.
const imagePath = sh('docker', ['image', 'inspect', '-f', '{{range .Config.Env}}{{println .}}{{end}}', image]).split('\n').find((line) => line.startsWith('PATH='))?.slice(5)
  ?? '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin';
const seatMemory = `${Math.max(8, Math.min(Math.floor(memoryGb * 0.9), Math.floor(memoryGb * 1.8 / machineAgents)))}g`;   // a ceiling per seat, not a share: the sum may exceed the machine
const raw = dockerRunner(env);
const docker = (args, options) => raw(args[0] === 'run'
  ? ['run',
    ...(hasGpu ? ['--gpus', 'all'] : []),
    '--memory', seatMemory, '--oom-score-adj', '500',
    '--label', 'owner=xisen', '--label', 'experiment=naturebench', '--label', `nb-run=${label}`,
    '--volume', `${taskDir}/problem:/task/problem:ro`,
    '--volume', `${join(NB, 'node', 'bin', 'node')}:/opt/node24/node:ro`,
    ...(HARNESS
      ? ['--volume', `${join(kit, 'harness', 'nb-eval')}:/usr/local/bin/nb-eval:ro`, '--volume', `${join(kit, 'harness', 'nb-val')}:/usr/local/bin/nb-val:ro`,
        '--volume', `${join(kit, 'harness', 'nb-board')}:/usr/local/bin/nb-board:ro`, '--volume', `${join(run, 'harness')}:/opt/nbh:ro`,
        '-e', `NB_SEAT=${String(args[args.indexOf('--name') + 1] ?? '').replace(/^sharednet-goal-rom_[A-Za-z0-9]+-/, '')}`]
      : ['--volume', `${join(kit, 'nb-eval')}:/usr/local/bin/nb-eval:ro`]),
    // Claude Code refuses --dangerously-skip-permissions as root unless it is told it runs in a sandbox (the seat container).
    ...(claudeSeats ? ['-e', 'IS_SANDBOX=1'] : []),
    '-e', `PATH=/opt/node24:${imagePath}`,
    '-e', `EVAL_SERVICE_URL=${seatService}`, '-e', `NB_EVAL_TOKEN=${token}`,
    ...args.slice(1)]
  : args, options);

let started = '';
if (await runCli(['session', 'start', '--runtime', 'codex', '--new', '--json'], { env, cwd: run, stdout: (text) => { started += text; }, stderr: (text) => appendFileSync(join(run, 'runner.log'), text) })) throw new Error('The owner session could not be started');
const owner = JSON.parse(started);
// PRESET=swesweep is the setting Chenyu's SWE-sweep runs use (Room rom_uU9EJvrb7L, message 3): no own loop, a runner
// probe every 2 minutes instead, the mention gate, xhigh effort, and the Room also ends when someone says DONE.
// PRESET=baseline (default) is the fixed baseline team harness. PRESET=s1 is the earlier draft of it: time alone ends
// the Room and there is no mention gate.
const preset = process.env.PRESET ?? 'baseline';
if (!['baseline', 's1', 'swesweep'].includes(preset)) throw new Error('PRESET is baseline, s1 or swesweep');
const baseline = preset === 'baseline';
const sweep = preset === 'swesweep';
const LOOP = process.env.LOOP ?? (sweep ? 'wake' : 'self'), REST = process.env.REST ?? '2m', ROUTING = process.env.ROUTING ?? 'mentions-only';
const EFFORT = process.env.EFFORT ?? (sweep ? 'xhigh' : '');
const args = ['--session', owner.session_id, 'goal', 'run', join(run, 'goal.txt'), '--type', 'board',
  ...models.flatMap((model) => ['--agent', isClaude(model) ? `claude-code:${model}` : `codex:${model}`]),
  '--workspace', work, '--out', record, '--name', `xisen/naturebench/${label}`, '--image', image, '--agent-user', 'root',
  '--loop', LOOP, ...(LOOP === 'self' ? ['--rest', REST] : []),
  '--message-routing', ROUTING, '--web-search', 'off',
  ...(process.env.TURN_LIMIT ? ['--turn-limit', process.env.TURN_LIMIT] : []),   // unset = no per-turn limit (client #98)
  ...(process.env.TOPOLOGY ? ['--topology', process.env.TOPOLOGY] : []),
  ...(EFFORT ? ['--reasoning-effort', EFFORT] : []),
  // A message that starts with DONE is a claim; plain text would match DONE anywhere in a message.
  ...(baseline ? ['--mention-gate', '--until', 'said: /^DONE\\b/', '--said-by', 'all'] : []),
  ...(sweep ? ['--mention-gate', '--probe', "echo '2 minutes have passed.'", '--probe-every', '2m', '--until', 'said: DONE'] : []),
  ...(modelApi ? ['--model-api', modelApi] : []),
  ...(process.env.EXTRA ? process.env.EXTRA.split(/\s+/).filter(Boolean) : []),
  '--until', `after ${minutes}m`, '--json'];
const launch = { started_at: new Date().toISOString(), label, task, seats, minutes, models, loop: LOOP, rest: REST, routing: ROUTING, topology: process.env.TOPOLOGY ?? 'all',
  preset, effort: EFFORT || 'default', machine_agents: machineAgents, harness: HARNESS || 'none', access, model_api: codexSeats ? (modelApi ?? 'codex login') : 'none', claude_auth: claudeSeats ? 'oauth token (~/nb/secrets/claude-oauth-token)' : 'none', prompt: codexSeats ? 'codex' : 'claude', image, machine: { host: os.hostname(), cpus, memory_gb: memoryGb, gpu }, seat_memory_ceiling: seatMemory,
  goal_sha256_without_token: sha(goal.replaceAll(token, 'TOKEN')), official_commit: sh('git', ['-C', official, 'rev-parse', 'HEAD']),
  client_commit: existsSync(join(client, 'COMMIT')) ? readFileSync(join(client, 'COMMIT'), 'utf8').trim() : 'unknown', args };
writeFileSync(join(run, 'launch.json'), `${JSON.stringify(launch, null, 2)}\n`);
writeFileSync(join(run, 'eval_token.txt'), `${token}\n`, { mode: 0o600 });

// The machine's load during the run, one line every 30 s.
const sampler = spawn('bash', ['-c', `while :; do echo "$(date -u +%FT%TZ),$(cut -d' ' -f1 /proc/loadavg),$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo),$(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d ' ')"; sleep 30; done >> '${join(run, 'machine.csv')}'`], { stdio: 'ignore', detached: true });
sampler.unref();

await post('/start_timer', { task_name: task, batch_name: label });
// The environment process of HARNESS=units: board, merge, install of the merged run.py (kit/harness/nb-envd.py).
if (HARNESS) spawn('python3', [join(kit, 'harness', 'nb-envd.py'), run, join(run, 'harness', 'units.json')],
  { stdio: 'ignore', detached: true, env: { ...process.env, NB_ENVD_MERGE: HARNESS === 'units' ? '1' : '0' } }).unref();
console.log('START', label, task, `${seats} seats`, `${minutes} min`, modelsText);
const code = await runCli(args, { env, cwd: run, cliEntry: join(client, 'packages/cli/src/main.ts'), docker, stdout: (text) => appendFileSync(join(run, 'result.json'), text), stderr: (text) => appendFileSync(join(run, 'runner.log'), text) });
try { process.kill(-sampler.pid); } catch { /* already gone */ }

// The score, as the official service has it.
let best = null;
try { best = await (await fetch(`${service}/best_score?eval_token=${token}`)).json(); } catch (error) { best = { error: String(error) }; }
const attempts = existsSync(join(run, 'submissions.jsonl')) ? readFileSync(join(run, 'submissions.jsonl'), 'utf8').split('\n').filter(Boolean).length : 0;
writeFileSync(join(run, 'nb-result.json'), `${JSON.stringify({ label, task, seats, minutes, models: modelsText, exit_code: code, ended_at: new Date().toISOString(), attempts_recorded: attempts,
  best_aggregate_improvement: best?.best_aggregate_improvement ?? null, best }, null, 2)}\n`);
console.log('END', label, code, 'best', best?.best_aggregate_improvement ?? null, 'attempts', attempts);
process.exitCode = code;
