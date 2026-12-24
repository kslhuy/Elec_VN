"""Create colored wire harness and wired LV10 assembly from the web model in mm."""
from pathlib import Path
import hashlib, json, math
import cadquery as cq

root = Path(__file__).resolve().parents[1]
out = root / '07_3D' / 'Case'
spec = json.loads((out / 'Wiring.json').read_text(encoding='utf8'))
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

assert digest(root/'01_KiCad'/'LV10_S3.kicad_pcb') == spec['pcb']
model = out / 'LV10_S3_Case.step'
machine = cq.Assembly.importStep(str(model))
loom = cq.Assembly(name='Internal_Harness')
report = ['Assembled, mm. Insulated wire centerline distance to rigid STEP solids minus nominal radius.',
          'Excludes connector fittings, sleeves, mating surfaces, tolerance and deformation.',
          'Reference control bodies and solder tabs must be checked against the purchased parts.',
          'Base STEP SHA256 '+digest(model), 'Wiring JSON SHA256 '+digest(out/'Wiring.json')]

def color(rgb):
    return cq.Color(*[((rgb>>i)&255)/255 for i in (16,8,0)],1.,True)

def fitting(f):
    p = cq.Vector(*f['p'])
    d = f['d']
    if f['type'] == 'box':
        return cq.Solid.makeBox(*d,p-cq.Vector(*d)*.5)
    axis = cq.Vector(0,1,0) if f['type']=='y' else cq.Vector(0,0,1)
    return cq.Solid.makeCylinder(*d,p-axis*(d[1]/2),axis)

def lower_bound(a,b):
    return math.sqrt(sum(max(0,getattr(a,i+'min')-getattr(b,i+'max'),
                      getattr(b,i+'min')-getattr(a,i+'max'))**2 for i in 'xyz'))

rigid = [(part.name,s,s.BoundingBox()) for part in machine.children for s in part.toCompound().Solids()]
assert len(rigid)>100
bad=[]
for w in spec['leads']:
    tag=w['id'].replace('.','_')
    lead=cq.Assembly(name=tag)
    points=[cq.Vector(*p) for p in w['points']]
    path=cq.Edge.makeSpline(points)
    radius=w['radius']
    profile=cq.Wire.makeCircle(radius,points[0],path.tangentAt(0))
    expected=math.pi*radius**2*path.Length()
    for frenet in (True,False) if path.Length()>120 else (False,True):
        try:
            solid=cq.Solid.sweep(profile,[],path,makeSolid=True,isFrenet=frenet)
            if (solid.isValid() and len(solid.Solids())==1
                    and abs(solid.Volume(1e-5)/expected-1)<.01): break
        except Exception as err:
            print('Retrying',tag,err)
    else:
        raise ValueError(f'Invalid sweep geometry at {tag}')
    assert abs(path.Length()-w['length']) < .05,tag
    lead.add(solid,name=tag+'_wire',color=color(w['hex']))
    for j,f in enumerate(w['fittings']):
        lead.add(fitting(f),name=f'{tag}_terminal_{j}',color=color(f['c']))
    loom.add(lead)
    bounds=path.BoundingBox()
    near=float('inf')
    for bound,name,s in sorted(((lower_bound(bounds,b),n,s) for n,s,b in rigid),key=lambda t:t[0]):
        if bound>=near: break
        d=path.distance(s)
        if d<near: near,nearest=d,name
    gap=near-radius
    if gap<-.001: bad.append((tag,nearest,round(gap,3)))
    line=f"{w['id']:8}  {path.Length():6.2f} mm free path   {gap:6.3f} mm to {nearest}"
    print(line,flush=True)
    report.append(line)
if bad: raise ValueError(bad)
loom.export(str(out/'Harness.step'))
machine.add(loom)
machine.export(str(out/'LV10_S3_Cabled.step'))
report.append(f'PASS {len(spec["leads"])} valid wire sweeps against {len(rigid)} original solids.')
for name in ['Harness.step','LV10_S3_Cabled.step']:
    saved=cq.Assembly.importStep(str(out/name))
    h=saved if name=='Harness.step' else saved.children[-1]
    assert h.name=='Internal_Harness' and len(h.children)==len(spec['leads'])
    for w,part in zip(spec['leads'],h.children):
        t=part.children[0].toCompound()
        assert part.name==w['id'].replace('.','_')
        assert len(t.Solids())==1 and t.isValid()
        assert abs(t.Volume(1e-5)/(math.pi*w['radius']**2*w['length'])-1)<.01
    report.append('PASS valid insulated wires and volumes within 1% after reimport of '+name)
report.append('Cabled STEP SHA256 '+digest(out/'LV10_S3_Cabled.step'))
(out/'Cabled-fit.txt').write_text('\n'.join(report)+'\n',encoding='utf8')
print(report[-2])
