import run_sim as s, pathlib, csv
dest=pathlib.Path(__file__).resolve().parent
s.cmd("set nomoremode")
rows=[['target_mV','A_code','B_code','I_in_each_nA','U3A_Vos_uV','Rload_ohm','out_mV','delta_from_ideal_model_uV','error_pct_full_target']]
for vt in (.003,-.003):
 a,b=2048,2048+(451 if vt>0 else -451)
 for nano,offset in [(0,0),(200,0),(800,0),(0,500),(0,-500)]:
  d=s.build_deck(0,f'DC {2.5*a/4096}',f'DC {2.5*b/4096}',analysis='.op',vos_u3a=offset*1e-6)
  src=''.join(f'Ib{i} {node} 0 DC {nano}n\n' for i,node in enumerate(['lp_p','filt','drv_p','drv_n']))
  d=d.replace('.op\n.end',src+'.op\n.end')
  if nano==200 and vt>0:(dest/'bias_200nA.cir').write_text(d)
  s.load_circ(d);s.cmd('op'); v=s.vec('v(out)')[0];s.cmd('destroy all');s.cmd('remcirc')
  if nano==offset==0:v0=v
  rows.append([vt*1000,a,b,nano,offset,1000000,round(v*1e3,7),round((v-v0)*1e6,4),round(100*(v-vt)/abs(vt),4)])
  print(*rows[-1])
with (dest/'bias_sweep.csv').open('w',newline='')as f:csv.writer(f).writerows(rows)
