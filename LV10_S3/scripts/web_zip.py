"""Make the upload ZIP from the standalone viewer, never from the project directory."""
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]
page=(root/'07_3D/May-3D.html').read_bytes()
if b'id="view"' not in page or b'id="data"' not in page:
    raise ValueError('Rebuild the viewer with node PCB-3D/fusion.mjs.')
web=root.parent/'LV10_S3_Web.zip'
with ZipFile(web,'w',ZIP_DEFLATED,compresslevel=9) as z:
    z.writestr('index.html',page)
with ZipFile(web) as z:
    if z.namelist()!=['index.html'] or z.testzip() or z.read('index.html')!=page:
        raise ValueError('Invalid web archive')
print('PASS',web.name,web.stat().st_size,'bytes, index.html SHA256',hashlib.sha256(page).hexdigest())
