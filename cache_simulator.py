"""EE 462: fully associative, demand-filled cache replacement simulation."""
import csv
import random
from collections import deque, defaultdict
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

CAPACITIES = (2, 4, 8, 16)
POLICIES = ('FIFO', 'LRU', 'OPT')
N = 10000
HIT_TIME = 1
MISS_PENALTY = 100
SEED = 462
OUT = Path(__file__).resolve().parent / 'results'

def workloads():
    rng = random.Random(SEED)
    return {
        'Repeated loop': [i % 8 for i in range(N)],
        'Sequential scan': list(range(N)),
        'Mixed': [rng.randrange(8) if rng.random() < .8 else rng.randrange(8, 64) for _ in range(N)]
    }

def simulate(trace, capacity, policy):
    if capacity <= 0 or policy not in POLICIES or not trace:
        raise ValueError('Positive capacity, nonempty trace and valid policy required')
    cache = {}  # insertion-ordered dictionary; keys are block IDs
    future = defaultdict(deque)
    if policy == 'OPT':
        for i, block in enumerate(trace):
            future[block].append(i)
    hits = 0
    for i, block in enumerate(trace):
        if policy == 'OPT':
            future[block].popleft()
        if block in cache:
            hits += 1
            if policy == 'LRU':
                del cache[block]
                cache[block] = None
        else:
            if len(cache) == capacity:
                if policy == 'OPT':
                    victim = max(cache, key=lambda b: future[b][0] if future[b] else float('inf'))
                else:
                    victim = next(iter(cache))
                del cache[victim]
            cache[block] = None
        assert len(cache) <= capacity
    misses = len(trace) - hits
    return dict(accesses=len(trace), hits=hits, misses=misses,
                hit_rate_pct=100*hits/len(trace), miss_rate_pct=100*misses/len(trace),
                amat_cycles=HIT_TIME + MISS_PENALTY*misses/len(trace))

def self_test():
    trace = [1, 2, 1, 3, 1]
    assert [simulate(trace, 2, p)['hits'] for p in POLICIES] == [1, 2, 2]
    for p in POLICIES:
        assert simulate([0]*10, 2, p)['hits'] == 9
        assert simulate(list(range(10)), 2, p)['misses'] == 10
        assert simulate([0,1]*5, 2, p)['hits'] == 8

def main():
    self_test()
    OUT.mkdir(exist_ok=True)
    rows = []
    for name, trace in workloads().items():
        for cap in CAPACITIES:
            for policy in POLICIES:
                rows.append(dict(workload=name, capacity_blocks=cap, policy=policy, **simulate(trace, cap, policy)))
            assert rows[-1]['hits'] >= max(rows[-2]['hits'], rows[-3]['hits'])
    with (OUT/'cache_results.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    def plot(name, metric, ylabel, filename):
        fig, ax = plt.subplots(figsize=(8,4.8))
        for p, marker, style in zip(POLICIES, ('o','s','^'), ('-', '--', ':')):
            selected = [r for r in rows if r['workload']==name and r['policy']==p]
            ax.plot(CAPACITIES, [r[metric] for r in selected], marker=marker, linestyle=style, label=p, linewidth=2)
        ax.set(title=name, xlabel='Cache capacity (blocks)', ylabel=ylabel, xticks=CAPACITIES)
        if metric=='hit_rate_pct': ax.set_ylim(-3,103)
        ax.grid(alpha=.25); ax.legend(); fig.tight_layout(); fig.savefig(OUT/filename,dpi=180); plt.close(fig)
    for i, name in enumerate(workloads(),1):
        plot(name,'hit_rate_pct','Hit rate (%)',f'figure_{i}_hit_rate.png')
    plot('Mixed','amat_cycles','AMAT (cycles)','figure_4_amat.png')
    summary = []
    for p in POLICIES:
        selected = [r for r in rows if r['policy']==p]
        summary.append(dict(policy=p, mean_hit_rate_pct=sum(r['hit_rate_pct'] for r in selected)/len(selected), mean_amat_cycles=sum(r['amat_cycles'] for r in selected)/len(selected)))
    with (OUT/'policy_summary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(summary[0])); writer.writeheader(); writer.writerows(summary)
    fig,ax=plt.subplots(figsize=(7,4.5)); bars=ax.bar(POLICIES,[r['mean_hit_rate_pct'] for r in summary]); ax.bar_label(bars,fmt='%.2f%%'); ax.set(title='Mean hit rate across 12 configurations per policy',ylabel='Mean hit rate (%)',ylim=(0,100)); fig.tight_layout(); fig.savefig(OUT/'figure_5_policy_comparison.png',dpi=180); plt.close(fig)
    for r in rows:
        print(f"{r['workload']:15} {r['capacity_blocks']:2} {r['policy']:4} hit={r['hit_rate_pct']:6.2f}% AMAT={r['amat_cycles']:6.2f}")
    print(f'Passed self-tests; {len(rows)} experiments saved to {OUT}')

if __name__ == '__main__':
    main()
