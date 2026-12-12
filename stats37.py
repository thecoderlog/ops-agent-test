"""stats37.py <captures/runs>: the numbers RECORD.md and facts.md use, from episodes/NN/episode.json + GRADES.json.
Breaks 1-10 only (00 = probe, NN-tryK = earlier tries, both left out). Prints markdown."""
import json, os, re, statistics, sys

root = sys.argv[1]
G = json.load(open(os.path.join(root, 'GRADES.json')))
eps = []
for n in sorted(os.listdir(os.path.join(root, 'episodes'))):
    p = os.path.join(root, 'episodes', n, 'episode.json')
    if re.fullmatch(r'\d\d', n) and n != '00' and os.path.exists(p):
        eps.append((n, json.load(open(p))))
PRICE = 0.0083 * 3600


def answer_min(n, r):
    """Claude Code's minutes to its answer: when its ROOT CAUSE line first appeared. Two break-2 runs kept going for
    about four more minutes, waiting on a log download they had started in the background; the run's end would count
    that wait."""
    p = os.path.join(root, 'episodes', n, f"B{r['k']}", 'events.jsonl')
    try:
        for line in open(p):
            d = json.loads(line)
            e = d['e']
            if e.get('type') == 'assistant':
                for c in (e.get('message') or {}).get('content') or []:
                    if c.get('type') == 'text' and 'ROOT CAUSE' in (c.get('text') or ''):
                        return min(round(d['t'] / 60, 2), r.get('minutes_run') or 1e9)
    except OSError:
        pass
    return r.get('minutes_run')
med = lambda xs: round(statistics.median(xs), 2) if xs else None
A_rc, B_min, B_usd, A_h, rows = [], [], [], 0.0, []
score = {'A': {}, 'B': {}}
pass3 = {'A': 0, 'B': 0}
for n, e in eps:
    g = G.get(n, {})
    a = [o.get('minutes_to_root_cause') for o in e.get('ops', [])]
    b = [answer_min(n, r) for r in e.get('cc', [])]
    usd = [((r.get('result') or {}).get('total_cost_usd') or 0) for r in e.get('cc', [])]
    h = e.get('ops_investigation_hours') or 0
    A_rc += [x for x in a if x is not None]; B_min += [x for x in b if x is not None]; B_usd += usd; A_h += h
    for side in 'AB':
        for v in g.get(side, []):
            score[side][v] = score[side].get(v, 0) + 1
        if g.get(side) and all(v == 'right' for v in g[side]):
            pass3[side] += 1
    rows.append(f"| {e['break']} | {e['name']} | {e.get('alarm')} {e.get('alarm_after_s')} s | "
                f"{' / '.join(str(x) if x is not None else '-' for x in a)} (med {med([x for x in a if x is not None])}) | "
                f"{' / '.join(str(x) for x in b)} (med {med(b)}) | {' '.join(g.get('A', ['?']))} | {' '.join(g.get('B', ['?']))} | "
                f"{h:.3f} h = ${h * PRICE:.2f} | ${sum(usd):.2f} |")
nA = sum(len(e.get('ops', [])) for _, e in eps); nB = sum(len(e.get('cc', [])) for _, e in eps)
print('| # | break | alarm, after the change | Ops Agent min to root cause | Claude Code min to answer | grade A | grade B | Ops hours (3 runs) | Claude list $ (3 runs) |')
print('|---|---|---|---|---|---|---|---|---|')
print('\n'.join(rows))
print()
print(f"breaks: {len(eps)}; runs A {nA}, B {nB}")
print(f"grades A {score['A']}, B {score['B']}; Pass^3 (all 3 right) A {pass3['A']}/{len(eps)}, B {pass3['B']}/{len(eps)}")
print(f"median minutes: Ops Agent to root cause {med(A_rc)} (n={len(A_rc)}), Claude Code to answer {med(B_min)} (n={len(B_min)})")
print(f"faster per break (median): " + ', '.join(
    f"{e['break']}:{'A' if med([o['minutes_to_root_cause'] for o in e['ops'] if o.get('minutes_to_root_cause') is not None]) < med([answer_min(n, r) for r in e['cc']]) else 'B'}"
    for n, e in eps))
print(f"Ops hours {A_h:.4f} = ${A_h * PRICE:.2f} list; per run {A_h / nA * 60:.2f} min = ${A_h * PRICE / nA:.2f}")
print(f"Claude Code list $ {sum(B_usd):.2f}; per run mean ${sum(B_usd) / nB:.2f}, median ${statistics.median(B_usd):.2f}")
