"""
LV10_ESP32_Proto — Closed-Loop ngspice 47 Analog Verification Script
Uses KiCad 10 bundled ngspice.dll + codemodels (no external SPICE binaries needed).

Circuit architecture verified:
  - Dual 12-bit SPI DAC (MCP4922, Vref = 2.500 V, Gain = 1x -> 0..2.500 V, midscale = 1.250 V)
  - Coarse (Ch A, R_A = 10 kOhm) + Fine (Ch B, R_B = 100 kOhm) weighted summing
  - 2nd-order Sallen-Key LPF (U3A = NE5532 #1, R_lp2 = 10k, C_lp1 = 3.3n, C_lp2 = 1.5n -> fc ~ 7.5 kHz)
  - Bipolar Level Shift & Line Driver (U3B = NE5532 #2, +-18 V rails):
      V_drv = 12 * V_filt - 6 * V_ref  (+-15.0 V full scale, 0.000 V at midscale)
      R_bal = 10k on +, R_ref = 20k to 2.5V, R_gnd = 24k to GND, R_fb = 120k || 10pF
  - Post-Driver 3-Range Precision Attenuator (E24 values):
      R_att1 = 2.7k, R_att2 = 270R, R_att3 = 30R (Total = 3.000 kOhm -> x1, /10, /100)
  - Relay Tree (K1, K2 = G5V-2, R_con = 0.1 Ohm) -> R_out_prot = 47 Ohm -> K3 (0.1 Ohm)
  - Output TVS (SMBJ18CA, C_tvs = 350 pF) + bleed (disabled when K3 active) -> Load (RL || CL)
"""
from pathlib import Path
import ctypes as c
import csv
import math
import os
import sys

ROOT = Path(__file__).resolve().parent
KI_ROOT = Path(os.environ.get("KICAD_ROOT", r"C:\Program Files\KiCad\10.0"))
MODELS_DIR = KI_ROOT / "lib" / "ngspice"


def short_path(p: Path) -> str:
    buf = c.create_unicode_buffer(1024)
    if not c.windll.kernel32.GetShortPathNameW(str(p), buf, len(buf)):
        raise OSError(f"GetShortPathNameW failed for {p}")
    return buf.value.replace("\\", "/")


# Initialize KiCad 10 ngspice.dll
INIT_DIR = ROOT / "init"
INIT_DIR.mkdir(exist_ok=True)
(INIT_DIR / "spinit").write_text(
    "".join(f"codemodel {short_path(f)}\n" for f in MODELS_DIR.glob("*.cm")),
    encoding="ascii",
)
os.environ["SPICE_SCRIPTS"] = str(INIT_DIR)
os.add_dll_directory(str(KI_ROOT / "bin"))
dll = c.CDLL(str(KI_ROOT / "bin" / "ngspice.dll"))

LOGS = []


@c.CFUNCTYPE(c.c_int, c.c_char_p, c.c_int, c.c_void_p)
def ng_log(s, _ident, _user):
    msg = s.decode("utf-8", "replace")
    if "error" in msg.lower() or "fatal" in msg.lower():
        LOGS.append(msg)
    return 0


class Comp(c.Structure):
    _fields_ = [("re", c.c_double), ("im", c.c_double)]


class Vec(c.Structure):
    _fields_ = [
        ("name", c.c_char_p),
        ("type", c.c_int),
        ("flags", c.c_short),
        ("real", c.POINTER(c.c_double)),
        ("complex", c.POINTER(Comp)),
        ("length", c.c_int),
    ]


dll.ngGet_Vec_Info.restype = c.POINTER(Vec)
dll.ngGet_Vec_Info.argtypes = [c.c_char_p]
dll.ngSpice_Init.argtypes = [c.c_void_p] * 7
dll.ngSpice_Command.argtypes = [c.c_char_p]
dll.ngSpice_Circ.argtypes = [c.POINTER(c.c_char_p)]

if dll.ngSpice_Init(ng_log, None, None, None, None, None, None) != 0:
    raise RuntimeError("ngSpice_Init failed")


def cmd(s: str):
    rc = dll.ngSpice_Command(s.encode("ascii"))
    if rc != 0:
        raise RuntimeError(f"ngSpice_Command failed ({rc}): {s}")


