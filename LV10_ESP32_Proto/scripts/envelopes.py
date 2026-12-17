"""Nominal mechanical envelopes in mm. KiCad anchors are J3, SW1 and PS1.
Optional regeneration dependency: cadquery-ocp-novtk. STEP files are supplied."""
from pathlib import Path
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.gp import gp_Pnt,gp_Ax2,gp_Dir
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
dest=Path(__file__).resolve().parents[1]/'01_KiCad/Envelopes'
dest.mkdir(exist_ok=True)
def box(x,y,z,w,d,h):
    return BRepPrimAPI_MakeBox(gp_Pnt(x-w/2,y-d/2,z),w,d,h).Shape()
def cylinder(x,y,z,r,h):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h).Shape()
def save(key,shapes):
    from OCP.STEPCAFControl import STEPCAFControl_Writer
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorGen
    from OCP.TDocStd import TDocStd_Document
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
    doc=TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'))
    st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    silver=(.76,.77,.8)
    black=(.14,.15,.17)
    gold=(.86,.66,.23)
    palette={'PS1':[black]+[silver]*5,'SW1':[silver,(.53,.55,.57),silver],
             'J3':[(.09,.12,.15),(.1,.27,.2),silver,silver,black]+[gold]*30+[black,black]}
    for shape,c in zip(shapes,palette[key],strict=True):
        lab=st.AddShape(shape,False)
        ct.SetColor(lab,Quantity_Color(*c,Quantity_TOC_sRGB),XCAFDoc_ColorGen)
    writer=STEPCAFControl_Writer()
    writer.SetColorMode(True)
    assert writer.Transfer(doc,STEPControl_AsIs)
    assert writer.Write(str(dest/(key+'.step')))==IFSelect_RetDone
save('PS1',[box(-1.32,-7.57,.35,7.05,19.65,10.16)]+[cylinder(0,-2.54*i,-2.6,.25,2.95) for i in (0,1,3,4,5)])
save('SW1',[box(7.5,-2.5,.35,11.7,12,5.9),cylinder(7.5,-2.5,6.25,3.5,5),cylinder(7.5,-2.5,11.25,3,8.75)])
save('J3',[box(12.7,-17.78,11,28.2,51.5,1.6),box(12.7,-5,12.6,18,25.5,0.8),
           box(12.7,-8,13.4,17.6,18.8,2.5), box(12.7,-41.4,12.6,8,5.5,3),
           box(12.7,-29,12.6,5,5,1.1)]+
     [cylinder(x,-2.54*i,8.6,.32,4.5) for x in (0,25.4) for i in range(15)]+
     [box(x,-38.5,12.6,5.5,4,2.2) for x in (5,20.4)])
