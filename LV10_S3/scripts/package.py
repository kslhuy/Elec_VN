"""Build the offline S3 distribution, verify paths, flash binaries, CAD reports and archive."""
from pathlib import Path
import hashlib, re, zipfile, csv
from urllib.parse import unquote
from pypdf import PdfReader
if not __debug__:raise RuntimeError('Enable assertions')
base=Path(__file__).resolve().parents[1]
parent=base.parent
tests=base/'05_Kiem_tra'
fab=base/'06_San_xuat'
pcb=parent/'PCB-3D'
target=parent/'LV10_S3_v2.0.zip'
def sha(blob):return hashlib.sha256(blob).hexdigest()
def read(p):return p.read_text(encoding='utf8')
def name(p):return p.relative_to(parent).as_posix()
assert '0 DRC violations' in read(tests/'DRC.rpt') and '0 unconnected pads' in read(tests/'DRC.rpt')
assert 'Errors 0  Warnings 0' in read(tests/'ERC.rpt')
assert 'Opens {} Shorts {} Unassigned copper islands 0' in read(tests/'ZIP_CAM.txt')
assert 'PASS 20 distinct' in read(tests/'Pinout.txt')
assert read(tests/'Assembly.txt').count('PASS')==2
assert 'PASS 1991' in read(tests/'firmware/host_core.txt')
assert read(tests/'firmware/host_main.txt').count('PASS ')==9
assert 'SUCCESS' in read(tests/'firmware/Build.txt')
for f in ['bootloader','partitions','boot_app0','firmware']:
    p=base/'04_Firmware/bin'/(f+'.bin')
    assert sha(p.read_bytes()) in read(tests/'firmware/Memory.txt')
hash_zip=sha((fab/'LV10_S3_Gerber_Drill.zip').read_bytes())
for f in ['KiCad_CAM.txt','ZIP_CAM.txt']:assert hash_zip in read(tests/f)
assert sha((base/'07_3D/LV10_S3.step').read_bytes()) in read(base/'07_3D/Case/Fit.txt')
case=base/'07_3D/Case'
fit=read(case/'Cabled-fit.txt')
assert 'PASS 20/20' in read(tests/'Wiring.txt') and 'PASS 21 valid wire sweeps' in fit
for file in ['LV10_S3_Case.step','Wiring.json','LV10_S3_Cabled.step']:
    assert sha((case/file).read_bytes()) in fit,file
assert fit.count('PASS valid insulated wires')==2 and (case/'Harness.step').is_file()
with (base/'02_Ho_so/Day-noi.csv').open(encoding='utf-8-sig') as f:
    assert len(list(csv.DictReader(f)))==21
for filename,count in [('LV10_S3.pdf',9),('Lap-bo.pdf',2),('LV10_S3_Schematic.pdf',1)]:
    assert len(PdfReader(base/'02_Ho_so'/filename).pages)==count
paths=[p for p in base.rglob('*') if p.is_file() and
       not any(part.startswith(('.', '~')) or part.endswith('-backups') or part in {'__pycache__','node_modules'} for part in p.relative_to(base).parts)
       and p.suffix not in {'.kicad_prl','.lck','.tmp','.exe','.pyc'}]
paths.extend(p for p in pcb.iterdir() if p.is_file() and p.suffix in {'.md','.mjs','.py','.js','.json','.html','.css'})
files={name(p):p for p in paths}
assert len(files)==len(paths)
assert 'PCB-3D/nets.py' in files and 'LV10_S3/07_3D/PCB-3D.html' in files
links=0
for p in [*base.glob('*.md'),pcb/'README.md']:
    for dest in re.findall(r'\]\(([^)]+)\)',read(p)):
        if dest.startswith(('https://','http://','#')):continue
        item=(p.parent/unquote(dest).split('#')[0]).resolve()
        assert item in paths or item.is_dir() and any(f.is_relative_to(item) for f in paths),(p,dest)
        links+=1
for dest in re.findall(r'(?:href|src)="([^"]+)"',read(base/'Mo-dau.html')):
    assert base/dest in paths,dest
    links+=1
for z in fab.glob('*.zip'):
    with zipfile.ZipFile(z) as archive:assert archive.testzip() is None
print('PASS',links,'local links, schematic, reports, firmware, STEP and fabrication ZIPs')
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    digests={}
    for k in sorted(files):
        data=files[k].read_bytes()
        assert not re.search(rb'(?i)[a-z]:[/\\]Users[/\\]',data),k
        digests[k]=sha(data)
        z.writestr(k,data)
    z.writestr('BAT-DAU.txt','Giải nén cả gói rồi mở LV10_S3/Mo-dau.html bằng Chrome hoặc Edge.\nBản thử nghiệm. Sin 10 V RMS có đỉnh 14,14 V. Không đấu vào lưới điện.\n')
    z.writestr('SHA256SUMS.txt',''.join(d+'  '+k+'\n' for k,d in digests.items()))
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None and len(z.namelist())==len(digests)+2
    for k,d in digests.items():assert sha(z.read(k))==d,k
print('PASS',target.name,len(digests)+2,'files',target.stat().st_size,'bytes, SHA256',sha(target.read_bytes()))