def vec(name: str):
    ptr = dll.ngGet_Vec_Info(name.encode("ascii"))
    if not ptr:
        raise RuntimeError(f"Vector {name} not found")
    v = ptr.contents
    if v.real:
        return [v.real[i] for i in range(v.length)]
    return [complex(v.complex[i].re, v.complex[i].im) for i in range(v.length)]


def load_circ(netlist: str):
    lines = [line.encode("ascii") for line in netlist.strip().splitlines()] + [None]
    arr = (c.c_char_p * len(lines))(*lines)
    if dll.ngSpice_Circ(arr) != 0:
        raise RuntimeError("ngSpice_Circ failed")


# Analog constants (must match firmware include/config.h!)
VREF = 2.500
DAC_MID = 1.250
# Sallen-Key DC sum weight: V_sum = (10/11)*VA + (1/11)*VB
# Driver transfer: V_drv = 12 * V_filt - 6 * V_ref
# Effective gain from Ch A (when VB=1.250V): dV_drv/dVA = 12 * (10/11) = 120/11 = 10.9090909 V/V
#   Max swing from Ch A alone (VA in [0, 2.5]): +- 1.25 * 120/11 = +-13.636 V
#   With Ch B at full scale too: +-1.25 * 12 = +-15.000 V!
# Effective gain from Ch B (when VA=1.250V): dV_drv/dVB = 12 * (1/11) = 12/11 = 1.090909 V/V
#   Max swing from Ch B alone: +- 1.25 * 12/11 = +-1.3636 V on x1 -> +-13.636 mV on /100!
GAIN_A = 12.0 * (10.0 / 11.0)   # 120 / 11
GAIN_B = 12.0 * (1.0 / 11.0)    # 12 / 11
ATT_FACTORS = {0: 0.01, 1: 0.1, 2: 1.0}  # 0: /100, 1: /10, 2: x1
FS_HZ = 40000.0


def build_deck(
    range_idx: int,
    src_a: str,
    src_b: str,
    rl_ohm: float = 1e6,
    cl_pf: float = 100.0,
    analysis: str = ".ac dec 100 10 200k",
    vos_u3a: float = 0.0,
    vos_u3b: float = 0.0,
    ic_zero: bool = False,
) -> str:
    tap_node = {0: "div100", 1: "div10", 2: "drv"}[range_idx]
    return f"""LV10_ESP32_Proto / Range {range_idx} / Realistic Railed NE5532 Model
* Supplies: +-18 V analog rails (L78L18 / L79L18)
Vpos vp 0 DC 18.0
Vneg vn 0 DC -18.0
Vref ref 0 DC {VREF}

* Realistic NE5532 Op-Amp Subcircuit:
*   GBW ~ 10 MHz, Rout = 10 Ohm, +-16.0 V rail clamp, +-38 mA current limit, Vos parameter
.subckt NE5532_SIM inp inn out vp vn params: vos=0
Vos_src inp inp_off DC {{vos}}
Ggm 0 pole inp_off inn 1m
Rdom pole 0 100Meg
Cdom pole 0 15.915p
* Smooth clamp to within 2.0 V of supply rails using tanh
Bclamp b_lim 0 V = 16.0 * tanh(V(pole) / 16.0)
* Current-limited output stage (TI NE5532 typ I_SC = 38 mA, Rout = 10 Ohm)
V_sense b_cur b_r 0
Rint b_r out 10
Bcur b_cur 0 V = V(b_lim) - 0.5 * (abs(I(V_sense)) > 0.038 ? (I(V_sense) - sgn(I(V_sense))*0.038) * 1000 : 0)
.ends NE5532_SIM

* Dual 12-bit DAC MCP4922 outputs (0..2.500 V)
Vdaca dac_a 0 {src_a}
Vdacb dac_b 0 {src_b}

* Coarse (10k) + Fine (100k) Summing + 2nd-order Sallen-Key Butterworth LPF (fc ~ 7.5 kHz)
R_A dac_a sum_in 10k
R_B dac_b sum_in 100k
R_LP2 sum_in lp_p 10k
C_LP1 sum_in filt 3.3n
C_LP2 lp_p 0 1.5n
XU3A lp_p filt filt vp vn NE5532_SIM vos={vos_u3a}

* Bipolar Level Shifter & Line Driver (Vdrv = 12*Vfilt - 6*Vref)
* R_bal = 10k balances R_ref || R_gnd || R_fb (~10k) to cancel bias current
R_BAL filt drv_p 10k
R_REF ref drv_n 20k
R_GND drv_n 0 24k
R_FB drv_n drv 120k
C_FB drv_n drv 10p
XU3B drv_p drv_n drv vp vn NE5532_SIM vos={vos_u3b}

* Post-Driver 3-Range Precision Attenuator (Total = 3.000 kOhm)
R_ATT1 drv div10 2.7k
R_ATT2 div10 div100 270
R_ATT3 div100 0 30

* Cascaded Relays K1+K2 (0.1 Ohm each) -> 47 Ohm Protection -> K3 Output Relay (0.1 Ohm)
R_RLY_RANGE {tap_node} sig_sel 0.2
R_OUT_PROT sig_sel sig_prot 47
R_RLY_OUT sig_prot out 0.1

* Bidirectional TVS SMBJ18CA parasitic capacitance (~350 pF at 0V) + Load
C_TVS out 0 350p
R_LOAD out 0 {rl_ohm}
C_LOAD out 0 {cl_pf}p

.options reltol=1e-6 vntol=1e-9 abstol=1e-12
{analysis}
.end
"""


