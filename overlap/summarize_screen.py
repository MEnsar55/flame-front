"""Describe targeted registration scores without inferring identities."""
import csv,json,statistics
from collections import defaultdict
from pathlib import Path
out={}
for f in sorted(Path(".").glob("*_targeted_screen.csv")):
    q=defaultdict(list)
    with f.open() as h:
        for r in csv.DictReader(h):
            q[r['springer_png']].append(r)
    stats=[]
    for ref, rows in q.items():
        c=[x for x in rows if x['is_control']=='True']
        t=[x for x in rows if x['is_control']=='False']
        if not t: continue
        x=t[0]
        stats.append(dict(ref=ref,best_target_ncc=float(x['edge_ncc']),source_frame=int(x['source_frame']),
           geometry=[int(x[k]) for k in ("flip_mask","x","y","w","h")],
           best_control_ncc=float(c[0]['edge_ncc']) if c else None))
    out[f.name]={'candidate_positions':len(set((r['stack_position']) for rs in q.values() for r in rs)),
        'target_max':max(s['best_target_ncc'] for s in stats),
        'target_median':statistics.median(s['best_target_ncc'] for s in stats),
        'control_max':max((s['best_control_ncc'] for s in stats if s['best_control_ncc'] is not None),default=None),
        'cases':stats}
Path('targeted_screen_summary.json').write_text(json.dumps(out,indent=2)+'\n')
for k,v in out.items(): print(k,{x:y for x,y in v.items() if x!='cases'})
