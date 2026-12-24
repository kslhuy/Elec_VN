import pcbnew as k, collections, math, csv, json, pathlib as pl
import sys
dest=pl.Path(sys.argv[2])
b=k.LoadBoard(sys.argv[1])
def xy(v): return (round(v.x/1e6,6),round(v.y/1e6,6))
def net(t):return t.GetNetname().lstrip('/')
fp={f.GetReference():f for f in b.GetFootprints()}
pads={name+'.'+p.GetNumber()+('a' if p.GetNumber()=='MP' and p.GetPosition().y<23e6 else ''):p for name,f in fp.items() for p in f.Pads()}
tr=[];vi=[]
for t in b.GetTracks():
 if t.Type()==k.PCB_VIA_T:vi.append(t)
 else:tr.append((net(t),t.GetLayerName(),t.GetWidth()/1e6,xy(t.GetStart()),xy(t.GetEnd()),t.GetLength()/1e6))
planes=[t for t in b.Zones() if net(t)=='GND']
assert {t.GetLayer() for t in planes}=={k.In1_Cu,k.In2_Cu}
for plane in planes:
 z=plane.GetFilledPolysList(plane.GetLayer())
 assert z.Area()/1e12>11000 and z.OutlineCount()==1
 print(b.GetLayerName(plane.GetLayer()),z.Area()/1e12,'mm2')

print('Zone',z.OutlineCount(),z.Area()/1e12,'Tracks',len(tr),'Vias',len(vi))
poly=[ [xy(z.Outline(i).CPoint(j)) for j in range(z.Outline(i).PointCount())] for i in range(z.OutlineCount())]
def table(name,rows):
 with (dest/name).open("w",newline="",encoding="utf-8-sig") as h:csv.writer(h).writerows(rows)
conf=[['pad','net','x_via_mm','y_via_mm','via_drill_mm','center_on_pad']]
for key,p in pads.items():
 if p.GetDrillSize().x: continue
 shape=p.GetEffectivePolygon(k.F_Cu)
 for v in vi:
  pt=v.GetPosition()
  if shape.Collide(pt,int(v.GetDrillValue()/2)):
   conf.append([key,net(v),*xy(pt),v.GetDrillValue()/1e6,shape.Contains(pt)])
print('holes',len(conf)-1,conf[1:])
table('via_pad.csv',conf)
via=[(net(t),xy(t.GetPosition())) for t in vi]
tab=[['net','total_track_mm','front_mm','back_mm','widths_mm','via_count','pads']]
for n in sorted(set(t[0] for t in tr)|set(t[0] for t in via)):
 routes=[t for t in tr if t[0]==n]
 tab.append([n,round(sum(t[-1] for t in routes),2),*[round(sum(t[-1] for t in routes if t[1]==l),2) for l in ('F.Cu','B.Cu')],'/'.join(map(str,sorted(set(t[2] for t in routes)))),sum(v[0]==n for v in via),' '.join(sorted(p for p in pads if net(pads[p])==n))])
 print(*tab[-1][:-1])
print('total',sum(t[-1] for t in tr),sum(t[-1] for t in tr if t[1]=='B.Cu'))
table('nets_pcb.csv',tab)
out=[['pin1','pin2','net1','net2','distance_pad_centers_mm']]
for pair in 'U6.2-C31.1 U6.2-C11.1 U7.2-C30.1 U7.3-C29.1 U9.8-C41.1 U8.8-C38.1 U8.4-C39.2 PS1.1-C9.1 PS1.1-C10.1 U4.3-C7.1 U4.2-C5.1 U5.2-C8.2 U5.3-C6.2 U2.1-C16.1 U2.1-C15.1 U2.11-C18.1 U2.13-C18.1 U3.8-C23.1 U3.4-C25.2 U3.6-R20.1 U3.6-C21.1 U3.7-C21.2 U3.3-C20.1 U3.3-R16.2 U3.1-C19.2 U1.1-C18.1 R23.1-J7.2 R23.1-Q3.2 J7.1-D11.1 K3.16-D3.2 K3.1-D3.1'.split():
 a,c=pair.split('-');dist=math.dist(*[xy(pads[ix].GetPosition()) for ix in [a,c]])
 out.append([a,c,net(pads[a]),net(pads[c]),round(dist,3)]);print(*out[-1])
table('distances.csv',out)
def box(p):
 bb=p.GetBoundingBox()
 return [*xy(bb.GetPosition()),bb.GetWidth()/1e6,bb.GetHeight()/1e6]
data={'tr':tr,'vi':via,'polys':poly,'pads':{a:[net(p),xy(p.GetPosition()),box(p),p.GetDrillSize().x/1e6] for a,p in pads.items()},'fp':{a:[xy(f.GetPosition()),f.GetOrientationDegrees(),f.GetValue(),f.GetFPID().GetLibItemName().c_str()] for a,f in fp.items()}}
if '--json' in sys.argv: (dest/'layout.json').write_text(json.dumps(data))
out=[]
for r,f in sorted(fp.items()):
 bodies=[box(o) for o in f.GraphicalItems() if o.GetLayer()==k.F_CrtYd] or [box(p) for p in f.Pads()]
 x,y=[min(o[j] for o in bodies) for j in (0,1)]
 x2,y2=[max(o[j]+o[j+2] for o in bodies) for j in (0,1)]
 first=[xy(p.GetPosition()) for p in f.Pads() if p.GetNumber()=='1']
 out.append([r,round(x,4),round(y,4),round(x2-x,4),round(y2-y,4),*first[:1]])
(dest/'courtyards.json').write_text(json.dumps(out,indent=1))
assert len(conf)==1 and z.Area()/1e12>10000
assert len(set((n,l,w,*sorted([a,b])) for n,l,w,a,b,d in tr))==len(tr)