def compute_dac_voltages(v_target: float, range_idx: int):
    """Compute exact (va, vb) for a given target voltage and range (DC or AC peak).
    For /100 range and |v_target| <= 0.012 V (e.g. 3 mV RMS -> 4.24 mVpk), use Fine Ch B ONLY
    so 12-bit resolution is maximized (7.32 uV/LSB!).
    Otherwise use Ch A for coarse and Ch B to fill any remaining / high-voltage span.
    """
    att = ATT_FACTORS[range_idx]
    v_drv_req = v_target / att  # Desired driver voltage before 47R / ladder loading
    # Compensate tiny known nominal attenuation/load factor? No, keep pure ideal formula first
    # so we measure true nominal circuit transfer error!
    if range_idx == 0 and abs(v_drv_req) <= 1.25:
        # Fine-only mode: Ch A at midscale (1.250 V), Ch B produces all swing
        va = DAC_MID
        vb = DAC_MID + v_drv_req / GAIN_B
    else:
        # Coarse + Fine mode:
        # If |v_drv_req| <= 13.5 V, Ch A alone suffices, keep Ch B at midscale (or split)
        if abs(v_drv_req) <= 13.5:
            va = DAC_MID + v_drv_req / GAIN_A
            vb = DAC_MID
        else:
            # Near 14.142 Vpk (10 V RMS): Ch A carries 13.0 V, Ch B carries the remainder!
            va_swing = math.copysign(13.0, v_drv_req)
            vb_swing = v_drv_req - va_swing
            va = DAC_MID + va_swing / GAIN_A
            vb = DAC_MID + vb_swing / GAIN_B
    assert 0.0 <= va <= VREF and 0.0 <= vb <= VREF, f"DAC out of range: va={va}, vb={vb}"
    return va, vb


def select_range_for_target(v_mag: float) -> int:
    if v_mag <= 0.105:
        return 0  # /100 (up to 100 mV RMS / DC)
    elif v_mag <= 1.05:
        return 1  # /10  (up to 1 V RMS / DC)
    return 2      # x1   (up to 10 V RMS / DC)


def quantize_code(v: float) -> int:
    code = int(round(v / VREF * 4096.0))
    return max(0, min(4095, code))


