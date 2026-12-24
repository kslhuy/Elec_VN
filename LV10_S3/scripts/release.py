"""KiCad 10, Windows. Re-export current saved CAD, run independent manufacturing checks."""
from pathlib import Path
import re,subprocess,sys,tempfile,shutil
base=Path(__file__).resolve().parents[1]
cli=Path(r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe')
name='LV10_S3'
pcb=base/'01_KiCad'/(name+'.kicad_pcb')
sch=pcb.with_suffix('.kicad_sch')
doc,tests,fab,model=[base/x for x in ('02_Ho_so','05_Kiem_tra','06_San_xuat','07_3D')]
gb=fab/'Gerber'
def run(*args):
    job=subprocess.run([str(a) for a in args],capture_output=True,text=True,errors='replace')
    if job.returncode:
        print(job.stdout[-1500:],job.stderr[-1100:])
        job.check_returncode()
    if len(args)>1 and Path(args[1]).name=='check_fab.py':
        (tests/'KiCad_CAM.txt').write_text(job.stdout,encoding='utf8')
    print('OK', *[Path(a).name for a in args[:4]],flush=True)
def kc(*args):run(cli,*args)
def gerber(folder,first):
    folder.mkdir(exist_ok=True)
    kc('pcb','export','gerbers','--layers','F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts',
       '--subtract-soldermask',*(['--check-zones'] if first else []),'-o',folder,pcb)
    kc('pcb','export','drill','--excellon-separate-th','--excellon-oval-format','route','--excellon-units','mm',
       *(['--generate-map','--map-format','pdf'] if first else []),'-o',folder,pcb)
def export_netlist():
    netlist=tests/'nets.xml'
    kc('sch','export','netlist','--format','kicadxml','-o',netlist,sch)
    # KiCad records the absolute path even for a relative CLI argument.
    source='../'+sch.relative_to(base).as_posix()
    xml,count=re.subn(r'(<design>\s*<source>)[^<]*(</source>)',rf'\g<1>{source}\g<2>',
                      netlist.read_text(encoding='utf8'),count=1)
    if count!=1:
        raise ValueError('Missing KiCad design source in nets.xml')
    netlist.write_text(xml,encoding='utf8',newline='\n')
def validation():
    kc('sch','erc','--severity-all','--exit-code-violations','-o',tests/'ERC.rpt',sch)
    kc('pcb','drc','--severity-all','--schematic-parity','--all-track-errors','--exit-code-violations','-o',tests/'DRC.rpt',pcb)
    export_netlist()
    run(cli.with_name('python.exe'),base/'scripts/geometry.py',pcb,tests)
    kc('pcb','export','pos','--format','csv','--units','mm','-o',fab/(name+'_CPL.csv'),pcb)
    gerber(gb,True)
    with tempfile.TemporaryDirectory() as tmp:
        gerber(Path(tmp),False)
        run(cli.with_name('python.exe'),base/'scripts/check_fab.py',tmp)
    run(sys.executable,base/'scripts/parts.py')
    run(sys.executable,base/'scripts/pinout.py')
    stencil=fab/'Stencil'
    stencil.mkdir(exist_ok=True)
    kc('pcb','export','gerbers','--layers','F.Paste','-o',stencil,pcb)
    run(sys.executable,base/'scripts/verify_zip.py')
    run(sys.executable,base/'scripts/assembly.py')
def graphics():
    kc('sch','export','pdf','-o',doc/(name+'_Schematic.pdf'),sch)
    with tempfile.TemporaryDirectory() as tmp:
        kc('sch','export','svg','-o',tmp,sch)
        svg,=Path(tmp).glob('*.svg')
        shutil.copyfile(svg,doc/(name+'_Schematic.svg'))
    for side,layer in [('Top','F'),('Bottom','B')]:
        kc('pcb','export','svg','--mode-single','--page-size-mode','2','--exclude-drawing-sheet','--check-zones',
           '--layers',f'{layer}.Cu,{layer}.Silkscreen,Edge.Cuts','-o',doc/('PCB_'+side+'.svg'),pcb)
    for view in ['Top','Bottom','Iso']:
        opts=['--rotate','324,0,336','--zoom','1.06'] if view=='Iso' else ['--side',view.lower(),'--zoom','1.20']
        kc('pcb','render',*opts,'--width','2600','--height','1840','--background','opaque','--quality','high',
           '-o',model/(name+'_3D_'+view+'.png'),pcb)
    for ext in (['glb','step'] if '--keep-step' not in sys.argv else ['glb']):
        opts=['--include-pads','--include-silkscreen','--include-soldermask','--include-tracks','--include-zones','--include-inner-copper','--cut-vias-in-body'] if ext=='glb' else []
        kc('pcb','export',ext,'-f',*opts,'-o',model/(name+'.'+ext),pcb)
if __name__=='__main__':
    if '--graphics' not in sys.argv:validation()
    if '--fab' not in sys.argv:graphics()
