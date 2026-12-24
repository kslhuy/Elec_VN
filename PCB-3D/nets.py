"""Extract exact track centerlines, individual pads and via stacks in millimetres.
Run via KiCad 10 pcbnew, independently of the faceted GLB viewer.
"""
import json
from pathlib import Path
import sys
import pcbnew as k

board = k.LoadBoard(sys.argv[1])
center = board.GetBoardEdgesBoundingBox().GetCenter()
layers = list(board.GetEnabledLayers().CuStack())
assert len(layers) == board.GetCopperLayerCount()
assert layers[0] == k.F_Cu and layers[-1] == k.B_Cu
nets = {}
def get(item):
    name = item.GetNetname()
    return nets.setdefault(name,dict(paths=[],vias=[],pads=[],planes=[]))

def mm(i):
    return round(i/1e6,6)

def point(v):
    return (mm(v.x-center.x), mm(v.y-center.y))

def span(item):
    ids = [i for i,layer in enumerate(layers) if item.IsOnLayer(layer)]
    assert ids
    return (min(ids), max(ids))

for t in board.GetTracks():
    net=get(t)
    if isinstance(t,k.PCB_VIA):
        a,b=t.TopLayer(),t.BottomLayer()
        net['vias'].append([*point(t.GetPosition()),mm(t.GetWidth(a)),mm(t.GetDrillValue()),layers.index(a),layers.index(b)])
    else:
        assert not isinstance(t,k.PCB_ARC), 'Unsupported arc segment'
        net['paths'].append([*point(t.GetStart()),*point(t.GetEnd()),mm(t.GetWidth()),layers.index(t.GetLayer())])

for pad in board.GetPads():
    if not pad.GetNetname() or pad.GetNetname().startswith('unconnected-'):
        continue
    size=pad.GetSize()
    drill=pad.GetDrillSize()
    shape=pad.GetShape()
    if shape in (k.PAD_SHAPE_CIRCLE,k.PAD_SHAPE_OVAL):
        r=min(size.x,size.y)/2
    elif shape==k.PAD_SHAPE_ROUNDRECT:
        r=pad.GetRoundRectCornerRadius()
    elif shape==k.PAD_SHAPE_RECT:
        r=0
    else:
        raise ValueError(f'Unsupported pad shape {shape}')
    assert pad.GetOffset().x==0 and pad.GetOffset().y==0
    get(pad)['pads'].append([*point(pad.GetPosition()),mm(size.x),mm(size.y),pad.GetOrientationDegrees(),
        mm(r),mm(drill.x),mm(drill.y),*span(pad),pad.GetParentFootprint().GetReference(),pad.GetNumber()])

for zone in board.Zones():
    if zone.GetIsRuleArea() or not zone.GetNetname():
        continue
    ids=set(zone.GetLayerSet().CuStack())
    get(zone)['planes'].extend(i for i,layer in enumerate(layers) if layer in ids)

assert '' not in nets, 'Unassigned track or via'
assert sum(len(n['paths'])+len(n['vias']) for n in nets.values())==len(list(board.GetTracks()))
Path(sys.argv[2]).write_text(json.dumps(nets,separators=(',',':'),sort_keys=True),encoding='utf8')
