from pathlib import Path
import subprocess, tempfile
root=Path(__file__).resolve().parents[1]
fw=root/'04_Firmware'
out=root/'05_Kiem_tra'/'firmware'
out.mkdir(exist_ok=True,parents=True)
with tempfile.TemporaryDirectory() as tmp:
    for name in ['core','main']:
        exe=Path(tmp)/(name+'.exe')
        flags=['-DARDUINO=10800','-Itest/stubs','-Iinclude'] if name=='main' else []
        subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-Werror','-O2',*flags,'test/test_'+name+'_host.cpp','-o',exe],cwd=fw,check=True)
        cases=['batch','stuck','boot','arm','ac','parse','ui','panel','sweep'] if name=='main' else ['']
        lines=[]
        for case in cases:
            run=subprocess.run([exe,case],capture_output=True,text=True)
            if run.returncode:
                print(run.stdout,run.stderr)
                run.check_returncode()
            lines.append(run.stdout)
            print(run.stdout.strip().splitlines()[-1])
        (out/('host_'+name+'.txt')).write_text(''.join(lines))
