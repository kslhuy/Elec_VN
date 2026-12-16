"""Arithmetic checks. Full-load converter plus allowances, not measured current."""
from pathlib import Path
import csv, math
out=Path(__file__).parent
with (out/'Power.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['scenario','Vin_at_PS1_V','eff_assumed','each_rail_mA','PS1_input_mA','logic_allowance_mA','relay_allowance_mA','USB_total_mA','R23_or_R24_drop_mV','F1_drop_ohmic_est_mV'])
    for name,v,eta,i in [('example_light',5,.65,6),('nominal_full',5,.78,33),('low_V_full',4.5,.78,33),('stress_assumption',4.5,.70,33)]:
        current=2*15*i/(v*eta)
        w.writerow([name,v,eta,i,round(current,2),150,40,round(current+190,2),round(4.7*i,2),round(.27*current,2)])
with (out/'Headroom.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['scenario','rail_before_filter_abs_V','current_mA','ripple_peak_assumption_mV','min_rail_estimate_V','required_driver_peak_V','margin_after_120mV_swing_V'])
    pk=math.sqrt(2)*10*(1+470.1/1e6)
    for name,rail,i,ripple in [('nominal',15,6,0),('minus_1pct',14.85,6,.055),('minus_3pct',14.55,6,.055),('minus_5pct',14.25,6,.055),('full_load',15,33,.055)]:
        actual=rail-i*.0047-ripple
        w.writerow([name,rail,i,round(1000*ripple),round(actual,5),round(pk,6),round(actual-pk-.120,6)])
print('5 V power and sine headroom scenarios written. Estimates only.')
