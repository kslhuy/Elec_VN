"""Independent copper connectivity from plotted shapes in the actual ZIP.
Dependencies: gerbonara==1.5.0 shapely==2.2.0. No KiCad engine here."""
from pathlib import Path
from collections import defaultdict,Counter
from gerbonara import GerberFile,ExcellonFile
from gerbonara import graphic_primitives as gp
from shapely import box, Point,LineString,Polygon,union_all,get_parts,STRtree
from shapely.affinity import rotate
import csv,zipfile,hashlib,json,math,warnings
if not __debug__:raise RuntimeError('Enable assertions')
base=Path(__file__).resolve().parents[1]
tests=base/'05_Kiem_tra'
target=base/'06_San_xuat/LV10_S3_Gerber_Drill.zip'
log=[]
def record(*s):
    print(*s)
    log.append(' '.join(map(str,s)))
def key(*v):return tuple(round(a*1000) for a in v)
cad=json.loads((tests/'pad_map.json').read_text())
pads,vias=cad['pads'],cad['vias']
record('Read back',target.name,'SHA256',hashlib.sha256(target.read_bytes()).hexdigest())
with zipfile.ZipFile(target) as z:
    assert len(z.namelist())==len(set(z.namelist()))==11 and z.testzip() is None
    raw={f:z.read(f).decode('utf8') for f in z.namelist()}
    g={f.split('.')[-1]:GerberFile.from_string(s,filename=f) for f,s in raw.items() if not f.endswith('.drl')}
for ext,layer in sorted(g.items()):
    assert layer.objects
    record(ext,dict(Counter(type(o).__name__ for o in layer.objects)))
assert [(o.x1,o.y1,o.x2,o.y2) for o in g['gm1'].objects]==[(0,0,140,0),(140,0,140,-90),(140,-90,0,-90),(0,-90,0,0)]
plate=[]
holes={}
mounts=[]
for kind in ['PTH','NPTH']:
    f,=[n for n in raw if n.endswith('-'+kind+'.drl')]
    with warnings.catch_warnings(record=True) as ws:
        drill=ExcellonFile.from_string(raw[f],filename=f,plated=kind=='PTH')
        for w in ws:
            assert 'G90 header statement found after end of header' in str(w.message),w.message
            record(str(w.message),'(absolute coordinates, independently checked)')
    expected=[key(x,y,dx,dy) for r,p,n,x,y,dx,dy in pads if dx and (kind=='PTH')==bool(n)]
    if kind=='PTH':expected.extend(key(x,y,.3,.3) for x,y,n in vias)
    found=[]
    for o in drill.objects:
        d=o.tool.diameter
        if hasattr(o,'x'):x,y,w,h=o.x,o.y,d,d
        else:x,y,w,h=(o.x1+o.x2)/2,(o.y1+o.y2)/2,d+abs(o.x1-o.x2),d+abs(o.y1-o.y2)
        path=Point(x,y) if hasattr(o,'x') else LineString([(o.x1,o.y1),(o.x2,o.y2)])
        cut=path.buffer(d/2,quad_segs=48)
        if kind=='PTH':
            plate.append((x,y))
            holes[key(x,y)]=cut
        else:mounts.append(cut)
        found.append(key(x,y,w,h))
    assert Counter(found)==Counter(expected),kind
    record(kind,len(found),'holes including',sum(w!=h for x,y,w,h in found),'slots. Locations and sizes agree to 1 um')
def geom(p):
    assert p.polarity_dark
    if isinstance(p,gp.Circle):return Point(p.x,p.y).buffer(p.r,quad_segs=48)
    if isinstance(p,gp.Line):return LineString([(p.x1,p.y1),(p.x2,p.y2)]).buffer(p.width/2,quad_segs=48)
    if isinstance(p,gp.Rectangle):
        return rotate(box(p.x-p.w/2,p.y-p.h/2,p.x+p.w/2,p.y+p.h/2),-p.rotation,origin=(p.x,p.y),use_radians=True)
    assert isinstance(p,gp.ArcPoly) and not any(p.arc_centers)
    return Polygon(p.outline).buffer(0)
drilled=union_all(list(holes.values())+mounts)
assert len(get_parts(drilled))==len(plate)+len(mounts)
parent={}
def root(i):
    while i!=parent[i]: i=parent[i]
    return i
trees=[]
outline=box(0,-90,140,0)
def gap(parts,tree,name):
    closest=math.inf
    # Distances to the nearest other geometry, including isolated same-net copper.
    for shape in parts:
        _,d=tree.query_nearest(shape,exclusive=True,return_distance=True)
        if len(d):closest=min(closest,float(d[0]))
    record(name,'min gap between separate shapes, mm',round(closest,5))
    return closest
