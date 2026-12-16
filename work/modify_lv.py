from pathlib import Path
import re
g=Path('scripts/build_kicad_project.py')
l=g.read_text(encoding='utf8').splitlines()
def edit(i,j,v):
 l[i-1]=v
 for n in range(i,j):l[n]=''
def replace(i,j,old,new):
 for n in range(i-1,j):l[n]=l[n].replace(old,new)
edit(441,456,'''    for part,vin,vo in [("LM317", "3","2"),("LM337","2","3")]:
        syms[part]=make_rect_symbol(part,"U","Package_TO_SOT_THT:TO-220-3_Vertical",7.62,5.08,
            left_pins=[(vin,"IN","power_in",0)], right_pins=[(vo,"OUT","power_out",0)],
            bot_pins=[("1","ADJ","passive",0)] if part=="LM317" else [],
            top_pins=[("1","ADJ","passive",0)] if part=="LM337" else [])
''')
edit(767,770,'')
edit(775,785,'')
edit(871,881,'''    # Separate input diodes allow J2 only when PS1 has been omitted.
    sb.wire(162.56,52.07,172.72,52.07)
    sb.wires([(162.56,62.23),(170.18,62.23),(170.18,129.54)])
    for y,pol in [(83.82,"EXT_P"),(88.90,"EXT_N")]:
        sb.wire(161.29,y,166.37,y)
        sb.label(pol,166.37,y)
    for ref,y,rot,a,b in [("D14",82.55,0,"EXT_P","RAW_P"),("D15",99.06,180,"EXT_N","RAW_N"),
                          ("D16",39.37,180,"IN_P","+16V5"),("D17",144.78,0,"IN_N","-16V5")]:
        x=200.66 if ref in ("D14","D15") else 248.92
        sb.add_comp(CompDef(ref,"DIODE","SS14",FP_SMA,x,y,rot),["1","2"])
        for k,net in [(-1,a),(1,b)]:
            sb.wire(x+k*5.08,y,x+k*8.89,y)
            if net.startswith(("+","-")): sb.place_power(net,x+k*8.89,y)
            else: sb.label(net,x+k*8.89,y,180 if k<0 else 0)
    for y,sign in [(52.07,"P"),(129.54,"N")]:
        sb.label("RAW_"+sign,196.85,y)
        sb.label("IN_"+sign,222.25,y)
''')
# Place labels on exact connection nodes, not near the traces
edit(923,928,'''    for sign,ref,part,y,off in [(1,"U4","LM317",52.07,0),(-1,"U5","LM337",129.54,2)]:
        sb.add_comp(CompDef(ref,part,part+"T/NOPB",FP_TO220,248.92,y),["1","2","3"],
                    ref_off=(0,-7.62*sign),val_off=(0,-10.16*sign))
        mid=y+sign*25.4
        sb.wire(248.92,y+sign*10.16,248.92,mid)
        sb.junction(248.92,mid)
        sb.add_comp(CompDef("R"+str(28+off),"R","118R 0.1%",FP_R0805,256.54,mid),["1","2"])
        sb.wire(248.92,mid,251.46,mid)
        sb.wire(261.62,mid,264.16,mid)
        sb.wire(264.16,mid,264.16,y)
        sb.junction(264.16,y)
        sb.add_comp(CompDef("R"+str(29+off),"R","1k43 0.1%",FP_R1206,236.22,mid),["1","2"])
        sb.wire(241.30,mid,248.92,mid)
        sb.wire(231.14,mid,227.33,mid)
        sb.place_power("GND",227.33,mid)
    sb.wire(231.14,52.07,236.22,52.07)''')
edit(996,1000,'')
replace(1030,1092,'104.14','116.84')
edit(1067,1068,'''            sb.label("DEV_VIN",px+12.70,py)''')
print('check J3',l[1065:1071])
edit(1482,1484,'''    sb.wire(335.28,210.82,335.28,220.98)
    sb.label("V_DRV",335.28,210.82)
    sb.junction(335.28,220.98)''')
