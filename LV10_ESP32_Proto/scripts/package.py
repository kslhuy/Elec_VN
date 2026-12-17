"""Assemble this v1.1 snapshot and validate nested ZIP contents without modifying the CAM files."""
import csv, hashlib, io, re, zipfile
from pathlib import Path

if not __debug__:
    raise RuntimeError('Package verification requires Python assertions')
root = Path(__file__).resolve().parents[1]
name = 'LV10_ESP32_Proto'
reports = root / '05_Kiem_tra'
manifest = reports / 'SHA256SUMS.txt'
fab = root / '06_San_xuat'
gerber = fab / (name + '_Gerber_Drill.zip')
out = root.parent / (name + '_v1.1.zip')
def digest(data):
    return hashlib.sha256(data).hexdigest()

cam_hash = digest(gerber.read_bytes())
for file in ['ZIP_CAM.txt', 'KiCad_CAM.txt', 'Verification_Summary.txt']:
    assert cam_hash in (reports / file).read_text(encoding='utf8'), 'Review results and update ' + file
for file in ['ERC.rpt', 'DRC.rpt', 'DRC_fill.rpt']:
    report = (reports / file).read_text(encoding='utf8')
    expected = ['Errors 0  Warnings 0'] if file.startswith('E') else ['0 DRC violations', '0 unconnected pads', '0 Footprint errors']
    assert all(re.search(r'(?<!\d)' + item, report) for item in expected) and '- None' in report
for file in root.rglob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)', file.read_text(encoding='utf8')):
        if '://' not in target and not target.startswith('#'):
            link = (file.parent / target.split('#')[0]).resolve()
            assert link == manifest or link.exists(), (file, target)
for file in root.rglob('*.csv'):
    with file.open(encoding='utf-8-sig', newline='') as f:
        data = list(csv.reader(f))
        assert data and len(set(map(len,data))) == 1, file
files = sorted(p for p in root.rglob('*') if p.is_file() and p != manifest
               and not any(a.startswith('.') or a == '__pycache__' or a.endswith('-backups') for a in p.relative_to(root).parts)
               and p.suffix not in {'.pyc', '.kicad_prl', '.lck', '.exe', '.bak'} and not p.name.startswith('~'))
sums = {p.relative_to(root).as_posix():digest(p.read_bytes()) for p in files}
manifest.write_text(''.join(f'{sha}  {path}\n' for path,sha in sums.items()), encoding='utf8',newline='\n')
sums[manifest.relative_to(root).as_posix()] = digest(manifest.read_bytes())
with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for path in sums:
        z.write(root / path, name + '/' + path)
with zipfile.ZipFile(out) as z:
    assert len(z.infolist()) == len(sums) and z.testzip() is None
    for path, sha in sums.items():
        assert digest(z.read(name + '/' + path)) == sha
    with zipfile.ZipFile(io.BytesIO(z.read(name + '/' + gerber.relative_to(root).as_posix()))) as inner:
        assert len(inner.infolist()) == 9 and inner.testzip() is None
        for f in inner.namelist():
            assert inner.read(f) == z.read(name + '/06_San_xuat/Gerber/' + f)
print('PASS links, CSV tables, SHA-256, CRC, all', len(sums), 'files and embedded CAM 9/9')
print(out.name, out.stat().st_size, digest(out.read_bytes()))
print(gerber.name, cam_hash)
