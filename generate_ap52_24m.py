from collections import defaultdict, Counter
from pathlib import Path
from bisect import bisect_left,bisect_right
import math

OUT=Path(__file__).resolve().parent
# All coordinates in mm; provisional overset bounds.
OX0,OX1,OY0,OY1=2800,6200,-200,200

# Mesh sizes and bands in millimetres.
FINE=10
BANDS=[(-300,-260,40),(-260,-220,20),(-220,220,10),
       (220,240,20),(240,280,40),(280,600,80)]

def background():
    for y0,y1,s in BANDS:
        assert (y1-y0)%s==0
        for y in range(y0,y1,s):
            for x in range(0,24000,s):
                if x+s<=24000:
                    yield x,y,s
                else:
                    # 40 mm remainder at outlet for 80 mm rows.
                    h=s//2
                    assert 24000-x==h
                    yield x,y,h
                    yield x,y+h,h

def overset():
    for y in range(OY0,OY1,FINE):
        for x in range(OX0,OX1,FINE):
            if not (3000<=x<6000 and -100<=y<100):
                yield x,y,FINE

def export(name,squares):
    squares=list(squares)
    expected = 24000*900 if name=='background' else (OX1-OX0)*(OY1-OY0)-3000*200
    assert sum(s*s for x,y,s in squares)==expected
    assert all(0<=x<x+s<=24000 and -300<=y<y+s<=600 for x,y,s in squares)
    H=defaultdict(set); V=defaultdict(set)
    for x,y,s in squares:
        for a,b in [(x,y),(x+s,y),(x+s,y+s),(x,y+s)]:
            H[b].add(a); V[a].add(b)
    H={k:sorted(v) for k,v in H.items()}; V={k:sorted(v) for k,v in V.items()}
    def sub(v,a,b): return v[bisect_left(v,a):bisect_right(v,b)]
    nodes={}; pts=[]; faces={}; types=[]
    def node(p):
        if p not in nodes: nodes[p]=len(pts)+1; pts.append(p)
        return nodes[p]
    def cell(poly):
        assert sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))>0
        c=len(types)+1; types.append(3 if len(poly)==4 else 1)
        ids=[node(p) for p in poly]
        for a,b in zip(ids,ids[1:]+ids[:1]):
            key=(min(a,b),max(a,b))
            if key in faces:
                f=faces[key]; assert f[3]==0 and (a,b)==(f[1],f[0]); f[3]=c
            else: faces[key]=[a,b,c,0]
    for x,y,s in squares:
        p=([(a,y) for a in sub(H[y],x,x+s)[:-1]]+[(x+s,b) for b in sub(V[x+s],y,y+s)[:-1]]+[(a,y+s) for a in sub(H[y+s],x,x+s)[::-1][:-1]]+[(x,b) for b in sub(V[x],y,y+s)[::-1][:-1]])
        if len(p)==4: cell(p)
        else:
            for a,b in zip(p,p[1:]+p[:1]): cell([a,b,(x+s/2,y+s/2)])
    zones=defaultdict(list)
    for a,b,c,d in faces.values():
        if d: z='interior'
        else:
            x,y=pts[a-1]; X,Y=pts[b-1]
            if name=='background':
                if x==X==0:z='inlet'
                elif x==X==24000:z='outlet'
                elif y==Y==-300:z='bottom'
                elif y==Y==600:z='top'
                else:raise ValueError(('unexpected boundary',x,y,X,Y))
            else:
                z='overset-boundary' if (x==X and x in (OX0,OX1)) or (y==Y and y in (OY0,OY1)) else 'hull'
        # Match corrected reference: c0 on left of directed edge.
        zones[z].append((a,b,c,d))
    hx=lambda n:format(n,'x')
    path=OUT/(name+'_24m.msh')
    with path.open('w') as f:
        f.write('(0 "AP52 Cartesian 2D mesh; metres")\n(2 2)\n')
        f.write(f'(10 (0 1 {hx(len(pts))} 0 2))\n(12 (0 1 {hx(len(types))} 0))\n(13 (0 1 {hx(len(faces))} 0))\n')
        f.write(f'(10 (1 1 {hx(len(pts))} 1 2)(\n')
        for x,y in pts:f.write(f'{x/1000:.9g} {y/1000:.9g}\n')
        f.write('))\n')
        f.write(f'(12 (2 1 {hx(len(types))} 1 0)(\n')
        for i in range(0,len(types),40):f.write(' '.join(map(str,types[i:i+40]))+'\n')
        f.write('))\n(45 (2 fluid '+name+')())\n')
        start=1
        for zid,(z,fs) in enumerate(zones.items(),3):
            # Export external faces as walls; assign physical types in STAR.
            bc=2 if z=='interior' else 3
            end=start+len(fs)-1
            f.write(f'(13 ({hx(zid)} {hx(start)} {hx(end)} {hx(bc)} 2)(\n')
            for face in fs:f.write(' '.join(map(hx,face))+'\n')
            f.write(f'))\n(45 ({zid} '+('interior' if bc==2 else 'wall')+f' {z})())\n')
            start=end+1
    print(name, len(pts),'nodes',Counter(types),'cells', {z:len(v) for z,v in zones.items()},flush=True)
    print(path,flush=True)

if __name__=='__main__':
    export('background',background())
    export('overset',overset())