def make_pwl_sine(v_rms: float, freq_hz: float, range_idx: int, cycles: int = 3):
    """Build 12-bit quantized 40 kHz PWL waveforms for Ch A and Ch B."""
    att = ATT_FACTORS[range_idx]
    v_pk_drv = (v_rms * math.sqrt(2.0)) / att
    # Pre-compensate ZOH sinc rolloff: sinc(pi*f/fs)
    z = math.pi * freq_hz / FS_HZ
    zoh_comp = z / math.sin(z)
    v_pk_drv_comp = v_pk_drv * zoh_comp

    t_total = cycles / freq_hz
    n_samples = int(round(t_total * FS_HZ))
    dt = 1.0 / FS_HZ

    # Determine whether Fine-only or Coarse+Fine
    fine_only = (range_idx == 0 and v_pk_drv_comp <= 1.25)
    va_vals = []
    vb_vals = []
    for i in range(n_samples + 1):
        t = i * dt
        v_inst = v_pk_drv_comp * math.sin(2.0 * math.pi * freq_hz * t)
        if fine_only:
            va_q = quantize_code(DAC_MID) * VREF / 4096.0
            vb_q = quantize_code(DAC_MID + v_inst / GAIN_B) * VREF / 4096.0
        else:
            # Split cleanly: Ch A takes coarse quantized steps, Ch B trims the quantization error + excess!
            va_ideal = DAC_MID + max(-13.5, min(13.5, v_inst)) / GAIN_A
            va_q = quantize_code(va_ideal) * VREF / 4096.0
            v_drv_a = (va_q - DAC_MID) * GAIN_A
            v_rem = v_inst - v_drv_a
            vb_q = quantize_code(DAC_MID + v_rem / GAIN_B) * VREF / 4096.0
        va_vals.append(va_q)
        vb_vals.append(vb_q)

    def to_pwl(vals):
        pts = [f"0 {vals[0]:.9f}"]
        for i in range(1, len(vals)):
            t_prev = i * dt - 1e-8
            t_cur = i * dt
            pts.append(f"{t_prev:.9g} {vals[i-1]:.9f} {t_cur:.9g} {vals[i]:.9f}")
        return "PWL(" + "\n+ ".join(pts) + ")"

    return to_pwl(va_vals), to_pwl(vb_vals), t_total


