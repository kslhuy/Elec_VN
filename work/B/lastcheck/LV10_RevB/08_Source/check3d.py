from pathlib import Path
import struct,json, numpy as np, itertools as it,re,sys
from scipy.spatial.transform import Rotation
b=Path(sys.argv[1]).read_bytes()
size=struct.unpack_from('<I',b,12)[0]
g=json.loads(b[20:20+size])
print('glb counts:',len(g['nodes']),len(g['meshes']),g['scenes'][0]['nodes'][:4])

parts={}
def walk(i,prev,name=''):
 n=g['nodes'][i]
 if re.fullmatch(r'(?:SW|PS|[RCUDKJQYF])\d+',n.get('name','')):name=n['name']
 tr=np.eye(4)
 tr[:3,:3]=Rotation.from_quat(n.get('rotation',[0,0,0,1])).as_matrix() @ np.diag(n.get('scale',[1,1,1]))
 tr[:3,3]=n.get('translation',[0,0,0])
 if 'matrix'in n:tr=np.reshape(n['matrix'],(4,4),order='F')
 m=prev@tr
 if 'mesh' in n:
  for pr in g['meshes'][n['mesh']]['primitives']:
   a=g['accessors'][pr['attributes']['POSITION']]
   view=g['bufferViews'][a['bufferView']]
   pts=np.ndarray((a['count'],3),dtype='<f4',buffer=b,offset=28+size+view.get('byteOffset',0)+a.get('byteOffset',0),strides=(view.get('byteStride',12),4))
   world=(pts@m[:3,:3].T+m[:3,3])*1000
   parts.setdefault(name,[]).append(world)
 for c in n.get('children',[]):walk(c,m,name)
for i in g['scenes'][0]['nodes']:walk(i,np.eye(4))
boxes={}
for name,sets in parts.items():
 pts=np.concatenate(sets)
 boxes[name]=pts.min(axis=0),pts.max(axis=0)
 if name in ['J1','Y1','PS1'] or not name:print('box',name,np.round(boxes[name],3).tolist())
print('components',len(boxes)-1)
dist=[]
for a1,a2 in it.combinations([k for k in boxes if k],2):
 lo,hi=boxes[a1]; low,high=boxes[a2]
 v=np.maximum(0,np.maximum(lo-high,low-hi))
 dist.append((round(float(np.linalg.norm(v)),4),a1,a2))
print('gaps',sorted(dist)[:8])
assert len(boxes)==92 and min(dist)[0]>0
(Path(__file__).resolve().parents[1]/'05_Kiem_tra'/'Clearance_3D.txt').write_text("GLB, 91 component bounding boxes. Excludes cables and external panel. Y1=body proxy.\nTightest modeled gaps (mm)\n"+'\n'.join(map(str,sorted(dist)[:12]))+'\n')
