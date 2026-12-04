# activity.py <result dir>...: per run, when seats last scored / wrote, DONE messages, seats active in each hour (read-only)
import json, glob, os, sys, datetime
T = lambda s: datetime.datetime.fromisoformat(str(s).replace('Z', '+00:00'))
for d in sys.argv[1:]:
    L = json.load(open(d + '/launch.json')); t0 = T(L['started_at'])
    ep = json.load(open(d + '/episode.json'))
    att = [json.load(open(f)) for f in sorted(glob.glob(d + '/attempts/*.json'))]
    msgs = [json.loads(l) for l in open(d + '/room.ndjson') if l.strip()]
    seats = {a['name'] for a in ep['agents']}
    last_att, last_msg, done = {}, {}, {}
    hours = [set() for _ in range(4)]
    for a in att:
        m = (T(a['started']) - t0).total_seconds() / 60; w = a['who']
        last_att[w] = max(last_att.get(w, 0), m)
        if 0 <= m < 240: hours[int(m // 60)].add(w)
    for x in msgs:
        n = (x.get('sender') or {}).get('name'); 
        if n not in seats: continue
        m = (T(x['created_at']) - t0).total_seconds() / 60
        last_msg[n] = max(last_msg.get(n, 0), m)
        if 0 <= m < 240: hours[int(m // 60)].add(n)
        if str(x.get('content', '')).lstrip().startswith('DONE') and n not in done: done[n] = m
    act = sorted(max(last_att.get(s, 0), last_msg.get(s, 0)) for s in seats)
    print(f"{os.path.basename(d)}: ended_by {ep['ended_by']['trigger']}, attempts {len(att)}, msgs {len(msgs)}, tokens {ep['totals']['tokens']/1e6:.1f}M, "
          f"seats with an attempt or message per hour {[len(h) for h in hours]}, seats whose last sign of work is before 180 min: {sum(1 for v in act if v < 180)}, "
          f"median last sign {act[len(act)//2]:.0f} min, DONE said by {len(done)} (first at {min(done.values()) if done else '-'} min), "
          f"turns {sum(a['turns'] for a in ep['agents'])}")
