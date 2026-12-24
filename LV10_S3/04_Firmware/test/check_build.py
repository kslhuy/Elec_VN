"""Validate an ESP32-S3 build before copying the four matching flash images."""
import hashlib
from pathlib import Path
import struct
import sys
import subprocess
from elftools.elf.elffile import ELFFile

project = Path(__file__).resolve().parents[1]
build, packages = map(Path, sys.argv[1:3])
tests = project.parent / '05_Kiem_tra' / 'firmware'
tests.mkdir(parents=True, exist_ok=True)
assert __debug__, 'Use ordinary Python without -O'
images = {
    0x0000: build / 'bootloader.bin',
    0x8000: build / 'partitions.bin',
    0xE000: packages / 'framework-arduinoespressif32/tools/partitions/boot_app0.bin',
    0x10000: build / 'firmware.bin',
}
# Check partition data directly; app0 must be the exact offset used for programming.
table = images[0x8000].read_bytes()
slots = {}
for i in range(0,len(table),32):
    magic, kind, sub, offset, capacity, label, _ = struct.unpack_from('<HBBII16sI',table,i)
    if magic!=0x50aa:
        break
    assert offset+capacity <= 8*1024*1024
    slots[label.rstrip(b'\0').decode()] = (offset, capacity)
assert slots['app0'][0]==0x10000 and slots['otadata'][0]==0xE000
assert images[0].stat().st_size<=0x8000 and len(table)<=0x1000
assert images[0x10000].stat().st_size<=slots['app0'][1]
assert images[0xE000].stat().st_size<=slots['otadata'][1]

report = ['Internal-memory symbol placement']
with (build / 'firmware.elf').open('rb') as stream:
    elf=ELFFile(stream)
    symbols=elf.get_section_by_name('.symtab')
    for name,section in [
      ('_ZL5g_lut','.dram0.bss'),('_ZL12on_dac_timerv','.iram0.text'),
      ('timerFnWrapper','.iram0.text'),('_ZN4lv105Panel11encoderEdgeEPv','.iram0.text')
    ]:
        s,=symbols.get_symbol_by_name(name)
        assert elf.get_section(s['st_shndx']).name==section
        if name=='_ZL5g_lut':
            assert s['st_size']==80004
        report.append(f"{name} @ {s['st_value']:#x} length {s['st_size']} in {section}")

for address in (0,0x10000):
    src=images[address]
    cmd=[sys.executable,str(packages/'tool-esptoolpy/esptool.py'),'--chip','esp32s3',
         'image_info','--version','2',str(src)]
    result=subprocess.run(cmd,check=True,capture_output=True,text=True).stdout
    assert 'ESP32S3 image header' in result and 'Flash size: 8MB' in result
    assert result.count('(valid)')>=2 and 'invalid' not in result.lower()
    filename='Firmware_image.txt' if address else 'bootloader_image.txt'
    (tests/filename).write_text(result.split('Application information')[0].strip()+'\n',encoding='utf8')

report.append('\nFlash layout and SHA-256')
dest=project/'bin'
dest.mkdir(exist_ok=True)
for offset,src in images.items():
    data=src.read_bytes()
    (dest/src.name).write_bytes(data)
    report.append(f'{offset:#07x} {src.name} {len(data)} {hashlib.sha256(data).hexdigest()}')
report.append('PASS flash layout, esptool image checksums, internal timer code and LUT')
(tests/'Memory.txt').write_text('\n'.join(report)+'\n',encoding='utf8')
print('\n'.join(report))
