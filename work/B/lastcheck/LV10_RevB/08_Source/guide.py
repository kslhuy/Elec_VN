from pathlib import Path
import base64
src=Path(__file__).resolve().parent
h=(src/'guide.template.html').read_text(encoding='utf8')
assert h.count('@@TOP@@')==1
png=(src.parent/'07_3D/LV10_B_Top.png').read_bytes()
assert png[:4]==b'\x89PNG'
page=h.replace('@@TOP@@',base64.b64encode(png).decode('ascii'))
(src.parent/'LV10_B_Bat_dau.html').write_text(page,encoding='utf8')