def main():
    cmd("set nomoremode")

    # 1. Write standalone reference .cir decks for all 3 ranges
    for r, name in [(0, "div100"), (1, "div10"), (2, "x1")]:
        (ROOT / f"LV10_Proto_{name}.cir").write_text(
            build_deck(r, "DC 1.25 AC 1", "DC 1.25 AC 0"), encoding="ascii"
        )

    # 2. LPF Frequency Response Verification (Range x1)
    load_circ(build_deck(2, "DC 1.25 AC 1", "DC 1.25 AC 0", analysis=".ac dec 200 10 200k"))
    cmd("ac dec 200 10 200k")
    freqs = [abs(x.real) for x in vec("frequency")]
    vfilt = [abs(x) for x in vec("v(filt)")]
    vout = [abs(x) for x in vec("v(out)")]
    # Normalize LPF gain to 10 Hz
    g_dc_filt = vfilt[0]
    g_1k_filt = next(v for f, v in zip(freqs, vfilt) if f >= 1000.0)
    g_40k_filt = next(v for f, v in zip(freqs, vfilt) if f >= 40000.0)
    fc_3db = next(f for f, v in zip(freqs, vfilt) if v <= g_dc_filt / math.sqrt(2.0))
    lpf_1k_err_pct = 100.0 * (g_1k_filt / g_dc_filt - 1.0)
    lpf_40k_atten_db = 20.0 * math.log10(g_40k_filt / g_dc_filt)
    cmd("destroy all")
    cmd("remcirc")

    # 3. Sweep all required targets: 3mV, 10mV, 30mV, 100mV, 300mV, 1V, 10V
    #    Modes: DC+, DC-, AC 50 Hz, AC 400 Hz, AC 1000 Hz
    #    Loads: (1M || 100p), (10M || 100p), (1M || 1n)
    targets_v = [0.003, 0.010, 0.030, 0.100, 0.300, 1.0, 10.0]
    loads = [(1e6, 100.0), (10e6, 100.0), (1e6, 1000.0)]
    transfer_rows = [[
        "mode", "freq_Hz", "target_V", "range_name", "load_ohm", "load_pF",
        "sim_out_V", "error_pct", "within_0.5pct"
    ]]

    range_names = {0: "/100", 1: "/10", 2: "x1"}
    for vt in targets_v:
        r = select_range_for_target(vt)
        # Test DC+, DC-
        for sign_lbl, sign in [("DC+", 1.0), ("DC-", -1.0)]:
            v_req = sign * vt
            va, vb = compute_dac_voltages(v_req, r)
            for rl, cl in loads:
                load_circ(build_deck(r, f"DC {va:.9f}", f"DC {vb:.9f}", rl, cl, ".op"))
                cmd("op")
                v_sim = vec("v(out)")[0]
                err_pct = 100.0 * (v_sim - v_req) / abs(v_req)
                transfer_rows.append([
                    sign_lbl, 0, v_req, range_names[r], int(rl), int(cl),
                    f"{v_sim:.8g}", f"{err_pct:+.5f}", abs(err_pct) <= 0.5
                ])
                cmd("destroy all")
                cmd("remcirc")

        # Test AC 50, 400, 1000 Hz (RMS)
        for f_hz in (50, 400, 1000):
            v_pk = vt * math.sqrt(2.0)
            att = ATT_FACTORS[r]
            v_drv_pk = v_pk / att
            z = math.pi * f_hz / FS_HZ
            zoh = math.sin(z) / z
            if r == 0 and v_drv_pk <= 1.25:
                ac_a = 0.0
                ac_b = (v_drv_pk / GAIN_B) * zoh
            else:
                ac_a = (v_drv_pk / GAIN_A) * zoh
                ac_b = 0.0
            for rl, cl in loads:
                load_circ(build_deck(
                    r, f"DC 1.25 AC {ac_a:.9f}", f"DC 1.25 AC {ac_b:.9f}",
                    rl, cl, f".ac lin 1 {f_hz} {f_hz}"
                ))
                cmd(f"ac lin 1 {f_hz} {f_hz}")
                v_pk_sim = abs(vec("v(out)")[0])
                v_rms_sim = v_pk_sim / math.sqrt(2.0)
                err_pct = 100.0 * (v_rms_sim - vt) / vt
                transfer_rows.append([
                    "AC_RMS", f_hz, vt, range_names[r], int(rl), int(cl),
                    f"{v_rms_sim:.8g}", f"{err_pct:+.5f}", abs(err_pct) <= 0.5
                ])
                cmd("destroy all")
                cmd("remcirc")

    with (ROOT / "Transfer_Results.csv").open("w", newline="", encoding="utf-8-sig") as fp:
        csv.writer(fp).writerows(transfer_rows)

    # 4. Quantized 12-bit PWL Transient Simulations (40 kHz DAC update)
    tran_cases = [
        ("10V_1kHz", 10.0, 1000.0, 2, "LV10_Proto_tran_10V_1k.cir"),
        ("1V_1kHz", 1.0, 1000.0, 1, None),
        ("300mV_400Hz", 0.3, 400.0, 1, None),
        ("30mV_50Hz", 0.03, 50.0, 0, None),
        ("3mV_1kHz", 0.003, 1000.0, 0, "LV10_Proto_tran_3mV_1k.cir"),
    ]
    tran_rows = [["case", "target_Vrms", "freq_Hz", "range", "sim_Vrms", "peak_V", "dc_offset_mV", "error_pct", "thd_est_pct"]]
    saved_waves = {}

    for cname, vt, f_hz, r, cir_name in tran_cases:
        pwl_a, pwl_b, t_tot = make_pwl_sine(vt, f_hz, r, cycles=3)
        t_step = min(1.0e-6, t_tot / 3000.0)
        deck_txt = build_deck(
            r, pwl_a, pwl_b, rl_ohm=1e6, cl_pf=100.0,
            analysis=f".tran {t_step:.6g} {t_tot:.6g} 0 {t_step:.6g}"
        )
        if cir_name:
            (ROOT / cir_name).write_text(deck_txt, encoding="ascii")
        load_circ(deck_txt)
        cmd(f"tran {t_step:.6g} {t_tot:.6g} 0 {t_step:.6g}")
        ts = vec("time")
        vs = vec("v(out)")
        vdrv = vec("v(drv)")
        cmd("destroy all")
        cmd("remcirc")

        # Measure last full period [2/f, 3/f]
        t_start = 2.0 / f_hz
        seg = [(t, v) for t, v in zip(ts, vs) if t >= t_start - 1e-12]
        dt_sum = seg[-1][0] - seg[0][0]
        mean_dc = sum(0.5 * (y0 + y1) * (x1 - x0) for (x0, y0), (x1, y1) in zip(seg, seg[1:])) / dt_sum
        rms = math.sqrt(sum(0.5 * (y0 * y0 + y1 * y1) * (x1 - x0) for (x0, y0), (x1, y1) in zip(seg, seg[1:])) / dt_sum)
        peak = max(abs(v) for _, v in seg)
        # Estimate fundamental vs THD via DFT on last period
        n_fft = 256
        t0, t1 = seg[0][0], seg[-1][0]
        u_vals = []
        idx = 0
        for k in range(n_fft):
            tk = t0 + (t1 - t0) * k / n_fft
            while idx + 1 < len(seg) and seg[idx + 1][0] < tk:
                idx += 1
            x0, y0 = seg[idx]
            x1, y1 = seg[min(idx + 1, len(seg) - 1)]
            alpha = 0.0 if x1 == x0 else (tk - x0) / (x1 - x0)
            u_vals.append(y0 + alpha * (y1 - y0))
        harm_mags = []
        for h in range(1, 10):
            re_s = sum(u_vals[k] * math.cos(2 * math.pi * h * k / n_fft) for k in range(n_fft)) * (2.0 / n_fft)
            im_s = sum(u_vals[k] * math.sin(2 * math.pi * h * k / n_fft) for k in range(n_fft)) * (2.0 / n_fft)
            harm_mags.append(math.hypot(re_s, im_s))
        v1 = harm_mags[0]
        thd_pct = 100.0 * math.sqrt(sum(m * m for m in harm_mags[1:])) / v1 if v1 > 0 else 0.0
        err_pct = 100.0 * (rms - vt) / vt
        tran_rows.append([
            cname, vt, int(f_hz), range_names[r],
            f"{rms:.6g}", f"{peak:.6g}", f"{mean_dc*1000:.4f}", f"{err_pct:+.4f}", f"{thd_pct:.4f}"
        ])
        if cname in ("10V_1kHz", "3mV_1kHz"):
            saved_waves[cname] = (ts, vs, vdrv)

    with (ROOT / "Transient_Results.csv").open("w", newline="", encoding="utf-8-sig") as fp:
        csv.writer(fp).writerows(tran_rows)

    # 5. Load Regulation & Short-Circuit Safety Test (10 V DC on x1)
    load_rows = [["test_case", "load_ohm", "sim_out_V", "load_current_mA", "R_prot_power_mW", "drop_pct"]]
    va_10, vb_10 = compute_dac_voltages(10.0, 2)
    for lbl, rl in [("1mA_load_10k", 10000.0), ("5mA_load_2k", 2000.0), ("10mA_load_1k", 1000.0), ("DEAD_SHORT_0.1R", 0.1)]:
        load_circ(build_deck(2, f"DC {va_10:.9f}", f"DC {vb_10:.9f}", rl, 100.0, ".op"))
        cmd("op")
        v_out = vec("v(out)")[0]
        v_sel = vec("v(sig_sel)")[0]
        v_prot = vec("v(sig_prot)")[0]
        i_ma = (v_out / rl) * 1000.0
        p_r47_mw = ((v_sel - v_prot) ** 2 / 47.0) * 1000.0
        drop_pct = 100.0 * (10.0 - v_out) / 10.0
        load_rows.append([lbl, rl, f"{v_out:.6f}", f"{i_ma:.3f}", f"{p_r47_mw:.2f}", f"{drop_pct:.3f}"])
        cmd("destroy all")
        cmd("remcirc")

    with (ROOT / "Load_ShortCircuit.csv").open("w", newline="", encoding="utf-8-sig") as fp:
        csv.writer(fp).writerows(load_rows)

    # 6. Plot verification graphs using Pillow (zero NumPy ABI issues)
    from PIL import Image, ImageDraw, ImageFont

    W, H = 1600, 1000
    img = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    try:
        font_title = ImageFont.truetype("arialbd.ttf", 20)
        font_lbl = ImageFont.truetype("arial.ttf", 14)
        font_sm = ImageFont.truetype("arial.ttf", 12)
    except Exception:
        font_title = font_lbl = font_sm = ImageFont.load_default()

    def draw_panel(px, py, pw, ph, title, x_data, y_data, x_lbl, y_lbl, color, logx=False, y_lim=None, ref_lines=None):
        ml, mr, mt, mb = 78, 28, 48, 52
        x0, y0 = px + ml, py + mt
        x1, y1 = px + pw - mr, py + ph - mb
        draw.rectangle([px + 8, py + 8, px + pw - 8, py + ph - 8], outline=(220, 225, 232), width=1)
        draw.text((x0, py + 16), title, fill=(20, 30, 45), font=font_title)

        xs = [math.log10(max(1e-12, v)) if logx else v for v in x_data]
        xmin, xmax = min(xs), max(xs)
        if xmax == xmin: xmax = xmin + 1.0
        ymin, ymax = y_lim if y_lim else (min(y_data), max(y_data))
        if ymax == ymin: ymax = ymin + 1.0
        pad = 0.06 * (ymax - ymin)
        if not y_lim:
            ymin -= pad
            ymax += pad

        def map_pt(xv, yv):
            sx = x0 + (xv - xmin) / (xmax - xmin) * (x1 - x0)
            sy = y1 - (yv - ymin) / (ymax - ymin) * (y1 - y0)
            return (sx, sy)

        # Grid & ticks
        for k in range(5):
            yv = ymin + (ymax - ymin) * k / 4.0
            _, sy = map_pt(xmin, yv)
            draw.line([(x0, sy), (x1, sy)], fill=(235, 238, 242), width=1)
            draw.text((px + 14, sy - 7), f"{yv:.3g}", fill=(90, 95, 105), font=font_sm)
        for k in range(5):
            xv = xmin + (xmax - xmin) * k / 4.0
            sx, _ = map_pt(xv, ymin)
            draw.line([(sx, y0), (sx, y1)], fill=(235, 238, 242), width=1)
            val = (10 ** xv) if logx else xv
            draw.text((sx - 18, y1 + 8), f"{val:.3g}", fill=(90, 95, 105), font=font_sm)

        draw.rectangle([x0, y0, x1, y1], outline=(80, 90, 105), width=2)
        draw.text(((x0 + x1) // 2 - 40, y1 + 28), x_lbl, fill=(40, 45, 55), font=font_lbl)
        draw.text((px + 14, y0 - 20), y_lbl, fill=(40, 45, 55), font=font_lbl)

        if ref_lines:
            for axis, val, col, lbl in ref_lines:
                if axis == "h" and ymin <= val <= ymax:
                    _, sy = map_pt(xmin, val)
                    draw.line([(x0, sy), (x1, sy)], fill=col, width=2)
                    draw.text((x0 + 8, sy - 16), lbl, fill=col, font=font_sm)
                elif axis == "v":
                    xv = math.log10(val) if logx else val
                    if xmin <= xv <= xmax:
                        sx, _ = map_pt(xv, ymin)
                        draw.line([(sx, y0), (sx, y1)], fill=col, width=2)
                        draw.text((sx + 4, y0 + 8), lbl, fill=col, font=font_sm)

        pts = [map_pt(xv, yv) for xv, yv in zip(xs, y_data)]
        if len(pts) >= 2:
            draw.line(pts, fill=color, width=3)

    mag_db = [20.0 * math.log10(max(1e-9, v / g_dc_filt)) for v in vfilt]
    draw_panel(
        0, 0, 800, 500,
        "2nd-Order Sallen-Key LPF Frequency Response",
        freqs, mag_db, "Frequency (Hz)", "Mag (dB)", (21, 101, 192),
        logx=True, y_lim=(-50, 5),
        ref_lines=[("v", 1000.0, (46, 125, 50), "1kHz"), ("v", 40000.0, (198, 40, 40), "40kHz (fs)"), ("h", -3.0, (120, 120, 120), f"fc={fc_3db:.0f}Hz")]
    )

    ts, vs, _ = saved_waves["10V_1kHz"]
    draw_panel(
        800, 0, 800, 500,
        "10 V RMS @ 1,000 Hz (Range x1, 40 kHz 12-bit DAC)",
        [t * 1000.0 for t in ts], vs, "Time (ms)", "Vout (V)", (13, 71, 161),
        y_lim=(-16, 16),
        ref_lines=[("h", 14.142, (230, 120, 20), "+14.14Vpk"), ("h", -14.142, (230, 120, 20), "-14.14Vpk")]
    )

    ts3, vs3, _ = saved_waves["3mV_1kHz"]
    draw_panel(
        0, 500, 800, 500,
        "3 mV RMS @ 1,000 Hz (Range /100, Fine Ch-B Mode)",
        [t * 1000.0 for t in ts3], [v * 1000.0 for v in vs3], "Time (ms)", "Vout (mV)", (46, 125, 50),
        y_lim=(-5.0, 5.0),
        ref_lines=[("h", 4.243, (230, 120, 20), "+4.24mVpk"), ("h", -4.243, (230, 120, 20), "-4.24mVpk")]
    )

    errs = [abs(float(r[7])) for r in transfer_rows[1:]]
    draw_panel(
        800, 500, 800, 500,
        f"Absolute Model Error Across {len(errs)} DC/AC Cases",
        list(range(1, len(errs) + 1)), errs, "Case Index", "|Error| (%)", (106, 27, 154),
        y_lim=(0.0, max(0.55, max(errs) * 1.2)),
        ref_lines=[("h", 0.5, (198, 40, 40), "0.5% Target Limit")]
    )

    img.save(ROOT / "Sim_Plots.png")

    # 7. Write Markdown report
    max_err = max(errs)
    all_pass = all(r[8] for r in transfer_rows[1:])
    report = f"""# Báo cáo Mô phỏng SPICE (ngspice 47) — LV10_ESP32_Proto

- **Trình mô phỏng**: KiCad 10 bundled `ngspice.dll`
- **Nguồn nuôi op-amp**: `±18.0 V` (từ `A0524S-2WR3` qua `L78L18ACZ` / `L79L18ACZ`)
- **Tổng số kịch bản quét DC/AC**: {len(errs)} (7 mức: 3 mV, 10 mV, 30 mV, 100 mV, 300 mV, 1 V, 10 V × 5 chế độ × 3 tải)

## 1. Kết quả lọc thông thấp Sallen-Key (U3A)
- Tần số cắt `-3 dB`: **{fc_3db:.1f} Hz**
- Sai lệch biên độ tại `1.000 Hz`: **{lpf_1k_err_pct:+.4f}%**
- Suy giảm tần số lấy mẫu DAC `40 kHz`: **{lpf_40k_atten_db:.2f} dB**

## 2. Kết quả quét DC & AC (Steady-State AC/OP)
- Sai số tuyệt đối lớn nhất (trước hiệu chỉnh phần mềm): **{max_err:.5f}%** (giới hạn mục tiêu ±0,5%)
- Toàn bộ {len(errs)}/{len(errs)} trường hợp đạt chuẩn: **{"PASS" if all_pass else "FAIL"}**

## 3. Kết quả mô phỏng quá độ 12-bit DAC PWL (40 kHz)
| Kịch bản | Đặt (Vrms) | Tần số | Thang | Đo SPICE (Vrms) | Đỉnh (V) | DC Offset (mV) | Sai số (%) | THD (%) |
|---|---:|---:|:---:|---:|---:|---:|---:|---:|
""" + "\n".join(
        f"| {r[0]} | {r[1]} | {r[2]} Hz | {r[3]} | {r[4]} | {r[5]} | {r[6]} | {r[7]} | {r[8]} |"
        for r in tran_rows[1:]
    ) + """

## 4. Kiểm tra tải và ngắn mạch đầu ra (10 V DC, thang x1)
| Trường hợp | Tải (Ω) | V_out (V) | Dòng tải (mA) | Công suất trên R47Ω (mW) | Sụt áp (%) |
|---|---:|---:|---:|---:|---:|
""" + "\n".join(
        f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |"
        for r in load_rows[1:]
    ) + "\n"

    (ROOT / "Sim_Report.md").write_text(report, encoding="utf-8")

    assert not LOGS, f"ngspice errors logged: {LOGS}"
    assert all_pass, f"Some transfer cases exceeded 0.5%: max={max_err}%"
    print(report)


if __name__ == "__main__":
    main()
