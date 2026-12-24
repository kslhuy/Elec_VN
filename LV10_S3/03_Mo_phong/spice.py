"""Run KiCad Windows ngspice.dll directly. This model has no XSPICE extensions."""
import ctypes as c
from pathlib import Path
import os
import numpy as np

bin_dir = Path(os.environ.get('KICAD_ROOT', r'C:\Program Files\KiCad\10.0')) / 'bin'
dlls = os.add_dll_directory(str(bin_dir))
ng = c.CDLL(str(bin_dir / 'ngspice.dll'))
ng.ngSpice_Init.argtypes = [c.c_void_p] * 7
ng.ngSpice_Circ.argtypes = [c.POINTER(c.c_char_p)]
ng.ngSpice_Command.argtypes = [c.c_char_p]
errors = []

class Vec(c.Structure):
    _fields_ = [('name',c.c_char_p),('type',c.c_int),('flags',c.c_short),
                ('real',c.POINTER(c.c_double)),('complex',c.POINTER(c.c_double)),
                ('length',c.c_int)]

ng.ngGet_Vec_Info.restype = c.POINTER(Vec)
ng.ngGet_Vec_Info.argtypes = [c.c_char_p]

@c.CFUNCTYPE(c.c_int, c.c_char_p, c.c_int, c.c_void_p)
def log(buf, *_):
    msg = buf.decode('utf8', 'replace')
    if any(s in msg.lower() for s in ('error','fatal','aborted','singular','failed','too small')):
        errors.append(msg)
    return 0

def check(rc):
    if rc or errors:
        raise RuntimeError((rc, errors[-5:]))

check(ng.ngSpice_Init(log,None,None,None,None,None,None))
check(ng.ngSpice_Command(b'set nomoremode'))

def run(deck,*names):
    lines = [v.encode('ascii') for v in deck.splitlines()] + [None]
    check(ng.ngSpice_Circ((c.c_char_p * len(lines))(*lines)))
    check(ng.ngSpice_Command(b'run'))
    data=[]
    for name in names:
        ptr=ng.ngGet_Vec_Info(name.encode('ascii'))
        if not ptr: raise RuntimeError('Missing '+name)
        vec=ptr.contents
        if vec.real:
            value=np.ctypeslib.as_array(vec.real,(vec.length,)).copy()
        else:
            value=np.ctypeslib.as_array(vec.complex,(2*vec.length,)).copy().view(complex)
        if value.size==0 or not np.isfinite(value).all():raise ValueError(name)
        data.append(value)
    check(ng.ngSpice_Command(b'destroy all'))
    check(ng.ngSpice_Command(b'remcirc'))
    return data