for layer,(copper,mask,silk) in enumerate([('gtl','gts','gto'),('gbl','gbs','gbo'),('g1',None,None),('g2',None,None)]):
    expected=Counter((r,p,n,*key(x,y)) for r,p,n,x,y,dx,dy in pads if n and (layer==0 or dx))
    flashes=Counter()
    inner=Counter()
    pieces=[]
    for o in g[copper].objects:
        assert o.polarity_dark
        if type(o).__name__=='Flash' and '.P' in o.attrs:
            flashes[(*o.attrs['.P'],o.attrs['.N'][0],*key(o.x,o.y))]+=1
        if layer>=2 and type(o).__name__=='Flash':
            inner[(o.attrs.get('.C', ('',))[0],o.attrs['.N'][0],*key(o.x,o.y))]+=1
        for p in o.to_primitives():
            shape=geom(p)
            if type(o).__name__=='Region':
                record('Pour area before drilling, mm2',round(shape.area,3))
                assert layer==0 or (layer in (2,3) and shape.area>10000)
            pieces.append(shape)
    if layer<2:
        assert expected==flashes,(expected-flashes,flashes-expected)
    else:
        # KiCad X2 uses .C + .N, with no pin number, on internal layers.
        ref=Counter((r,n,*key(x,y)) for r,p,n,x,y,dx,dy in pads if n and dx)
        ref.update(('',n,*key(x,y)) for x,y,n in vias)
        assert inner==ref,(list((ref-inner).items())[:2],list((inner-ref).items())[:2])
        record(copper,len(inner),'inner component and via locations and net names matched')
    if mask:
        openings=Counter(key(x,y) for r,p,n,x,y,dx,dy in pads if layer==0 or (dx and not (r=="U6" and p=="41")))
        assert openings==Counter(key(o.x,o.y) for o in g[mask].objects if o.polarity_dark)
        assert openings==Counter(key(o.x,o.y) for o in g[silk].objects if not o.polarity_dark)
        m=union_all([geom(p) for o in g[mask].objects for p in o.to_primitives()])
        items=get_parts(m)
        assert gap(items,STRtree(items),mask)>.099
        if layer==0:
            paste=GerberFile.open(next((base/'06_San_xuat/Stencil').glob('*.gtp')))
            expect_paste=Counter((r,*key(x,y)) for r,p,n,x,y,dx,dy in pads if not dx and n and not r.startswith('TP') and (r,p)!=('U6','41'))
            actual=Counter((o.attrs['.C'][0],*key(o.x,o.y)) for o in paste.objects)
            extra=actual-expect_paste
            assert not expect_paste-actual and sum(extra.values())==9
            assert all(r=='U6' and abs(x-9210)<2000 and abs(y+54500)<2000 for r,x,y in extra)
            openings_paste=union_all([geom(p) for o in paste.objects for p in o.to_primitives()])
            assert openings_paste.difference(m.buffer(.001)).area<.001
            record('F.Paste source file',len(paste.objects),'flashes match SMD pads including 9 EP windows. Overlap area with nominal drills, mm2', round(openings_paste.intersection(drilled).area,5))
        assert all(m.distance(Point(x,y))>.15 for x,y,n in vias)
        record(copper,len(flashes),'pad flashes with net and pin matched;',len(openings),'mask openings and legend clearances matched')
    whole=union_all(pieces)
    assert outline.covers(whole)
    edge=whole.distance(outline.boundary)
    record(copper,'min copper-edge distance, mm',round(edge,5))
    assert edge>=.399
    window=whole.intersection(box(-21,-77,0,-29))
    assert window.area<1e-8,(copper,window.area,window.bounds)
    assert not whole.intersects(union_all(mounts))
    # Confirm the nominal plated rings geometrically, independent of the CAD DRC.
    from shapely import prepare
    prepare(whole)
    for center,cut in holes.items():
        assert whole.covers(cut.buffer(.14,quad_segs=24)), (copper,center)
    record(copper,len(holes),'plated cutouts surrounded by >=0.14 mm nominal copper; NPTH clear')
    whole=whole.difference(drilled)
    parts=get_parts(whole)
    tree=STRtree(parts)
    assert gap(parts,tree,copper)>=.179
    trees.append(tree)
    for i in range(len(parts)):parent[(layer,i)]=(layer,i)
    record(copper,len(parts),'copper islands before plating, antenna window clear')
    # Top-down X/Y coordinates on all four layers. Serialize actual polygons from the archive.
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="140mm" height="90mm" viewBox="0 0 140 90"><rect width="140" height="90" fill="#102e38"/><g transform="scale(1,-1)">'+whole.svg(fill_color='#dfac56',opacity=1,scale_factor=.0005)
    for r,p,n,x,y,dx,dy in pads:
        if dx:svg+=f'<rect x="{x-dx/2}" y="{y-dy/2}" width="{dx}" height="{dy}" rx="{min(dx,dy)/2}" fill="#ffffff"/>'
    for x,y,n in vias:svg+=f'<circle cx="{x}" cy="{y}" r=".15" fill="#fff"/>'
    (tests/('ZIP_'+copper+'.svg')).write_text(svg+'</g></svg>')
def locate(layer,x,y):
    # Intersect an entire thin band around each plated hole, not the removed center.
    cut=holes.get(key(x,y))
    probe=cut.buffer(.02,quad_segs=16) if cut is not None else Point(x,y)
    hit=trees[layer].query(probe,predicate='intersects')
    assert len(hit)==1,(layer,x,y,hit)
    return root((layer,int(hit[0])))
for x,y in plate:
    for l in (1,2,3):parent[locate(l,x,y)]=locate(0,x,y)
mapped=defaultdict(set)
for r,p,n,x,y,dx,dy in pads:
    if n:mapped[n].add(locate(0,x,y))
for x,y,n in vias:mapped[n].add(locate(0,x,y))
opens={n:len(s) for n,s in mapped.items() if len(s)!=1}
shorts=defaultdict(list)
for n,s in mapped.items():
    for i in s:shorts[i].append(n)
shorts={i:s for i,s in shorts.items() if len(s)>1}
orphans={root(i) for i in parent}-set().union(*mapped.values())
record('Nets',len(mapped),'including',sum(n.startswith('unconnected-') for n in mapped),'intentional NC')
record('Opens',opens,'Shorts',shorts,'Unassigned copper islands',len(orphans))
assert not opens and not shorts and not orphans and len(mapped)==95
record('PASS. Geometric union of plotted copper after subtracting round holes and routed slots. Links only at verified plated rings. Curves approximated. Does not model fabrication tolerances.')
(tests/'ZIP_CAM.txt').write_text('\n'.join(log)+'\n',encoding='utf8')
