from pathlib import Path
from collections import defaultdict, Counter
import re, math
for path in Path(__file__).parent.glob('*.msh'):
    pts=[None]; edges=defaultdict(list); zones=Counter(); declared={}; types=[]
    with path.open() as f:
        for line in f:
            m=re.match(r'\((10|12|13) \(([^)]+)\)(\(?)',line)
            if not m: continue
            kind=int(m[1]); vals=[int(v,16) for v in m[2].split()]; zid,lo,hi=vals[:3]
            if zid==0: declared[kind]=hi; continue
            if not m[3]: continue
            for row in f:
                if row.strip()=='))': break
                if kind==10: pts.append(tuple(map(float,row.split())))
                elif kind==12: types.extend(map(int,row.split()))
                else:
                    a,b,c,d=map(lambda x:int(x,16),row.split()); assert a!=b and c>0 and c!=d
                    edges[c].append((a,b)); zones[zid]+=1
                    if d: edges[d].append((b,a))
    assert len(pts)-1==declared[10] and len(types)==len(edges)==declared[12] and sum(zones.values())==declared[13]
    areas=[]
    for c,es in edges.items():
        assert len(es)==(4 if types[c-1]==3 else 3)
        assert Counter(a for a,b in es)==Counter(b for a,b in es)
        area=0.5*sum(pts[a][0]*pts[b][1]-pts[b][0]*pts[a][1] for a,b in es)
        assert area>0,(c,area)
        areas.append(area)
    expected=21.6 if 'background' in path.name else .76
    assert math.isclose(sum(areas),expected,abs_tol=1e-8)
    print(path.name, 'cells',len(areas),'faces',sum(zones.values()),'nodes',len(pts)-1,'area total',sum(areas),'min',min(areas),'max',max(areas),'negative/zero: 0')