replace(1468,1477,'(825.50, 99.06)','(792.48, 99.06)')
edit(1684,1684,l[1683]+'''
    # Protected link from the DevKit VIN rail to the instrument.
    sb.add_comp(CompDef("J8","CONN_1x02","VIN_LINK",FP_HDR2,59.69,121.92),["1","2"],ref_off=(0,-7),val_off=(0,7))
    sb.wire(48.26,120.65,43.18,120.65)
    sb.label("DEV_VIN",43.18,120.65,180)
    sb.add_comp(CompDef("F2","FUSE","1.1A PTC",FP_FUSE,85.09,120.65),["1","2"])
    sb.wire(71.12,120.65,80.01,120.65)
    sb.wire(90.17,120.65,100.33,120.65)
    sb.place_power("+5V",100.33,120.65)
    for ref,x,y,val,rail in [("C27",107.95,120.65,"10uF","+5V"),("C28",123.19,120.65,"10uF","+5V"),
                             ("C26",398.78,139.7,"100nF","VREF_2V5")]:
        sb.add_comp(CompDef(ref,"C",val,FP_C0805,x,y),["1","2"],ref_off=(5,-1.5),val_off=(5,1.5))
        sb.wire(x,y-5.08,x,y-10.16)
        if rail.startswith("+"): sb.place_power(rail,x,y-10.16)
        else: sb.label(rail,x,y-10.16)
        sb.place_power("GND",x,y+5.08)
    sb.add_comp(CompDef("R32","R","10k",FP_R0805,388.62,60.96),["1","2"])
    sb.place_power("+3V3A",383.54,60.96)
    sb.wire(393.70,60.96,398.78,60.96)
    sb.label("DAC_CS_N",398.78,60.96)
    sb.add_note(31.75,143.51,"J8 open for simultaneous J1 + USB. Close only for a single 5 V source.",1.6)
    sb.add_note(31.75,151.13,"J2 optional dual supply. Omit PS1 for external +/-24 V. Common ground including LO and USB.",1.5)
    sb.add_note(31.75,160.02,"Use a regulated 5.2 V supply at J1. Check voltage under load at PS1 and both relay coils.",1.5)
    sb.add_note(318.77,162.56,"R13 from filtered logic supply. VREF is not powered until the DevKit 3V3 rail is present.",1.55)
    sb.add_note(549.91,157.48,"Nominal gain: 12 x V_FILT - 6 x VREF. Local 100 nF bypass at U3 pins 4 and 8.",1.6)
    sb.add_note(323.85,303.53,"De-energized: /100, K3 open to source, HI discharged through R27. J6 is the physical arm link.",1.6)
''')
print('check insert',l[1683][:70],l[1684:1686])
replace(1253,1258,'1k','470R')
replace(1253,1258,'+5V','+3V3A')
replace(822,825,'4.7uF','10uF')
replace(1240,1245,'4.7uF','10uF')
replace(900,1020,'47uF/35V','10uF/50V')
replace(1,2300,'L78L18','LM317')
replace(1,2300,'L79L18','LM337')
replace(1,2300,'+18V','+16V5')
replace(1,2300,'-18V','-16V5')
replace(1,2300,'+-16V5','+/-16.5 V')
replace(1,2300,'500mA_PTC','1.1A PTC')
replace(1,2300,'SS24','B340A-13-F')
replace(1,2300,'NE5532DR','OPA2192ID')
replace(1,2300,'NE5532','OPA2192')
replace(1,2300,'FP_TO92','FP_TO220')
replace(1,2300,'TO-92_Inline','TO-220-3_Vertical')
replace(1,2300,'SMBJ26A','SMBJ28A')
replace(1,1660,'SIP-7','SIP')
replace(1,1660,'ISOLATED','COMMON GND')
replace(1,200,'"ignore"','"warning"')
replace(1,1660,'Relay_THT:Relay_DPDT_Omron_G5V-2','LV10:Omron_G5V-2_D1')
replace(1,1660,'Converter_DCDC:Converter_DCDC_TRACO_TBA1-xxxxE_Dual_THT','LV10:Mornsun_A0524S-2WR3')
replace(690,725,'LV10_ESP32_Proto | Prototype v1 Multi-Range AC/DC Source (3 mV - 10 V)','LV10 ESP32 | AC/DC source')
replace(690,725,'(rev "1.0")','(rev "1.1")')
replace(690,725,'PROTOTYPE v1 ','PROTOTYPE v1.1 ')
replace(690,725,'LOW VOLTAGE ONLY (3 mV .. 10 V RMS / DC+-) - DO NOT CONNECT TO MAINS OR 300V','LOW VOLTAGE ONLY | 10 V max (RMS or DC)')
replace(690,725,'Coarse+Fine MCP4922 + OPA2192 (+/-16.5 V) + G5V-2 3-Range Attenuator + Protection','MCP4922 / OPA2192 / G5V-2')
replace(660,680,'3.5 if rot == 0 and pwr_name != "GND" else -3.5','3.8 if pwr_name == "GND" else -3.8')
replace(1,1700,'BLM21PG600','BLM21PG601')
replace(1,1700,'G5V-2-5VDC','G5V-2 DC5')
edit(1835,2087,'')
edit(2127,2127,l[2126])
edit(2141,2235,'''    from routing import route
    all_segs,all_vias=route(pads_by_net,net_to_id)
    gnd_id=net_to_id["GND"]''')
edit(2248,2254,'''    outline = f'\\\\t(gr_rect (start 0 0) (end 140 90) (stroke (width 0.1) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid("edge")}"))'
''')
s='\n'.join(l)
s=s.replace('router = OctilinearRouter(140.0, 90.0, 0.254)','from placement import positions').replace('        router.register_pads(pads)','        for pad in pads: pad["ref"]=c.ref').replace('        blk, pads = inject_fp_into_pcb(c, pmap)','        c.pcb_x,c.pcb_y,c.pcb_rot=positions[c.ref]\n        blk, pads = inject_fp_into_pcb(c, pmap)').replace('if p["net_id"] > 0:\n                pads_by_net[p["net_id"]].append(p)','pads_by_net.setdefault(p["net_id"],[]).append(p)')
s=s.replace('mod_path = FP_LIB_DIR /','mod_path = (KICAD_DIR if lib_name=="LV10" else FP_LIB_DIR) /')
s=s.replace('    build_pcb(sb)','    build_pcb(sb)\n    from finish_board import finish\n    finish()')
s=s.replace('import heapq\n','')
s=s.replace('            out_lines.append(btxt)\n        elif s.startswith(\'(property "Value"\'):', '            out_lines.append(btxt)\n        elif s.startswith(\'(property "Value"\'):')
s=re.sub('\n{4,}', '\n\n',s)
g.write_text(s,encoding='utf8')
