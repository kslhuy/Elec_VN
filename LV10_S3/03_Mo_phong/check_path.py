"""Check the analog model against an exported KiCad XML netlist, ignoring path prefixes."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

branches = [
    'U2.14 R14.1', 'U2.10 R15.1', 'R14.2 R15.2 R16.1 C19.1',
    'R16.2 C20.1 U3.3', 'C19.2 U3.1 U3.2 R17.1', 'R17.2 U3.5',
    'R18.2 R19.2 R20.1 C21.1 U3.6', 'U1.1 U2.11 U2.13 R18.1',
    'U3.7 C21.2 R20.2 R21.2 K1.8 K1.9', 'R21.1 R22.2 K2.8 K2.9',
    'R22.1 R23.2 K2.6 K2.11', 'K1.6 K1.11 K2.4 K2.13',
    'K1.4 K1.13 R24.1', 'R24.2 K3.8', 'K3.6 R27.1',
    'J7.1 D11.1 K3.4 U8.3', 'J7.2 D11.2 R23.1 R27.2 R19.1 C20.2 U2.12 U1.2 U8.5 R45.1 R47.1 U9.3',
    'U3.8 C3.1 U8.8', 'U3.4 C4.2 U8.4', 'U8.1 U8.2 R42.1', 'U8.6 U8.7 R43.1',
    'U9.4 C40.1 R42.2 R44.2 R45.2', 'U9.5 C40.2 R43.2 R46.2 R47.2', 'R44.1 R46.1 U9.8'
]

def check(netlist):
    root=ET.parse(netlist)
    pins={n.get('ref')+'.'+n.get('pin'):net.get('name')
          for net in root.findall('nets/net') for n in net.findall('node')}
    values={v.get('ref'):v.findtext('value') for v in root.findall('components/comp')}
    used=set()
    for branch in branches:
        nets={pins[p] for p in branch.split()}
        if len(nets)!=1 or used & nets:raise ValueError((branch,nets))
        used.update(nets)
    model=Path(__file__).with_name('analog.cir').read_text(encoding='ascii')
    checks=0
    for ref,nominal in re.findall(r'^([RC]\d+) \S+ \S+ (\S+)',model,re.M):
        val=re.split('[_ /]',values[ref])[0]
        if val.rstrip('RF') != nominal:raise ValueError((ref,values[ref],nominal))
        checks+=1
    if checks!=21:raise ValueError('Incomplete set of analog components')
    print(f'PASS {netlist.name} | {len(used)} distinct nets | {sum(len(g.split()) for g in branches)} pins | {checks} nominal RC values')

if __name__=='__main__':
    check(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'05_Kiem_tra'/'nets.xml')
