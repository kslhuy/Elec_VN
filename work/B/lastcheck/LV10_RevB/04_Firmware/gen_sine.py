from pathlib import Path
from math import sin,pi
Path(__file__).with_name("sine.h").write_text("static const int16_t sintab[1600]={\n"+",\n".join(",".join(str(round(32767*sin(2*pi*j/1600))) for j in range(i,i+16)) for i in range(0,1600,16))+"\n};\n")
