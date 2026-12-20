"""Build a compact summary from six completed, independently written screen files."""
from pathlib import Path
from collections import defaultdict
import csv,json,statistics
results=[]
for fl,exp,scale in [('FL144',16,[93,47]),('FL174',25,[91,46]),('FL218',4,[107,53])]:
    item={'FL':fl,'EXP':exp,'expected_geometry_128px':scale}
    for mode in ['targeted','scale']:
        path=Path(f'{fl}_EXP{exp}_{mode}_screen.csv')
        with path.open() as f: rows=list(csv.DictReader(f))
        tabs=defaultdict(list)
        for r in rows: tabs[r['springer_png']].append(r)
        assert len(tabs)==10 and all(len(v)==len(rows)//10 for v in tabs.values())
        cand=[x for x in rows if x['is_control']=='False']
        cont=[x for x in rows if x['is_control']=='True']
        score=lambda x:float(x['edge_ncc'])
        item[mode]={'target_frames':len(set(x['source_frame'] for x in cand)),
            'control_frames':len(set(x['source_frame'] for x in cont)),
            'reference_pngs':len(tabs),'comparison_count':len(rows),
            'target_best_ncc':max(map(score,cand)), 'control_best_ncc':max(map(score,cont)),
            'target_median_best_ncc':statistics.median(max(score(x) for x in v if x['is_control']=='False') for v in tabs.values())}
    results.append(item)
audit=json.loads(Path('plif_record_audit.json').read_text())
assert audit['record_count']==35
Path('overlap_actual_summary.json').write_text(json.dumps({'PLIF_MD5':audit['md5'],'record_count':35,'pairs':results,'same_frame_matches_verified':0},indent=2)+'\n')
for d in results: print(d)
