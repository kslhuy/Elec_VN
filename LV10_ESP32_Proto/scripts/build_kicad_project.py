"""
LV10_ESP32_Proto — KiCad 10 Project, Schematic, and 2-Layer PCB Generator
Generates:
  - 01_KiCad/LV10_ESP32_Proto.kicad_pro
  - 01_KiCad/sym-lib-table
  - 01_KiCad/LV10_ESP32_Proto.kicad_sym
  - 01_KiCad/LV10_ESP32_Proto.kicad_sch  (orthogonal wiring and local labels)
  - 01_KiCad/LV10_ESP32_Proto.kicad_pcb  (2-layer F.Cu/B.Cu, obstacle-aware octilinear router + GND pour)
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

ROOT = pathlib.Path(__file__).resolve().parent.parent
KICAD_DIR = ROOT / "01_KiCad"
FP_LIB_DIR = pathlib.Path(r"C:\Program Files\KiCad\10.0\share\kicad\footprints")
NS = uuid.UUID("a3456789-1234-5678-9abc-def012345678")
ROOT_UUID = "1f8a2c3d-4b5e-4f6a-9c8d-7e6f5a4b3c2d"


def uid(tag: str) -> str:
    return str(uuid.uuid5(NS, tag))


# ==============================================================================
# 1. PROJECT FILE (.kicad_pro) & sym-lib-table
# ==============================================================================
def write_project_files():
    pro = {
        "board": {
            "3dviewports": [],
            "design_settings": {
                "defaults": {
                    "apply_defaults_to_fp_barcodes": False,
                    "apply_defaults_to_fp_dimensions": False,
                    "apply_defaults_to_fp_fields": False,
                    "apply_defaults_to_fp_shapes": False,
                    "apply_defaults_to_fp_text": False,
                    "board_outline_line_width": 0.1,
                    "copper_line_width": 0.25,
                    "copper_text_italic": False,
                    "copper_text_size_h": 1.5,
                    "copper_text_size_v": 1.5,
                    "copper_text_thickness": 0.3,
                    "copper_text_upright": False,
                    "courtyard_line_width": 0.05,
                    "dimension_precision": 4,
                    "dimension_units": 3,
                    "fab_line_width": 0.1,
                    "fab_text_italic": False,
                    "fab_text_size_h": 1.0,
                    "fab_text_size_v": 1.0,
                    "fab_text_thickness": 0.15,
                    "fab_text_upright": False,
                    "other_line_width": 0.1,
                    "other_text_italic": False,
                    "other_text_size_h": 1.0,
                    "other_text_size_v": 1.0,
                    "other_text_thickness": 0.15,
                    "other_text_upright": False,
                    "pads": {"drill": 0.8, "height": 1.5, "width": 1.5},
                    "silk_line_width": 0.12,
                    "silk_text_italic": False,
                    "silk_text_size_h": 1.0,
                    "silk_text_size_v": 1.0,
                    "silk_text_thickness": 0.15,
                    "silk_text_upright": False,
                    "zones": {
                        "min_clearance": 0.3,
                        "min_thickness": 0.25,
                        "pad_connection": 1,
                        "thermal_relief_gap": 0.35,
                        "thermal_relief_spoke_width": 0.35,
                    },
                },
                "drc_exclusions": [],
                "meta": {"version": 2},
                "rule_severities": {
                    "annular_width": "error",
                    "track_not_centered_on_via":"warning",
                    "tuning_profile_track_geometries":"warning",
                    "clearance": "error",
                    "connection_width": "warning",
                    "copper_edge_clearance": "error",
                    "copper_sliver": "warning",
                    "courtyards_overlap": "error",
                    "drill_out_of_range": "error",
                    "duplicate_footprints": "warning",
                    "extra_footprint": "warning",
                    "footprint": "error",
                    "footprint_filters_mismatch": "warning",
                    "footprint_symbol_field_mismatch": "warning",
                    "footprint_symbol_mismatch": "warning",
                    "footprint_type_mismatch": "warning",
                    "hole_clearance": "error",
                    "hole_to_hole": "warning",
                    "holes_co_located": "warning",
                    "invalid_outline": "error",
                    "isolated_copper": "warning",
                    "item_on_disabled_layer": "error",
                    "items_not_allowed": "error",
                    "lib_footprint_issues": "warning",
                    "lib_footprint_mismatch": "warning",
                    "malformed_courtyard": "error",
                    "mirrored_text_on_front_layer": "warning",
                    "missing_courtyard": "warning",
                    "missing_footprint": "warning",
                    "net_conflict": "warning",
                    "nonmirrored_text_on_back_layer": "warning",
                    "npth_inside_courtyard": "error",
                    "padstack": "warning",
                    "pth_inside_courtyard": "error",
                    "shorting_items": "error",
                    "silk_edge_clearance": "warning",
                    "silk_over_copper": "warning",
                    "silk_overlap": "warning",
                    "solder_mask_bridge": "error",
                    "starved_thermal": "error",
                    "text_height": "warning",
                    "text_on_edge_cuts": "error",
                    "text_thickness": "warning",
                    "through_hole_pad_without_hole": "error",
                    "track_angle": "error",
                    "track_dangling": "error",
                    "track_segment_length": "error",
                    "track_width": "error",
                    "tracks_crossing": "error",
                    "unconnected_items": "error",
                    "via_dangling": "error",
                    "zones_intersect": "error",
                },
                "rules": {
                    "max_error": 0.005,
                    "min_clearance": 0.18,
                    "min_connection": 0.0,
                    "min_copper_edge_clearance": 0.4,
                    "min_hole_clearance": 0.25,
                    "min_hole_to_hole": 0.25,
                    "min_resolved_spokes": 1,
                    "min_silk_clearance": 0.1,
                    "min_text_height": 0.7,
                    "min_text_thickness": 0.1,
                    "min_through_hole_diameter": 0.3,
                    "min_track_width": 0.2,
                    "min_via_annular_width": 0.15,
                    "min_via_diameter": 0.6,
                    "solder_mask_to_copper_clearance": 0.0,
                    "use_height_for_length_calcs": True,
                },
                "track_widths": [0.0, 0.25, 0.35, 0.55],
                "via_dimensions": [],
                "zones_allow_external_fillets": False,
            },
            "layer_pairs": [],
            "layer_presets": [],
            "viewports": [],
        },
        "boards": [],
        "erc":{"rule_severities": {k:"warning" for k in ["single_global_label","four_way_junction","footprint_filter","simulation_model_issue"]}},
        "cvpcb": {"equivalence_files": []},
        "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
        "meta": {"filename": "LV10_ESP32_Proto.kicad_pro", "version": 3},
        "net_settings": {
            "classes": [
                {
                    "clearance": 0.20,
                    "name": "Default",
                    "pcb_color": "rgba(0, 0, 0, 0.000)",
                    "priority": 2147483647,
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": 0.25,
                    "tuning_profile": "",
                    "via_diameter": 0.65,
                    "via_drill": 0.30,
                }
            ],
            "meta": {"version": 5},
            "net_colors": {},
            "netclass_assignments": {},
            "netclass_patterns": [],
        },
        "pcbnew": {"last_paths": {}, "page_layout_descr_file": ""},
        "schematic": {
            "bus_aliases": {},
            "legacy_lib_dir": "",
            "legacy_lib_list": [],
            "top_level_sheets": [
                {"filename": "LV10_ESP32_Proto.kicad_sch", "name": "LV10_ESP32_Proto", "uuid": "00000000-0000-0000-0000-000000000000"}
            ],
        },
        "sheets": [[ROOT_UUID, "Root"]],
        "text_variables": {},
    }
    (KICAD_DIR / "LV10_ESP32_Proto.kicad_pro").write_text(json.dumps(pro, indent=2), encoding="utf-8")
    (KICAD_DIR / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n  (lib (name "LV10P")(type "KiCad")(uri "${KIPRJMOD}/LV10_ESP32_Proto.kicad_sym")(options "")(descr "LV10_ESP32_Proto project symbols"))\n)\n',
        encoding="utf-8",
    )


# ==============================================================================
# 2. SCHEMATIC SYMBOL DEFINITIONS (.kicad_sym) & POWER SYMBOLS
# ==============================================================================
def make_rect_symbol(
    name: str,
    ref_prefix: str,
    fp: str,
    w_half: float,
    h_half: float,
    left_pins: List[Tuple[str, str, str, float]],   # (num, name, etype, y_off)
    right_pins: List[Tuple[str, str, str, float]],
    top_pins: List[Tuple[str, str, str, float]] = None,
    bot_pins: List[Tuple[str, str, str, float]] = None,
    hide_pin_names: bool = False,
) -> str:
    top_pins = top_pins or []
    bot_pins = bot_pins or []
    pn_flag = "(pin_names (offset 1.016)" + (" (hide yes)" if hide_pin_names else "") + ")"
    lines = [
        f'  (symbol "{name}" {pn_flag} (exclude_from_sim no) (in_bom yes) (on_board yes)',
        f'    (property "Reference" "{ref_prefix}" (at 0 {h_half + 2.54:.2f} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Value" "{name}" (at 0 {-h_half - 2.54:.2f} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Footprint" "{fp}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'    (symbol "{name}_0_1"',
        f'      (rectangle (start {-w_half:.2f} {h_half:.2f}) (end {w_half:.2f} {-h_half:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))',
        f'    )',
        f'    (symbol "{name}_1_1"',
    ]
    def line(*points):
        pts=" ".join(f"(xy {x:g} {y:g})" for x,y in points)
        lines.insert(-2, f'      (polyline (pts {pts}) (stroke (width 0.2) (type default)) (fill (type none)))')
    if name=="OPA2192_DUAL":
        for y in [5.08,-5.08]:
            line((-3,y+3.75),(-3,y-3.75),(2.75,y),(-3,y+3.75))
            line((-2.4,y+1.4),(-1.3,y+1.4))
            line((-1.85,y+.85),(-1.85,y+1.95))
            line((-2.4,y-1.4),(-1.3,y-1.4))
    if name=="G5V2":
        line((-2.7,7.6),(.1,7.6),(.1,2.5),(-2.7,2.5),(-2.7,7.6),(.1,2.5))
        for y in [5.08,-5.08]:
            line((1.2,y),(3.9,y+2.54),(5.2,y+2.54))
            line((3.9,y-2.54),(5.2,y-2.54))
    for num, pname, etype, y in left_pins:
        lines.append(
            f'      (pin {etype} line (at {-w_half - 5.08:.2f} {y:.2f} 0) (length 5.08) '
            f'(name "{pname}" (effects (font (size 1.05 1.05)))) (number "{num}" (effects (font (size 0.95 0.95)))))'
        )
    for num, pname, etype, y in right_pins:
        lines.append(
            f'      (pin {etype} line (at {w_half + 5.08:.2f} {y:.2f} 180) (length 5.08) '
            f'(name "{pname}" (effects (font (size 1.05 1.05)))) (number "{num}" (effects (font (size 0.95 0.95)))))'
        )
    for num, pname, etype, x in top_pins:
        lines.append(
            f'      (pin {etype} line (at {x:.2f} {h_half + 5.08:.2f} 270) (length 5.08) '
            f'(name "{pname}" (effects (font (size 1.05 1.05)))) (number "{num}" (effects (font (size 0.95 0.95)))))'
        )
    for num, pname, etype, x in bot_pins:
        lines.append(
            f'      (pin {etype} line (at {x:.2f} {-h_half - 5.08:.2f} 90) (length 5.08) '
            f'(name "{pname}" (effects (font (size 1.05 1.05)))) (number "{num}" (effects (font (size 0.95 0.95)))))'
        )
    lines.append("    )")
    lines.append("  )")
    return "\n".join(lines)


def make_power_symbol(name: str, is_gnd: bool = False) -> str:
    if is_gnd:
        gfx = (
            '(polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) '
            '(stroke (width 0) (type default)) (fill (type none)))'
        )
        pin_line = '(pin power_in line (at 0 0 270) (length 0) (name "GND" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))'
        val_y = -3.81
    else:
        gfx = (
            '(polyline (pts (xy -0.762 1.27) (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none)))'
            '(polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))'
        )
        pin_line = f'(pin power_in line (at 0 0 90) (length 0) (name "{name}" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))'
        val_y = 3.556
    return f"""  (symbol "{name}" (power) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "#PWR" (at 0 -3.81 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Value" "{name}" (at 0 {val_y:.3f} 0) (effects (font (size 1.15 1.15))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "{name}_0_1" {gfx})
    (symbol "{name}_1_1" {pin_line})
  )"""


def make_pwr_flag_symbol() -> str:
    return """  (symbol "PWR_FLAG" (power) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "#FLG" (at 0 3.81 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Value" "PWR_FLAG" (at 0 2.54 0) (effects (font (size 1.05 1.05))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "PWR_FLAG_0_1" (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.778) (xy 0 2.286) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none))))
    (symbol "PWR_FLAG_1_1" (pin power_out line (at 0 0 90) (length 0) (name "pwr" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27))))))
  )"""


def build_symbol_library() -> Dict[str, str]:
    """Build all project symbols and return {sym_name: sexp_str_without_prefix}."""
    syms: Dict[str, str] = {}

    # 2-pin horizontal passive R (pins 1 at x=-5.08, 2 at x=+5.08)
    syms["R"] = """  (symbol "R" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "R" (at 0 2.54 0) (effects (font (size 1.15 1.15))))
    (property "Value" "R" (at 0 -2.54 0) (effects (font (size 1.1 1.1))))
    (property "Footprint" "Resistor_SMD:R_0805_2012Metric" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "R_0_1" (rectangle (start -2.54 1.016) (end 2.54 -1.016) (stroke (width 0.254) (type default)) (fill (type none))))
    (symbol "R_1_1"
      (pin passive line (at -5.08 0 0) (length 2.54) (name "~" (effects (font (size 1 1)))) (number "1" (effects (font (size 1 1)))))
      (pin passive line (at 5.08 0 180) (length 2.54) (name "~" (effects (font (size 1 1)))) (number "2" (effects (font (size 1 1)))))
    )
  )"""

    # Vertical Capacitor (pins 1 at y=+5.08, 2 at y=-5.08)
    syms["C"] = """  (symbol "C" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "C" (at 2.54 1.27 0) (effects (font (size 1.15 1.15)) (justify left)))
    (property "Value" "C" (at 2.54 -1.27 0) (effects (font (size 1.1 1.1)) (justify left)))
    (property "Footprint" "Capacitor_SMD:C_0805_2012Metric" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "C_0_1"
      (polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.4) (type default)) (fill (type none)))
      (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.4) (type default)) (fill (type none)))
    )
    (symbol "C_1_1"
      (pin passive line (at 0 5.08 270) (length 4.318) (name "~" (effects (font (size 1 1)))) (number "1" (effects (font (size 1 1)))))
      (pin passive line (at 0 -5.08 90) (length 4.318) (name "~" (effects (font (size 1 1)))) (number "2" (effects (font (size 1 1)))))
    )
  )"""

    # Polarized Capacitor (1=+ top y=+5.08, 2=- bot y=-5.08)
    syms["CP"] = """  (symbol "CP" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "C" (at 2.54 1.27 0) (effects (font (size 1.15 1.15)) (justify left)))
    (property "Value" "CP" (at 2.54 -1.27 0) (effects (font (size 1.1 1.1)) (justify left)))
    (property "Footprint" "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "CP_0_1"
      (rectangle (start -2.032 0.762) (end 2.032 1.27) (stroke (width 0.254) (type default)) (fill (type outline)))
      (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.4) (type default)) (fill (type none)))
      (polyline (pts (xy -1.524 2.032) (xy -0.508 2.032)) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy -1.016 1.524) (xy -1.016 2.54)) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "CP_1_1"
      (pin passive line (at 0 5.08 270) (length 3.81) (name "+" (effects (font (size 1 1)))) (number "1" (effects (font (size 1 1)))))
      (pin passive line (at 0 -5.08 90) (length 4.318) (name "-" (effects (font (size 1 1)))) (number "2" (effects (font (size 1 1)))))
    )
  )"""

    # Horizontal Inductor / Ferrite (1 left -5.08, 2 right +5.08)
    syms["L"] = """  (symbol "L" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "L" (at 0 2.54 0) (effects (font (size 1.15 1.15))))
    (property "Value" "L" (at 0 -2.54 0) (effects (font (size 1.1 1.1))))
    (property "Footprint" "Inductor_SMD:L_1210_3225Metric" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "L_0_1"
      (arc (start -2.54 0) (mid -1.27 1.27) (end 0 0) (stroke (width 0.254) (type default)) (fill (type none)))
      (arc (start 0 0) (mid 1.27 1.27) (end 2.54 0) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "L_1_1"
      (pin passive line (at -5.08 0 0) (length 2.54) (name "~" (effects (font (size 1 1)))) (number "1" (effects (font (size 1 1)))))
      (pin passive line (at 5.08 0 180) (length 2.54) (name "~" (effects (font (size 1 1)))) (number "2" (effects (font (size 1 1)))))
    )
  )"""

    # Fuse (1 left -5.08, 2 right +5.08)
    syms["FUSE"] = """  (symbol "FUSE" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "F" (at 0 2.54 0) (effects (font (size 1.15 1.15))))
    (property "Value" "FUSE" (at 0 -2.54 0) (effects (font (size 1.1 1.1))))
    (property "Footprint" "Fuse:Fuse_1206_3216Metric" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "FUSE_0_1"
      (rectangle (start -2.54 1.016) (end 2.54 -1.016) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy -2.54 0) (xy 2.54 0)) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "FUSE_1_1"
      (pin passive line (at -5.08 0 0) (length 2.54) (name "~" (effects (font (size 1 1)))) (number "1" (effects (font (size 1 1)))))
      (pin passive line (at 5.08 0 180) (length 2.54) (name "~" (effects (font (size 1 1)))) (number "2" (effects (font (size 1 1)))))
    )
  )"""

    # Diode (KiCad SMD footprint: pin 1 = K, pin 2 = A. Put 2(A) left -5.08, 1(K) right +5.08)
    syms["DIODE"] = """  (symbol "DIODE" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "D" (at 0 2.54 0) (effects (font (size 1.15 1.15))))
    (property "Value" "DIODE" (at 0 -2.54 0) (effects (font (size 1.1 1.1))))
    (property "Footprint" "Diode_SMD:D_SMA" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "DIODE_0_1"
      (polyline (pts (xy 1.27 -1.27) (xy 1.27 1.27)) (stroke (width 0.35) (type default)) (fill (type none)))
      (polyline (pts (xy -1.27 1.27) (xy 1.27 0) (xy -1.27 -1.27) (xy -1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "DIODE_1_1"
      (pin passive line (at -5.08 0 0) (length 3.81) (name "A" (effects (font (size 1 1)))) (number "2" (effects (font (size 1 1)))))
      (pin passive line (at 5.08 0 180) (length 3.81) (name "K" (effects (font (size 1 1)))) (number "1" (effects (font (size 1 1)))))
    )
  )"""

    # Bidirectional TVS (1 top +5.08, 2 bot -5.08)
    syms["TVS_BI"] = """  (symbol "TVS_BI" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "D" (at 2.54 1.27 0) (effects (font (size 1.15 1.15)) (justify left)))
    (property "Value" "SMBJ18CA" (at 2.54 -1.27 0) (effects (font (size 1.1 1.1)) (justify left)))
    (property "Footprint" "Diode_SMD:D_SMB" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "TVS_BI_0_1"
      (polyline (pts (xy -1.27 1.905) (xy 1.27 1.905) (xy 0 0) (xy -1.27 1.905)) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy -1.27 -1.905) (xy 1.27 -1.905) (xy 0 0) (xy -1.27 -1.905)) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy -1.27 0) (xy 1.27 0)) (stroke (width 0.35) (type default)) (fill (type none)))
    )
    (symbol "TVS_BI_1_1"
      (pin passive line (at 0 5.08 270) (length 3.175) (name "1" (effects (font (size 1 1)))) (number "1" (effects (font (size 1 1)))))
      (pin passive line (at 0 -5.08 90) (length 3.175) (name "2" (effects (font (size 1 1)))) (number "2" (effects (font (size 1 1)))))
    )
  )"""

    # LED (2=A left -5.08, 1=K right +5.08)
    syms["LED"] = """  (symbol "LED" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "D" (at 0 2.54 0) (effects (font (size 1.15 1.15))))
    (property "Value" "LED" (at 0 -2.54 0) (effects (font (size 1.1 1.1))))
    (property "Footprint" "LED_SMD:LED_0805_2012Metric" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "LED_0_1"
      (polyline (pts (xy 1.27 -1.27) (xy 1.27 1.27)) (stroke (width 0.35) (type default)) (fill (type none)))
      (polyline (pts (xy -1.27 1.27) (xy 1.27 0) (xy -1.27 -1.27) (xy -1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "LED_1_1"
      (pin passive line (at -5.08 0 0) (length 3.81) (name "A" (effects (font (size 1 1)))) (number "2" (effects (font (size 1 1)))))
      (pin passive line (at 5.08 0 180) (length 3.81) (name "K" (effects (font (size 1 1)))) (number "1" (effects (font (size 1 1)))))
    )
  )"""

    # NMOS SOT-23 (1=G left -7.62, 2=S bot -7.62, 3=D top +7.62)
    syms["NMOS"] = make_rect_symbol(
        "NMOS", "Q", "Package_TO_SOT_SMD:SOT-23", 5.08, 3.81,
        left_pins=[("1", "G", "passive", 0.0)],
        right_pins=[("3", "D", "passive", 1.27), ("2", "S", "passive", -1.27)],
    )

    # LM4040BIM3-2.5 SOT-23 (1=K, 2=A, 3=NC)
    syms["LM4040"] = make_rect_symbol(
        "LM4040", "U", "Package_TO_SOT_SMD:SOT-23", 6.35, 5.08,
        left_pins=[("1", "K_2V5", "passive", 2.54), ("2", "A_GND", "passive", -2.54)],
        right_pins=[("3", "NC", "no_connect", 0.0)],
    )

    for part,vin,vo in [("LM317", "3","2"),("LM337","2","3")]:
        syms[part]=make_rect_symbol(part,"U","Package_TO_SOT_THT:TO-220-3_Vertical",7.62,5.08,
            left_pins=[(vin,"IN","power_in",0)], right_pins=[(vo,"OUT","power_out",0)],
            bot_pins=[("1","ADJ","passive",0)] if part=="LM317" else [],
            top_pins=[("1","ADJ","passive",0)] if part=="LM337" else [])

    # A0524S-2WR3 SIP (1=+Vin, 2=-Vin, 4=-Vo, 5=0V, 6=+Vo)
    syms["A0524S"] = make_rect_symbol(
        "A0524S", "PS", "LV10:Mornsun_A0524S-2WR3", 8.89, 7.62,
        left_pins=[("1", "+VIN", "power_in", 2.54), ("2", "-VIN", "power_in", -2.54)],
        right_pins=[("6", "+VO", "passive", 5.08), ("5", "0V", "passive", 0.0), ("4", "-VO", "passive", -5.08)],
    )

    # MCP4922 SOIC-14
    syms["MCP4922"] = make_rect_symbol(
        "MCP4922", "U", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm", 11.43, 17.78,
        left_pins=[
            ("1", "VDD", "power_in", 12.7),
            ("9", "~{SHDN}", "input", 7.62),
            ("3", "~{CS}", "input", 2.54),
            ("4", "SCK", "input", -2.54),
            ("5", "SDI", "input", -7.62),
            ("8", "~{LDAC}", "input", -12.7),
            ("12", "VSS", "power_in", -15.24),
        ],
        right_pins=[
            ("13", "VREFA", "input", 12.7),
            ("14", "VOUTA", "output", 7.62),
            ("11", "VREFB", "input", 2.54),
            ("10", "VOUTB", "output", -2.54),
            ("2", "NC2", "no_connect", -7.62),
            ("6", "NC6", "no_connect", -11.43),
            ("7", "NC7", "no_connect", -15.24),
        ],
    )

    # OPA2192ID Dual Op-Amp SOIC-8 (single clean block with Ch A & Ch B + rails)
    syms["OPA2192_DUAL"] = make_rect_symbol(
        "OPA2192_DUAL", "U", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", 10.16, 12.7,
        left_pins=[
            ("3", "IN1+", "input", 7.62),
            ("2", "IN1-", "input", 2.54),
            ("5", "IN2+", "input", -2.54),
            ("6", "IN2-", "input", -7.62),
        ],
        right_pins=[
            ("1", "OUT1", "output", 5.08),
            ("7", "OUT2", "output", -5.08),
        ],
        top_pins=[("8", "V+", "power_in", 0.0)],
        bot_pins=[("4", "V-", "power_in", 0.0)],
    )

    # G5V-2 DPDT Relay
    syms["G5V2"] = make_rect_symbol(
        "G5V2", "K", "LV10:Omron_G5V-2_D1", 10.16, 11.43,
        left_pins=[
            ("1", "COIL+", "passive", 7.62),
            ("16", "COIL-", "passive", 2.54),
            ("4", "COM1", "passive", -2.54),
            ("13", "COM2", "passive", -7.62),
        ],
        right_pins=[
            ("6", "NC1", "passive", 7.62),
            ("8", "NO1", "passive", 2.54),
            ("11", "NC2", "passive", -2.54),
            ("9", "NO2", "passive", -7.62),
        ],
    )

    # EC11 Rotary Encoder
    syms["EC11"] = make_rect_symbol(
        "EC11", "SW", "Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm", 8.89, 10.16,
        left_pins=[("A", "A", "passive", 5.08), ("C", "COM", "passive", 0.0), ("B", "B", "passive", -5.08)],
        right_pins=[("S1", "SW1", "passive", 5.08), ("S2", "SW2", "passive", 0.0), ("MP", "SHLD", "passive", -5.08)],
    )

    # Headers & Terminal Blocks
    syms["CONN_1x15"] = make_rect_symbol(
        "CONN_1x15", "J", "Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical", 8.89, 20.32,
        left_pins=[],
        right_pins=[(str(i), ["EN","VP","VN","IO34","IO35","IO32","IO33","IO25","IO26","IO27","IO14","IO12","IO13","GND","VIN"][i-1], "passive", 17.78 - (i - 1) * 2.54) for i in range(1, 16)],
    )
    syms["CONN_1x15_R"] = make_rect_symbol(
        "CONN_1x15_R", "J", "Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical", 8.89, 20.32,
        left_pins=[(str(i), ["IO23","IO22","TX0","RX0","IO21","IO19","IO18","IO5","IO17","IO16","IO4","IO2","IO15","GND","3V3"][i-1], "passive", 17.78 - (i - 1) * 2.54) for i in range(1, 16)],
        right_pins=[],
    )
    syms["CONN_1x04"] = make_rect_symbol(
        "CONN_1x04", "J", "Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical", 7.62, 6.35,
        left_pins=[],
        right_pins=[("1", "GND", "passive", 3.81), ("2", "3V3", "passive", 1.27), ("3", "SCL", "passive", -1.27), ("4", "SDA", "passive", -3.81)],
    )
    syms["CONN_1x02"] = make_rect_symbol(
        "CONN_1x02", "J", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", 6.35, 3.81,
        left_pins=[("1", "1", "passive", 1.27)],
        right_pins=[("2", "2", "passive", 1.27)],
    )
    syms["TERM_2"] = make_rect_symbol(
        "TERM_2", "J", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", 7.62, 3.81,
        left_pins=[("1", "1", "passive", 1.27), ("2", "2", "passive", -1.27)],
        right_pins=[],
    )
    syms["TERM_3"] = make_rect_symbol(
        "TERM_3", "J", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal", 7.62, 5.08,
        left_pins=[],
        right_pins=[("1", "+V", "passive", 2.54), ("2", "COM", "passive", 0.0), ("3", "-V", "passive", -2.54)],
    )
    syms["TP"] = """  (symbol "TP" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom no) (on_board yes)
    (property "Reference" "TP" (at 0 2.54 0) (effects (font (size 1.1 1.1))))
    (property "Value" "TP" (at 0 -2.54 0) (effects (font (size 1.0 1.0))))
    (property "Footprint" "TestPoint:TestPoint_Pad_D1.5mm" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "TP_0_1" (circle (center 0 0) (radius 1.016) (stroke (width 0.254) (type default)) (fill (type none))))
    (symbol "TP_1_1" (pin passive line (at -2.54 0 0) (length 1.524) (name "~" (effects (font (size 1 1)))) (number "1" (effects (font (size 1 1))))))
  )"""
    syms["MOUNT"] = """  (symbol "MOUNT" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom no) (on_board yes)
    (property "Reference" "H" (at 0 2.54 0) (effects (font (size 1.1 1.1))))
    (property "Value" "M3" (at 0 -2.54 0) (effects (font (size 1.0 1.0))))
    (property "Footprint" "MountingHole:MountingHole_3.2mm_M3" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "MOUNT_0_1" (circle (center 0 0) (radius 1.27) (stroke (width 0.254) (type default)) (fill (type none))))
    (symbol "MOUNT_1_1")
  )"""

    # Power symbols + PWR_FLAG
    for pwr_name in ["+5V", "+3V3", "+3V3A", "+16V5", "-16V5"]:
        syms[pwr_name] = make_power_symbol(pwr_name, is_gnd=False)
    syms["GND"] = make_power_symbol("GND", is_gnd=True)
    syms["PWR_FLAG"] = make_pwr_flag_symbol()

    lib_text = '(kicad_symbol_lib (version 20241209) (generator "lv10_proto_gen")\n' + "\n".join(syms.values()) + "\n)\n"
    (KICAD_DIR / "LV10_ESP32_Proto.kicad_sym").write_text(lib_text, encoding="utf-8")
    return syms


# ==============================================================================
# 3. SCHEMATIC BUILDER (.kicad_sch) — EXPLICIT ORTHOGONAL WIRING
# ==============================================================================
@dataclass
class CompDef:
    ref: str
    sym: str
    val: str
    fp: str
    sch_x: float
    sch_y: float
    sch_rot: int = 0
    pcb_x: float = 0.0
    pcb_y: float = 0.0
    pcb_rot: float = 0.0
    in_bom: bool = True
    uuid_str: str = ""
    pin_nets: Dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        if not self.uuid_str:
            self.uuid_str = uid(f"comp:{self.ref}")


class SchematicBuilder:
    def __init__(self, syms: Dict[str, str]):
        self.syms = syms
        self.items: List[str] = []
        self.comps: List[CompDef] = []
        self.pwr_idx = 0

    def add_box(self, x1: float, y1: float, x2: float, y2: float, title: str):
        self.items.append(
            f'  (rectangle (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f}) '
            f'(stroke (width 0.30) (type default)) (fill (type none)) (uuid "{uid(f"box:{title}")}"))'
        )
        self.items.append(
            f'  (text "{title}" (exclude_from_sim no) (at {x1 + 2.54:.2f} {y1 + 5.08:.2f} 0) '
            f'(effects (font (size 1.9 1.9) (bold yes)) (justify left)) (uuid "{uid(f"btxt:{title}")}"))'
        )

    def add_note(self, x: float, y: float, text: str, size: float = 1.27):
        self.items.append(
            f'  (text "{text}" (exclude_from_sim no) (at {x:.2f} {y:.2f} 0) '
            f'(effects (font (size {size:.2f} {size:.2f})) (justify left)) (uuid "{uid(f"note:{x}:{y}:{text}")}"))'
        )

    def wire(self, x1: float, y1: float, x2: float, y2: float):
        if abs(x1 - x2) < 1e-4 and abs(y1 - y2) < 1e-4:
            return
        self.items.append(
            f'  (wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) '
            f'(stroke (width 0) (type default)) (uuid "{uid(f"w:{len(self.items)}:{x1}:{y1}:{x2}:{y2}")}"))'
        )

    def wires(self, pts: List[Tuple[float, float]]):
        for p1, p2 in zip(pts, pts[1:]):
            self.wire(p1[0], p1[1], p2[0], p2[1])

    def junction(self, x: float, y: float):
        self.items.append(
            f'  (junction (at {x:.2f} {y:.2f}) (diameter 0) (color 0 0 0 0) (uuid "{uid(f"j:{len(self.items)}:{x}:{y}")}"))'
        )

    def label(self, text: str, x: float, y: float, rot: int = 0):
        just = "right bottom" if rot == 180 else "left bottom"
        self.items.append(
            f'  (label "{text}" (at {x:.2f} {y:.2f} {rot}) (effects (font (size 1.15 1.15)) (justify {just})) '
            f'(uuid "{uid(f"lbl:{len(self.items)}:{text}:{x}:{y}")}"))'
        )

    def nc(self, x: float, y: float):
        self.items.append(f'  (no_connect (at {x:.2f} {y:.2f}) (uuid "{uid(f"nc:{len(self.items)}:{x}:{y}")}"))')

    def place_power(self, pwr_name: str, x: float, y: float, rot: int = 0):
        self.pwr_idx += 1
        ref = f"#PWR{self.pwr_idx:03d}" if pwr_name != "PWR_FLAG" else f"#FLG{self.pwr_idx:03d}"
        u = uid(f"pwr:{self.pwr_idx}:{pwr_name}:{x}:{y}")
        p_u = uid(f"pwrpin:{self.pwr_idx}")
        self.items.append(
            f'  (symbol (lib_id "LV10P:{pwr_name}") (at {x:.2f} {y:.2f} {rot}) (unit 1) '
            f'(exclude_from_sim no) (in_bom no) (on_board yes) (dnp no) (uuid "{u}") '
            f'(property "Reference" "{ref}" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.0 1.0)) (hide yes))) '
            f'(property "Value" "{pwr_name}" (at {x:.2f} {y + ((3.8 if pwr_name == "GND" else -3.8) * (-1 if rot==180 else 1)):.2f} 0) (effects (font (size 1.05 1.05)))) '
            f'(property "Footprint" "" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.0 1.0)) (hide yes))) '
            f'(property "Datasheet" "" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.0 1.0)) (hide yes))) '
            f'(pin "1" (uuid "{p_u}")) '
            f'(instances (project "LV10_ESP32_Proto" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))'
            f')'
        )

    def add_comp(self, c: CompDef, pin_nums: List[str], ref_off=(0, -3.5), val_off=(0, 3.5)):
        if (c.sym in ("C","CP") and not c.sch_rot) or c.sym=="TVS_BI" or (c.sym in ("R","DIODE") and c.sch_rot%180):
            ref_off=(3.9,-1.65)
            val_off=(5.1 if len(c.val)>6 else 4.35,1.65)
        if c.ref in ("C1","C2","C3","C4"):val_off=(4.5,2.8)
        if c.ref in ("C5","C6","C7","C8"):val_off=(4.1,2.8)
        if c.ref=="U3":val_off=(16,10.5)
        if c.ref in ("U4","U5"):val_off=(0,-10 if c.ref=="U4" else 10)
        self.comps.append(c)
        pin_sexps = " ".join(f'(pin "{pn}" (uuid "{uid(f"pin:{c.ref}:{pn}")}"))' for pn in pin_nums)
        in_bom = "yes" if c.in_bom else "no"
        self.items.append(
            f'  (symbol (lib_id "LV10P:{c.sym}") (at {c.sch_x:.2f} {c.sch_y:.2f} {c.sch_rot}) (unit 1) '
            f'(exclude_from_sim no) (in_bom {in_bom}) (on_board yes) (dnp no) (uuid "{c.uuid_str}") '
            f'(property "Reference" "{c.ref}" (at {c.sch_x + ref_off[0]:.2f} {c.sch_y + ref_off[1]:.2f} {c.sch_rot%180}) (effects (font (size 1.15 1.15) (bold yes)))) '
            f'(property "Value" "{c.val}" (at {c.sch_x + val_off[0]:.2f} {c.sch_y + val_off[1]:.2f} {c.sch_rot%180}) (effects (font (size 1.05 1.05)))) '
            f'(property "Footprint" "{c.fp}" (at {c.sch_x:.2f} {c.sch_y:.2f} 0) (effects (font (size 1.0 1.0)) (hide yes))) '
            f'(property "Datasheet" "" (at {c.sch_x:.2f} {c.sch_y:.2f} 0) (effects (font (size 1.0 1.0)) (hide yes))) '
            f'{pin_sexps} '
            f'(instances (project "LV10_ESP32_Proto" (path "/{ROOT_UUID}" (reference "{c.ref}") (unit 1))))'
            f')'
        )

    def write(self):
        # Embed only used symbols in lib_symbols
        used_lib_syms = "\n".join(
            s.replace(f'(symbol "{k}"', f'(symbol "LV10P:{k}"', 1) for k, s in self.syms.items()
        )
        sch = f"""(kicad_sch
  (version 20250114)
  (generator "eeschema")
  (generator_version "10.0")
  (uuid "{ROOT_UUID}")
  (paper "A1")
  (title_block
    (title "LV10 ESP32 | AC/DC source")
    (date "2026-12-16")
    (rev "1.1")
    (company "MachNguonDaNang")
    (comment 1 "LOW VOLTAGE ONLY | 10 V max (RMS or DC)")
    (comment 2 "MCP4922 / OPA2192 / G5V-2")
  )
  (lib_symbols
{used_lib_syms}
  )
  (text "LV10_ESP32_Proto  |  PROTOTYPE v1.1  |  3 mV .. 10 V (DC+- & AC 50/400/1000 Hz)" (exclude_from_sim no) (at 15.24 15.24 0) (effects (font (size 3.0 3.0) (bold yes)) (justify left)) (uuid "{uid("hdr1")}"))
  (text "Regulated J1 (5.2 V) -> A0524S-2WR3 (+-24V) -> LM317/LM337 (+/-16.5 V). Always keep J6 ARM open until analog rails pass verification." (exclude_from_sim no) (at 15.24 21.59 0) (effects (font (size 1.4 1.4)) (justify left)) (uuid "{uid("hdr2")}"))
{chr(10).join(self.items)}
  (sheet_instances
    (path "/" (page "1"))
  )
)
"""
        (KICAD_DIR / "LV10_ESP32_Proto.kicad_sch").write_text(sch, encoding="utf-8")


# ==============================================================================
# 4. DESIGN DEFINITION (SCHEMATIC + PCB COORDINATES + NETLIST)
# ==============================================================================
def build_design() -> SchematicBuilder:
    syms = build_symbol_library()
    sb = SchematicBuilder(syms)

    # Shorthand footprint constants
    FP_R0805 = "Resistor_SMD:R_0805_2012Metric"
    FP_R1206 = "Resistor_SMD:R_1206_3216Metric"
    FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
    FP_CP = "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm"
    FP_L1210 = "Inductor_SMD:L_1210_3225Metric"
    FP_L0805 = "Inductor_SMD:L_0805_2012Metric"
    FP_SMA = "Diode_SMD:D_SMA"
    FP_SMB = "Diode_SMD:D_SMB"
    FP_SOD123 = "Diode_SMD:D_SOD-123"
    FP_LED = "LED_SMD:LED_0805_2012Metric"
    FP_SOT23 = "Package_TO_SOT_SMD:SOT-23"
    FP_TO220 = "Package_TO_SOT_THT:TO-220-3_Vertical"
    FP_SOIC8 = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
    FP_SOIC14 = "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm"
    FP_RELAY = "LV10:Omron_G5V-2_D1"
    FP_EC11 = "Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm"
    FP_DCDC = "LV10:Mornsun_A0524S-2WR3"
    FP_HDR15 = "Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical"
    FP_HDR4 = "Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical"
    FP_HDR2 = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
    FP_TB2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
    FP_TB3 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal"
    FP_TP = "TestPoint:TestPoint_Pad_D1.5mm"
    FP_MH = "MountingHole:MountingHole_3.2mm_M3"
    FP_FUSE = "Fuse:Fuse_1206_3216Metric"

    # --------------------------------------------------------------------------
    # SECTION 01: POWER INPUT, COMMON GND DC-DC (+-24V) & +/-16.5 V REGULATORS
    # --------------------------------------------------------------------------
    sb.add_box(15.24, 27.94, 294.64, 177.80, "01 / POWER INPUT + COMMON GND +-24V -> +/-16.5 V REGULATED RAILS")

    # J_5V_EXT -> D_5V -> F1 -> +5V (PCB bottom-left near x=34, y=75)

    sb.add_comp(CompDef(
        "J1", "TERM_2", "5V_IN", FP_TB2, 43.18, 53.34, 180, 47.0, 81.0, 180,
        pin_nets={"1": "+5V_EXT", "2": "GND"}
    ), ["1", "2"], ref_off=(0, -6.5), val_off=(0, 6.5))

    def pin_pos(cx: float, cy: float, rot: int, px: float, py: float) -> Tuple[float, float]:
        rad = math.radians(rot)
        rx = px * math.cos(rad) - py * math.sin(rad)
        ry = px * math.sin(rad) + py * math.cos(rad)
        return (round(cx + rx, 2), round(cy - ry, 2))

    # Fix J_5V_EXT pin positions: rot=180 -> pin1(-12.7,+1.27) -> (+12.7,-1.27) -> (55.88, 54.61); pin2 -> (55.88, 52.07)
    p5v1 = pin_pos(43.18, 53.34, 180, -12.7, 1.27)   # pin 1 (+5V_EXT) = (55.88, 54.61)
    p5v2 = pin_pos(43.18, 53.34, 180, -12.7, -1.27)  # pin 2 (GND)     = (55.88, 52.07)
    sb.wire(p5v2[0], p5v2[1], 60.96, p5v2[1])
    sb.wires([(60.96,p5v2[1]),(60.96,45.72),(68.58,45.72)])
    sb.place_power("GND",68.58,45.72,0)
    sb.place_power("PWR_FLAG",60.96,45.72,0)
    sb.junction(60.96,45.72)

    # D_5V (B340A-13-F) at (71.12, 54.61) -> 2(A) left (66.04, 54.61), 1(K) right (76.20, 54.61)
    sb.add_comp(CompDef(
        "D4", "DIODE", "B340A-13-F", FP_SMA, 71.12, 54.61, 0, 33.5, 83.0, 0,
        pin_nets={"2": "+5V_EXT", "1": "+5V_PROT"}
    ), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.wire(p5v1[0], p5v1[1], 66.04, 54.61)

    # F1 (1.1 A PTC) at (88.90, 54.61) -> 1 left (83.82, 54.61), 2 right (93.98, 54.61)
    sb.add_comp(CompDef(
        "F1", "FUSE", "1.1A PTC", FP_FUSE, 88.90, 54.61, 0, 33.5, 78.0, 0,
        pin_nets={"1": "+5V_PROT", "2": "+5V"}
    ), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.wire(76.20, 54.61, 83.82, 54.61)

    # +5V Bus node at (101.60, 54.61) -> feeds C_5V_1, C_5V_2, R_LED1, PS1
    sb.wire(93.98, 54.61, 134.62, 54.61)
    sb.place_power("+5V", 101.60, 46.99, 0)
    sb.wire(101.60, 54.61, 101.60, 46.99)
    sb.junction(101.60, 54.61)
    sb.place_power("PWR_FLAG", 91.44, 46.99, 0)
    sb.wire(101.60, 46.99, 91.44, 46.99)

    # C_5V_1 (10uF), C_5V_2 (100nF) decoupling on +5V
    sb.add_comp(CompDef("C9", "C", "10uF", FP_C0805, 109.22, 64.77, 0, 44.5, 62.0, 90,
                        pin_nets={"1": "+5V", "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wire(109.22, 54.61, 109.22, 59.69)
    sb.junction(109.22, 54.61)
    sb.wire(109.22, 69.85, 109.22, 72.39)
    sb.place_power("GND", 109.22, 72.39, 0)

    sb.add_comp(CompDef("C10", "C", "100nF", FP_C0805, 121.92, 64.77, 0, 47.5, 62.0, 90,
                        pin_nets={"1": "+5V", "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wire(121.92, 54.61, 121.92, 59.69)
    sb.junction(121.92, 54.61)
    sb.wire(121.92, 69.85, 121.92, 72.39)
    sb.place_power("GND", 121.92, 72.39, 0)

    # Power LED (R_LED1 1k + LED_PWR green)
    sb.add_comp(CompDef("R1", "R", "1k", FP_R0805, 106.68, 86.36, 0, 46.5, 70.0, 0,
                        pin_nets={"1": "+5V", "2": "LED_PWR_A"}), ["1", "2"], ref_off=(0, -3.0), val_off=(0, 3.0))
    sb.add_comp(CompDef("D12", "LED", "GREEN", FP_LED, 121.92, 86.36, 0, 46.5, 73.5, 0,
                        pin_nets={"2": "LED_PWR_A", "1": "GND"}), ["1", "2"], ref_off=(0, -3.0), val_off=(0, 3.0))
    sb.place_power("+5V", 99.06, 81.28, 0)
    sb.wire(99.06, 81.28, 99.06, 86.36)
    sb.wire(99.06, 86.36, 101.60, 86.36)
    sb.wire(111.76, 86.36, 116.84, 86.36)
    sb.wire(127.00, 86.36, 129.54, 86.36)
    sb.place_power("GND", 129.54, 86.36, 0)

    # PS1 A0524S-2WR3 at (148.59, 57.15)
    # Left pins: 1(+VIN) at (134.62, 54.61), 2(-VIN) at (134.62, 59.69)
    # Right pins: 6(+VO) at (162.56, 52.07), 5(0V) at (162.56, 57.15), 4(-VO) at (162.56, 62.23)
    sb.add_comp(CompDef(
        "PS1", "A0524S", "A0524S-2WR3", FP_DCDC, 148.59, 57.15, 0, 53.0, 14.0, 0,
        pin_nets={"1": "+5V", "2": "GND", "6": "VPOS_MOD", "5": "GND", "4": "VNEG_MOD"}
    ), ["1", "2", "4", "5", "6"], ref_off=(0, -10.5), val_off=(0, 10.5))
    sb.wire(134.62, 59.69, 132.08, 59.69)
    sb.wire(132.08, 59.69, 132.08, 63.50)
    sb.place_power("GND", 132.08, 63.50, 0)
    sb.wire(162.56, 57.15, 167.64, 57.15)
    sb.place_power("GND", 167.64, 57.15, 0)

    # Optional external +-24V header J_PWR_EXT at (148.59, 86.36)
    # Right pins: 1(+V) at (161.29, 83.82), 2(COM) at (161.29, 86.36), 3(-V) at (161.29, 88.90)
    sb.add_comp(CompDef(
        "J2", "TERM_3", "+/-24V_EXT", FP_TB3, 148.59, 86.36, 0, 72.0, 10.0, 0,
        pin_nets={"1": "VPOS_MOD", "2": "GND", "3": "VNEG_MOD"}
    ), ["1", "2", "3"], ref_off=(0, -7.5), val_off=(0, 7.5))
    sb.wires([(161.29,86.36),(171.45,86.36),(171.45,93.98)])
    sb.place_power("GND", 171.45, 93.98, 0)

    # Separate input diodes allow J2 only when PS1 has been omitted.
    sb.wire(162.56,52.07,172.72,52.07)
    sb.wires([(162.56,62.23),(177.8,62.23),(177.8,129.54)])
    for y,pol in [(83.82,"EXT_P"),(88.90,"EXT_N")]:
        ey=y+(-5.08 if pol=="EXT_P" else 15.24)
        sb.wires([(161.29,y),(163.83,y),(163.83,ey),(166.37,ey)])
        sb.label(pol,166.37,ey)
    for ref,y,rot,a,b in [("D14",82.55,0,"EXT_P","RAW_P"),("D15",99.06,180,"EXT_N","RAW_N"),
                          ("D16",39.37,180,"IN_P","+16V5"),("D17",144.78,0,"IN_N","-16V5")]:
        x=200.66 if ref in ("D14","D15") else 269.24
        sb.add_comp(CompDef(ref,"DIODE","SS14",FP_SMA,x,y,rot),["1","2"])
        for k,net in [(-1,a),(1,b)]:
            sb.wire(x+k*5.08,y,x+k*8.89,y)
            if net.startswith(("+","-")): sb.place_power(net,x+k*8.89,y)
            else: sb.label(net,x+k*8.89,y,180 if k<0 else 0)
    for y,sign in [(52.07,"P"),(129.54,"N")]:
        sb.label("RAW_"+sign,196.85,y)
        sb.label("IN_"+sign,222.25,y)

    # --- POSITIVE ANALOG RAIL (+24V_MOD -> D_RP1 -> D_OVP1 -> L1 -> C1/C_RAW1 -> U4 LM317 -> C3/C5/D_CL1 -> +16V5) ---
    # D_RP1 (SS14) at (185.42, 52.07): 2(A)=180.34, 1(K)=190.50
    sb.add_comp(CompDef("D5", "DIODE", "SS14", FP_SMA, 185.42, 52.07, 0, 62.0, 21.0, 0,
                        pin_nets={"2": "VPOS_MOD", "1": "VPOS_RAW"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.wire(172.72, 52.07, 180.34, 52.07)

    # D_OVP1 (SMBJ28A) vertical rot=90 at (196.85, 64.77): 1(K)=top (196.85, 59.69), 2(A)=bot (196.85, 69.85)
    sb.add_comp(CompDef("D7", "DIODE", "SMBJ28A", FP_SMB, 196.85, 64.77, 90, 70.0, 21.0, 90,
                        pin_nets={"1": "VPOS_RAW", "2": "GND"}), ["1", "2"], ref_off=(3.0, -1.5), val_off=(3.0, 1.5))
    sb.wire(190.50, 52.07, 196.85, 52.07)
    sb.wire(196.85, 52.07, 196.85, 59.69)
    sb.junction(196.85, 52.07)
    sb.wire(196.85, 69.85, 196.85, 72.39)
    sb.place_power("GND", 196.85, 72.39, 0)

    # L1 (10uH 1210) at (209.55, 52.07): 1=204.47, 2=214.63
    sb.add_comp(CompDef("L1", "L", "10uH", FP_L1210, 209.55, 52.07, 0, 62.0, 28.0, 0,
                        pin_nets={"1": "VPOS_RAW", "2": "VPOS_FLT"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.wire(196.85, 52.07, 204.47, 52.07)

    # C1 (10uF/50V) & C_RAW1 (100nF) on VPOS_FLT
    sb.add_comp(CompDef("C1", "CP", "10uF/50V", FP_CP, 220.98, 64.77, 0, 69.0, 29.0, 0,
                        pin_nets={"1": "VPOS_FLT", "2": "GND"}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
    sb.wire(214.63, 52.07, 220.98, 52.07)
    sb.wire(220.98, 52.07, 220.98, 59.69)
    sb.junction(220.98, 52.07)
    sb.wire(220.98, 69.85, 220.98, 72.39)
    sb.place_power("GND", 220.98, 72.39, 0)

    sb.add_comp(CompDef("C7", "C", "100nF", FP_C0805, 231.14, 64.77, 0, 61.0, 34.0, 90,
                        pin_nets={"1": "VPOS_FLT", "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wires([(220.98,52.07),(226.06,52.07),(231.14,52.07)])
    sb.junction(226.06,52.07)
    sb.wire(231.14, 52.07, 231.14, 59.69)
    sb.junction(231.14, 52.07)
    sb.wire(231.14, 69.85, 231.14, 72.39)
    sb.place_power("GND", 231.14, 72.39, 0)

    sb.place_power("PWR_FLAG", 226.06, 48.26, 0)
    sb.wire(226.06, 52.07, 226.06, 48.26)

    for sign,ref,part,y,off in [(1,"U4","LM317",52.07,0),(-1,"U5","LM337",129.54,2)]:
        sb.add_comp(CompDef(ref,part,part+"T/NOPB",FP_TO220,248.92,y),["1","2","3"],
                    ref_off=(0,-7.62*sign),val_off=(0,-10.16*sign))
        mid=y+sign*30.48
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
    sb.wire(231.14,52.07,236.22,52.07)

    # Output of U4 -> C3 (10uF/50V), C5 (100nF), D_CL1 (SS14), +16V5 power flag
    sb.wire(261.62, 52.07, 287.02, 52.07)
    sb.add_comp(CompDef("C3", "CP", "10uF/50V", FP_CP, 267.97, 64.77, 0, 78.0, 29.0, 0,
                        pin_nets={"1": "+16V5", "2": "GND"}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
    sb.wire(267.97, 52.07, 267.97, 59.69)
    sb.junction(267.97, 52.07)
    sb.wire(267.97, 69.85, 267.97, 72.39)
    sb.place_power("GND", 267.97, 72.39, 0)

    sb.add_comp(CompDef("C5", "C", "100nF", FP_C0805, 276.86, 64.77, 0, 84.0, 34.0, 90,
                        pin_nets={"1": "+16V5", "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wire(276.86, 52.07, 276.86, 59.69)
    sb.junction(276.86, 52.07)
    sb.wire(276.86, 69.85, 276.86, 72.39)
    sb.place_power("GND", 276.86, 72.39, 0)

    # D_CL1 (SS14) vertical rot=90 at (285.75, 64.77): 1(K)=top=+16V5, 2(A)=bot=GND
    sb.add_comp(CompDef("D9", "DIODE", "SS14", FP_SMA, 285.75, 64.77, 90, 79.0, 21.0, 90,
                        pin_nets={"1": "+16V5", "2": "GND"}), ["1", "2"], ref_off=(3.0, -1.5), val_off=(3.0, 1.5))
    sb.wire(285.75, 52.07, 285.75, 59.69)
    sb.junction(285.75, 52.07)
    sb.wire(285.75, 69.85, 285.75, 72.39)
    sb.place_power("GND", 285.75, 72.39, 0)
    sb.place_power("+16V5", 287.02, 46.99, 0)
    sb.wire(287.02, 52.07, 287.02, 46.99)

    # --- NEGATIVE ANALOG RAIL (VNEG_MOD -> D_RP2 -> D_OVP2 -> L2 -> C2/C_RAW2 -> U5 LM337 -> C4/C6/D_CL2 -> -16V5) ---
    # D_RP2 (SS14) rot=180 at (185.42, 129.54): 1(K)=left=180.34 (VNEG_MOD), 2(A)=right=190.50 (VNEG_RAW)
    sb.add_comp(CompDef("D6", "DIODE", "SS14", FP_SMA, 185.42, 129.54, 180, 62.0, 42.0, 180,
                        pin_nets={"1": "VNEG_MOD", "2": "VNEG_RAW"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.wire(177.8, 129.54, 180.34, 129.54)

    # D_OVP2 (SMBJ28A) rot=90 at (196.85, 142.24): 1(K)=top=GND, 2(A)=bot=VNEG_RAW
    sb.add_comp(CompDef("D8", "DIODE", "SMBJ28A", FP_SMB, 196.85, 142.24, 90, 70.0, 42.0, 270,
                        pin_nets={"1": "GND", "2": "VNEG_RAW"}), ["1", "2"], ref_off=(3.0, -1.5), val_off=(3.0, 1.5))
    sb.wire(196.85, 137.16, 196.85, 135.89)
    sb.place_power("GND", 196.85, 135.89, 180)
    sb.wire(190.50, 129.54, 204.47, 129.54)
    sb.wire(196.85, 147.32, 196.85, 152.40)
    sb.wire(196.85, 152.40, 193.04, 152.40)
    sb.wire(193.04, 152.40, 193.04, 129.54)
    sb.junction(193.04, 129.54)

    # L2 (10uH 1210) at (209.55, 129.54)
    sb.add_comp(CompDef("L2", "L", "10uH", FP_L1210, 209.55, 129.54, 0, 62.0, 48.0, 0,
                        pin_nets={"1": "VNEG_RAW", "2": "VNEG_FLT"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))

    # C2 (10uF/50V, + to GND top, - to VNEG_FLT bot)
    sb.add_comp(CompDef("C2", "CP", "10uF/50V", FP_CP, 220.98, 118.11, 0, 69.5, 52.0, 180,
                        pin_nets={"1": "GND", "2": "VNEG_FLT"}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
    sb.wire(214.63, 129.54, 236.22, 129.54)
    sb.wire(220.98, 123.19, 220.98, 129.54)
    sb.junction(220.98, 129.54)
    sb.wire(220.98, 113.03, 220.98, 110.49)
    sb.place_power("GND", 220.98, 110.49, 180)

    sb.add_comp(CompDef("C8", "C", "100nF", FP_C0805, 231.14, 118.11, 0, 62.5, 53.0, 90,
                        pin_nets={"1": "GND", "2": "VNEG_FLT"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wire(231.14, 123.19, 231.14, 129.54)
    sb.junction(231.14, 129.54)
    sb.wire(231.14, 113.03, 231.14, 110.49)
    sb.place_power("GND", 231.14, 110.49, 180)

    sb.place_power("PWR_FLAG",231.14,133.35,180)
    sb.wire(231.14, 129.54, 231.14, 133.35)

    sb.wire(261.62, 129.54, 287.02, 129.54)
    sb.add_comp(CompDef("C4", "CP", "10uF/50V", FP_CP, 267.97, 118.11, 0, 78.0, 49.0, 180,
                        pin_nets={"1": "GND", "2": "-16V5"}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
    sb.wire(267.97, 123.19, 267.97, 129.54)
    sb.junction(267.97, 129.54)
    sb.wire(267.97, 113.03, 267.97, 110.49)
    sb.place_power("GND", 267.97, 110.49, 180)

    sb.add_comp(CompDef("C6", "C", "100nF", FP_C0805, 276.86, 118.11, 0, 84.0, 54.0, 90,
                        pin_nets={"1": "GND", "2": "-16V5"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wire(276.86, 123.19, 276.86, 129.54)
    sb.junction(276.86, 129.54)
    sb.wire(276.86, 113.03, 276.86, 110.49)
    sb.place_power("GND", 276.86, 110.49, 180)

    # D_CL2 (SS14) rot=90 at (285.75, 118.11): 1(K)=top=GND, 2(A)=bot=-16V5
    sb.add_comp(CompDef("D10", "DIODE", "SS14", FP_SMA, 285.75, 118.11, 90, 79.0, 42.0, 270,
                        pin_nets={"1": "GND", "2": "-16V5"}), ["1", "2"], ref_off=(3.0, -1.5), val_off=(3.0, 1.5))
    sb.wire(285.75, 123.19, 285.75, 129.54)
    sb.junction(285.75, 129.54)
    sb.wire(285.75, 113.03, 285.75, 110.49)
    sb.place_power("GND", 285.75, 110.49, 180)

    sb.place_power("-16V5",287.02,134.62,180)
    sb.wire(287.02,129.54,287.02,134.62)

    # --------------------------------------------------------------------------
    # SECTION 02: ESP32 DEVKIT, OLED 0.96" I2C, EC11 ENCODER & RELAY DRIVERS
    # --------------------------------------------------------------------------
    sb.add_box(15.24, 185.42, 294.64, 386.08, "02 / ESP32 DEVKIT + OLED I2C + EC11 ENCODER + RELAY DRIVERS")

    # J_ESP_L at (43.18, 241.30), J_ESP_R at (116.84, 241.30)
    esp_l_nets = {
        "1": "NC_ESP_EN", "2": "NC_ESP_VP", "3": "NC_ESP_VN", "4": "OUT_FB_N",
        "5": "NC_ESP_35", "6": "ENC_A", "7": "ENC_B", "8": "ENC_SW",
        "9": "RLY_X1", "10": "RLY_DIV10", "11": "NC_ESP_14",
        "12": "NC_ESP_12", "13": "NC_ESP_13", "14": "GND", "15": "DEV_VIN"
    }
    esp_r_nets = {
        "1": "DAC_MOSI", "2": "OLED_SCL", "3": "NC_ESP_TX0", "4": "NC_ESP_RX0",
        "5": "OLED_SDA", "6": "DAC_LDAC_N", "7": "DAC_SCK", "8": "DAC_CS_N",
        "9": "RLY_OUT_EN", "10": "NC_ESP_16", "11": "NC_ESP_4",
        "12": "NC_ESP_2", "13": "NC_ESP_15", "14": "GND", "15": "+3V3"
    }
    sb.add_comp(CompDef(
        "J3", "CONN_1x15", "ESP32_LEFT", FP_HDR15, 43.18, 241.30, 0, 13.0, 21.0, 0,
        pin_nets=esp_l_nets
    ), [str(i) for i in range(1, 16)], ref_off=(0, -23.0), val_off=(0, 23.0))

    sb.add_comp(CompDef(
        "J4", "CONN_1x15_R", "ESP32_RIGHT", FP_HDR15, 116.84, 241.30, 0, 38.4, 21.0, 0,
        pin_nets=esp_r_nets
    ), [str(i) for i in range(1, 16)], ref_off=(0, -23.0), val_off=(0, 23.0))

    # Wire J_ESP_L pins (x = 43.18 + 13.97 = 57.15)
    for idx in range(1, 16):
        px, py = pin_pos(43.18, 241.30, 0, 13.97, 17.78 - (idx - 1) * 2.54)
        net = esp_l_nets[str(idx)]
        if net.startswith("NC_"):
            sb.nc(px, py)
        elif net == "GND":
            sb.wire(px, py, px + 5.08, py)
            sb.place_power("GND", px + 5.08, py, 180)
        elif net == "DEV_VIN":
            sb.wire(px, py, px + 12.70, py)
            sb.label("DEV_VIN",px+12.70,py)

        else:
            sb.wire(px, py, px + 7.62, py)
            sb.label(net, px + 7.62, py, 0)

    # Wire J_ESP_R pins (x = 116.84 - 13.97 = 90.17)
    for idx in range(1, 16):
        px, py = pin_pos(116.84, 241.30, 0, -13.97, 17.78 - (idx - 1) * 2.54)
        net = esp_r_nets[str(idx)]
        if net.startswith("NC_"):
            sb.nc(px, py)
        elif net == "GND":
            sb.wire(px, py, px - 5.08, py)
            sb.place_power("GND", px - 5.08, py, 180)

        elif net == "+3V3":
            sb.wire(px, py, px - 12.70, py)
            sb.place_power("+3V3", px - 12.70, py - 2.54, 0)
            sb.wire(px - 12.70, py, px - 12.70, py - 2.54)
            sb.place_power("PWR_FLAG", px - 12.70, py - 7.62, 0)
            sb.wire(px - 12.70, py - 2.54, px - 12.70, py - 7.62)
        else:
            sb.wire(px, py, px - 7.62, py)
            sb.label(net, px - 7.62, py, 180)

    # C_3V3 decoupling near ESP32
    sb.add_comp(CompDef("C11", "C", "100nF", FP_C0805, 76.20, 276.86, 0, 42.5, 55.0, 0,
                        pin_nets={"1": "+3V3", "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.place_power("+3V3", 76.20, 270.51, 0)
    sb.wire(76.20, 270.51, 76.20, 271.78)
    sb.wire(76.20, 281.94, 76.20, 284.48)
    sb.place_power("GND", 76.20, 284.48, 0)

    # J_OLED + I2C Pull-Ups (R_SCL, R_SDA)
    sb.add_comp(CompDef(
        "J5", "CONN_1x04", "OLED_0.96_I2C", FP_HDR4, 134.62, 213.36, 0, 20.0, 9.0, 270,
        pin_nets={"1": "GND", "2": "+3V3", "3": "OLED_SCL", "4": "OLED_SDA"}
    ), ["1", "2", "3", "4"], ref_off=(0, -8.5), val_off=(0, 8.5))
    # Pins at x = 134.62 + 12.70 = 147.32
    po1 = pin_pos(134.62, 213.36, 0, 12.70, 3.81)   # GND
    po2 = pin_pos(134.62, 213.36, 0, 12.70, 1.27)   # 3V3
    po3 = pin_pos(134.62, 213.36, 0, 12.70, -1.27)  # SCL
    po4 = pin_pos(134.62, 213.36, 0, 12.70, -3.81)  # SDA
    sb.wire(po1[0], po1[1], po1[0] + 5.08, po1[1])
    sb.place_power("GND", po1[0] + 5.08, po1[1] - 2.54, 180)
    sb.wire(po1[0] + 5.08, po1[1], po1[0] + 5.08, po1[1] - 2.54)

    sb.wire(po2[0], po2[1], 189.23, po2[1])
    sb.place_power("+3V3", 189.23, po2[1] - 5.08, 0)
    sb.wire(189.23, po2[1], 189.23, po2[1] - 5.08)

    # Pull-ups R_SCL (vertical rot=90 at 171.45, 204.47 -> pin1 top=3V3, pin2 bot=po3) -> wait, let's place R_SCL horizontal!
    sb.add_comp(CompDef("R2", "R", "4.7k", FP_R0805, 171.45, 214.63, 0, 29.0, 11.0, 0,
                        pin_nets={"1": "OLED_SCL", "2": "+3V3"}), ["1", "2"], ref_off=(0, -3.0), val_off=(0, 3.0))
    sb.wire(po3[0], po3[1], 166.37, 214.63)
    sb.label("OLED_SCL", 154.94, 214.63, 0)
    sb.junction(154.94, 214.63)
    sb.wire(176.53, 214.63, 189.23, 214.63)
    sb.wire(189.23, 214.63, 189.23, po2[1])
    sb.junction(189.23, po2[1])

    sb.add_comp(CompDef("R3", "R", "4.7k", FP_R0805, 171.45, 222.25, 0, 29.0, 14.5, 0,
                        pin_nets={"1": "OLED_SDA", "2": "+3V3"}), ["1", "2"], ref_off=(0, -3.0), val_off=(0, 3.0))
    sb.wires([po4, (152.40, po4[1]), (152.40, 222.25), (166.37, 222.25)])
    sb.label("OLED_SDA", 154.94, 222.25, 0)
    sb.junction(154.94, 222.25)
    sb.wire(176.53, 222.25, 189.23, 222.25)
    sb.wire(189.23, 222.25, 189.23, 214.63)
    sb.junction(189.23, 214.63)

    # EC11 Rotary Encoder + RC debounce (directly wired!)
    sb.add_comp(CompDef(
        "SW1", "EC11", "EC11_ENCODER", FP_EC11, 154.94, 254.00, 0, 12.0, 68.0, 0,
        pin_nets={"A": "ENC_A", "C": "GND", "B": "ENC_B", "S1": "ENC_SW", "S2": "GND", "MP": "GND"}
    ), ["A", "C", "B", "S1", "S2", "MP"], ref_off=(0, -12.5), val_off=(0, 12.5))
    # Left pins of EC11: A(140.97, 248.92), C(140.97, 254.00), B(140.97, 259.08)
    # Right pins: S1(168.91, 248.92), S2(168.91, 254.00), MP(168.91, 259.08)
    sb.wire(140.97, 254.00, 137.16, 254.00)
    sb.place_power("GND",137.16,254.00,180)
    sb.wire(168.91, 254.00, 173.99, 254.00)
    sb.wire(168.91, 259.08, 173.99, 259.08)
    sb.wire(173.99, 254.00, 173.99, 261.62)
    sb.junction(173.99, 259.08)
    sb.place_power("GND", 173.99, 261.62, 0)

    # RC Pullup + Debounce for ENC_A, ENC_B, ENC_SW neatly below SW1
    enc_sigs = [
        ("ENC_A", "R4", "C12", 140.97, 248.92, 134.62, (30.5, 62.0), (30.5, 65.5)),
        ("ENC_B", "R5", "C13", 140.97, 259.08, 149.86, (30.5, 69.0), (30.5, 72.5)),
        ("ENC_SW", "R6", "C14", 168.91, 248.92, 165.10, (36.5, 62.0), (36.5, 65.5)),
    ]
    # Use clean horizontal rows for R_EA/B/S and C_EA/B/S at x=190..230
    for idx, (sig, rref, cref, px, py, _, rpos, cpos) in enumerate(enc_sigs):
        ry = 246.38 + idx * 17.78
        sb.add_comp(CompDef(rref, "R", "10k", FP_R0805, 198.12, ry, 0, rpos[0], rpos[1], 0,
                            pin_nets={"1": "+3V3", "2": sig}), ["1", "2"], ref_off=(0, -3.0), val_off=(0, 3.0))
        sb.add_comp(CompDef(cref, "C", "100nF", FP_C0805, 213.36, ry + 5.08, 0, cpos[0], cpos[1], 0,
                            pin_nets={"1": sig, "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
        sb.place_power("+3V3", 190.50, ry - 2.54, 0)
        sb.wire(190.50, ry - 2.54, 190.50, ry)
        sb.wire(190.50, ry, 193.04, ry)
        sb.wire(203.20, ry, 218.44, ry)
        sb.junction(213.36, ry)
        sb.label(sig, 218.44, ry, 0)
        sb.wire(213.36, ry + 10.16, 213.36, ry + 12.70)
        sb.place_power("GND", 213.36, ry + 12.70, 0)
    # Also label SW1 pins directly
    sb.wire(140.97, 248.92, 137.16, 248.92)
    sb.label("ENC_A", 137.16, 248.92, 180)
    sb.wire(140.97, 259.08, 137.16, 259.08)
    sb.label("ENC_B", 137.16, 259.08, 180)
    sb.wire(168.91, 248.92, 175.26, 248.92)
    sb.label("ENC_SW", 175.26, 248.92, 0)

    # Relay Drivers Q1 (RLY_X1), Q2 (RLY_DIV10), Q3 (RLY_OUT_EN) cleanly placed in x=90..102
    rly_drv_cfg = [
        ("Q1", "R7", "R10", "D1", "RLY_X1", "K1_COIL_N", "+5V", 309.88, (96.0, 35.0)),
        ("Q2", "R8", "R11", "D2", "RLY_DIV10", "K2_COIL_N", "+5V", 335.28, (96.0, 20.0)),
        ("Q3", "R9", "R12", "D3", "RLY_OUT_EN", "K3_COIL_N", "K3_COIL_P", 360.68, (96.0, 50.0)),
    ]
    for qref, rg, rpd, dref, gate_in, coil_n, coil_p, y_row, base_xy in rly_drv_cfg:
        bx, by = base_xy
        sb.add_comp(CompDef(rg, "R", "220R", FP_R0805, 55.88, y_row, 0, bx - 5.0, by, 90,
                            pin_nets={"1": gate_in, "2": f"{qref}_G"}), ["1", "2"], ref_off=(0, -3.0), val_off=(0, 3.0))
        sb.label(gate_in, 48.26, y_row, 180)
        sb.wire(48.26, y_row, 50.80, y_row)

        sb.add_comp(CompDef(rpd, "R", "10k", FP_R0805, 68.58, y_row + 7.62, 90, bx - 5.0, by + 5.0, 90,
                            pin_nets={"1": f"{qref}_G", "2": "GND"}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
        sb.add_comp(CompDef(qref, "NMOS", "AO3400A", FP_SOT23, 83.82, y_row, 0, bx, by + 2.5, 0,
                            pin_nets={"1": f"{qref}_G", "2": "GND", "3": coil_n}), ["1", "2", "3"], ref_off=(0, -5.5), val_off=(0, 5.5))
        sb.wire(60.96, y_row, 73.66, y_row)
        sb.junction(68.58, y_row)
        sb.wire(68.58, y_row, 68.58, y_row + 2.54)
        sb.wire(68.58, y_row + 12.70, 68.58, y_row + 15.24)
        sb.place_power("GND", 68.58, y_row + 15.24, 0)
        # Q S pin (93.98, y_row + 1.27) -> GND
        sb.wire(93.98, y_row + 1.27, 99.06, y_row + 1.27)
        sb.place_power("GND", 99.06, y_row + 3.81, 0)
        sb.wire(99.06, y_row + 1.27, 99.06, y_row + 3.81)
        # Q D pin (93.98, y_row - 1.27) -> coil_n -> D1..3 flyback
        sb.wire(93.98, y_row - 1.27, 114.30, y_row - 1.27)
        sb.label(coil_n, 114.30, y_row - 1.27, 0)
        sb.junction(106.68, y_row - 1.27)
        # Flyback diode D1..3 vertical rot=90: 1(K) top=coil_p, 2(A) bot=coil_n
        sb.add_comp(CompDef(dref, "DIODE", "1N4148W", FP_SOD123, 106.68, y_row - 8.89, 90, bx + 4.5, by + 2.5, 90,
                            pin_nets={"2": coil_n, "1": coil_p}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
        sb.wire(106.68, y_row - 1.27, 106.68, y_row - 3.81)
        if coil_p == "+5V":
            sb.place_power("+5V", 106.68, y_row - 13.97, 0)
        else:
            sb.wire(106.68, y_row - 13.97, 114.30, y_row - 13.97)
            sb.label(coil_p, 114.30, y_row - 13.97, 0)

    # --------------------------------------------------------------------------
    # SECTION 03: +3V3A FILTER, 2.500V VREF (LM4040) & DUAL 12-BIT DAC (MCP4922)
    # --------------------------------------------------------------------------
    sb.add_box(304.80, 27.94, 533.40, 177.80, "03 / +3V3A FILTER + 2.500V VREF (LM4040) + 12-BIT DUAL DAC (MCP4922)")

    # FB1 (+3V3 -> +3V3A) + C_3V3A_1, C_3V3A_2
    sb.add_comp(CompDef("FB1", "L", "600R@100MHz", FP_L0805, 325.12, 53.34, 0, 48.0, 58.0, 90,
                        pin_nets={"1": "+3V3", "2": "+3V3A"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.place_power("+3V3", 317.50, 48.26, 0)
    sb.wire(317.50, 48.26, 317.50, 53.34)
    sb.wire(317.50, 53.34, 320.04, 53.34)
    sb.wire(330.20, 53.34, 353.06, 53.34)
    sb.place_power("+3V3A", 353.06, 48.26, 0)
    sb.wire(353.06, 53.34, 353.06, 48.26)
    sb.place_power("PWR_FLAG", 364.49, 48.26, 0)
    sb.wire(353.06, 48.26, 364.49, 48.26)

    sb.add_comp(CompDef("C15", "C", "10uF", FP_C0805, 337.82, 63.50, 0, 50.0, 63.0, 90,
                        pin_nets={"1": "+3V3A", "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wire(337.82, 53.34, 337.82, 58.42)
    sb.junction(337.82, 53.34)
    sb.wire(337.82, 68.58, 337.82, 71.12)
    sb.place_power("GND", 337.82, 71.12, 0)

    sb.add_comp(CompDef("C16", "C", "100nF", FP_C0805, 347.98, 63.50, 0, 50.0, 67.5, 90,
                        pin_nets={"1": "+3V3A", "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wire(347.98, 53.34, 347.98, 58.42)
    sb.junction(347.98, 53.34)
    sb.wire(347.98, 68.58, 347.98, 71.12)
    sb.place_power("GND", 347.98, 71.12, 0)

    # VREF: +3V3A -> R_VREF (470R) -> VREF_2V5 <- U1 (LM4040BIM3-2.5) + C_REF1 + C_REF2
    sb.add_comp(CompDef("R13", "R", "470R", FP_R0805, 325.12, 91.44, 0, 53.5, 51.5, 0,
                        pin_nets={"1": "+3V3A", "2": "VREF_2V5"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.place_power("+3V3A", 317.50, 86.36, 0)
    sb.wire(317.50, 86.36, 317.50, 91.44)
    sb.wire(317.50, 91.44, 320.04, 91.44)

    sb.add_comp(CompDef("U1", "LM4040", "LM4040BIM3-2.5", FP_SOT23, 349.25, 93.98, 0, 54.0, 57.5, 0,
                        pin_nets={"1": "VREF_2V5", "2": "GND", "3": "NC_U5"}), ["1", "2", "3"], ref_off=(0, -7.5), val_off=(0, 7.5))
    # U5 pins: 1(K) at (337.82, 91.44), 2(A) at (337.82, 96.52), 3(NC) at (360.68, 93.98)
    sb.wire(330.20, 91.44, 337.82, 91.44)
    sb.wire(337.82, 96.52, 333.0, 96.52)  # wait keep 2.54 grid -> 332.74
    sb.items.pop(-1)
    sb.wire(337.82, 96.52, 332.74, 96.52)
    sb.wire(332.74, 96.52, 332.74, 101.60)
    sb.place_power("GND", 332.74, 101.60, 0)
    sb.nc(360.68, 93.98)

    # Tap VREF_2V5 horizontally right at (335.28, 91.44) -> down to C_REF1, C_REF2, and into U2 VrefA/VrefB AND Section 04 R_REF!
    sb.junction(335.28, 91.44)
    sb.wire(335.28, 91.44, 335.28, 121.92)
    sb.wire(335.28, 121.92, 378.46, 121.92)  # VREF_2V5 bus!

    sb.add_comp(CompDef("C17", "C", "4.7uF", FP_C0805, 345.44, 132.08, 0, 59.0, 58.0, 0,
                        pin_nets={"1": "VREF_2V5", "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wire(345.44, 121.92, 345.44, 127.00)
    sb.junction(345.44, 121.92)
    sb.wire(345.44, 137.16, 345.44, 139.70)
    sb.place_power("GND", 345.44, 139.70, 0)

    sb.add_comp(CompDef("C18", "C", "100nF", FP_C0805, 358.14, 132.08, 0, 59.0, 62.0, 0,
                        pin_nets={"1": "VREF_2V5", "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wire(358.14, 121.92, 358.14, 127.00)
    sb.junction(358.14, 121.92)
    sb.wire(358.14, 137.16, 358.14, 139.70)
    sb.place_power("GND", 358.14, 139.70, 0)

    # U2 MCP4922-E/SL at (434.34, 93.98)
    # Left pins at x = 434.34 - 16.51 = 417.83:
    #   1(VDD): 81.28, 9(~SHDN): 86.36, 3(~CS): 91.44, 4(SCK): 96.52, 5(SDI): 101.60, 8(~LDAC): 106.68, 12(VSS): 109.22
    # Right pins at x = 434.34 + 16.51 = 450.85:
    #   13(VREFA): 81.28, 14(VOUTA): 86.36, 11(VREFB): 91.44, 10(VOUTB): 96.52, 2(NC): 101.60, 6(NC): 105.41, 7(NC): 109.22
    sb.add_comp(CompDef(
        "U2", "MCP4922", "MCP4922-E/SL", FP_SOIC14, 434.34, 93.98, 0, 58.0, 71.0, 0,
        pin_nets={
            "1": "+3V3A", "9": "+3V3A", "3": "DAC_CS_N", "4": "DAC_SCK", "5": "DAC_MOSI",
            "8": "DAC_LDAC_N", "12": "GND", "13": "VREF_2V5", "14": "DAC_A",
            "11": "VREF_2V5", "10": "DAC_B", "2": "NC_U2_2", "6": "NC_U2_6", "7": "NC_U2_7"
        }
    ), [str(i) for i in range(1, 15)], ref_off=(0, -20.5), val_off=(0, 20.5))

    # Wire U2 left pins
    sb.wire(417.83, 81.28, 408.94, 81.28)
    sb.wire(417.83, 86.36, 411.48, 86.36)
    sb.wire(411.48, 86.36, 411.48, 81.28)
    sb.junction(411.48, 81.28)
    sb.place_power("+3V3A", 408.94, 76.20, 0)
    sb.wire(408.94, 81.28, 408.94, 76.20)

    for py, nm in [(91.44, "DAC_CS_N"), (96.52, "DAC_SCK"), (101.60, "DAC_MOSI"), (106.68, "DAC_LDAC_N")]:
        sb.wire(417.83, py, 408.94, py)
        sb.label(nm, 408.94, py, 180)
    sb.wire(417.83, 109.22, 411.48, 109.22)
    sb.wire(411.48, 109.22, 411.48, 114.30)
    sb.place_power("GND", 411.48, 114.30, 0)

    # Wire U2 right VREF pins directly to VREF_2V5 bus from U1
    sb.wires([(378.46, 121.92), (378.46, 144.78), (464.82, 144.78), (464.82, 81.28), (450.85, 81.28)])
    sb.wire(450.85, 91.44, 464.82, 91.44)
    sb.junction(464.82, 91.44)
    sb.junction(464.82, 144.78)
    for nm,y in [("VREF_2V5",144.78),("DAC_A",86.36),("DAC_B",96.52)]:
        sb.wire(464.82 if y==144.78 else 450.85,y,480.06,y)
        sb.label(nm,480.06,y,0)

    # Mark U2 NCs
    sb.nc(450.85, 101.60)
    sb.nc(450.85, 105.41)
    sb.nc(450.85, 109.22)

    # --------------------------------------------------------------------------
    # SECTION 04: SALLEN-KEY LPF + BIPOLAR +-15V LEVEL SHIFT DRIVER (OPA2192ID)
    # --------------------------------------------------------------------------
    sb.add_box(541.02, 27.94, 825.50, 177.80, "04 / SALLEN-KEY LPF (7.5 kHz) + BIPOLAR +-15V LINE DRIVER (OPA2192ID)")

    for nm,y in [("VREF_2V5",144.78),("DAC_A",86.36),("DAC_B",96.52)]:
        sb.wire(554.99,y,695.96 if y==144.78 else 558.80,y)
        sb.label(nm,554.99,y,180)
    # R_A (10k) & R_B (100k) summing into SUM_IN at x=576.58
    sb.add_comp(CompDef("R14", "R", "10k_0.1%", FP_R0805, 563.88, 86.36, 0, 68.5, 70.0, 0,
                        pin_nets={"1": "DAC_A", "2": "SUM_IN"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.add_comp(CompDef("R15", "R", "100k_0.1%", FP_R0805, 563.88, 96.52, 0, 68.5, 74.0, 0,
                        pin_nets={"1": "DAC_B", "2": "SUM_IN"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.wire(568.96, 86.36, 576.58, 86.36)
    sb.wire(568.96, 96.52, 576.58, 96.52)
    sb.wire(576.58, 96.52, 576.58, 86.36)
    sb.junction(576.58, 86.36)

    # R_LP2 (10k) from SUM_IN (576.58, 86.36) to LP_P (601.98, 86.36)
    sb.add_comp(CompDef("R16", "R", "10k_0.1%", FP_R0805, 589.28, 86.36, 0, 74.0, 70.0, 0,
                        pin_nets={"1": "SUM_IN", "2": "LP_P"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.wires([(576.58,86.36),(580.39,86.36),(584.20,86.36)])
    sb.junction(580.39,86.36)
    sb.wire(594.36, 86.36, 619.76, 86.36)

    # C_LP1 (3.3nF C0G) feedback from SUM_IN (576.58, 86.36) over top to V_FILT!
    sb.add_comp(CompDef("C19", "C", "3.3nF_C0G", FP_C0805, 612.14, 63.50, 90, 73.5, 66.0, 0,
                        pin_nets={"1": "SUM_IN", "2": "V_FILT"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    # Note C rot=90: pin 1 at (-5.08, 0) -> (607.06, 63.50), pin 2 at (+5.08, 0) -> (617.22, 63.50)
    sb.wires([(580.39, 86.36), (580.39, 63.50), (607.06, 63.50)])
    sb.wires([(617.22, 63.50), (675.64, 63.50), (675.64, 88.90)])

    # C_LP2 (1.5nF C0G) from LP_P (601.98, 86.36) to GND
    sb.add_comp(CompDef("C20", "C", "1.5nF_C0G", FP_C0805, 601.98, 101.60, 0, 74.0, 74.0, 90,
                        pin_nets={"1": "LP_P", "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
    sb.wire(601.98, 86.36, 601.98, 96.52)
    sb.junction(601.98, 86.36)
    sb.wire(601.98, 106.68, 601.98, 109.22)
    sb.place_power("GND", 601.98, 109.22, 0)

    # U3 OPA2192ID at (635.00, 93.98)
    # Left pins at x = 635.00 - 15.24 = 619.76:
    #   3(IN1+): 86.36, 2(IN1-): 91.44, 5(IN2+): 96.52, 6(IN2-): 101.60
    # Right pins at x = 635.00 + 15.24 = 650.24:
    #   1(OUT1): 88.90, 7(OUT2): 99.06
    # Top pin 8(V+): (635.00, 76.20), Bot pin 4(V-): (635.00, 111.76)
    sb.add_comp(CompDef(
        "U3", "OPA2192_DUAL", "OPA2192ID", FP_SOIC8, 635.00, 93.98, 0, 80.0, 68.0, 0,
        pin_nets={
            "3": "LP_P", "2": "V_FILT", "1": "V_FILT",
            "5": "DRV_P", "6": "DRV_N", "7": "V_DRV",
            "8": "+16V5", "4": "-16V5"
        }
    ), ["1", "2", "3", "4", "5", "6", "7", "8"], ref_off=(13.5, -10.5), val_off=(13.5, 10.5))

    # Op-amp power & decoupling on +16V5 / -16V5
    sb.place_power("+16V5", 635.00, 68.58, 0)
    sb.wire(635.00, 76.20, 635.00, 68.58)
    sb.place_power("-16V5", 635.00, 119.38, 180)
    sb.wire(635.00, 111.76, 635.00, 119.38)

    # C_VP1, C_VP2 (+16V5 decoupling) & C_VN1, C_VN2 (-16V5 decoupling) at x=560..600 top/bottom
    for idx, (cref, val, cx, cy, pwr, px, py) in enumerate([
        ("C22", "4.7uF", 647.70, 50.80, "+16V5", 80.0, 60.0),
        ("C23", "100nF", 657.86, 50.80, "+16V5", 80.0, 63.0),
    ]):
        sb.add_comp(CompDef(cref, "C", val, FP_C0805, cx, cy, 0, px, py, 0,
                            pin_nets={"1": pwr, "2": "GND"}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
        sb.place_power(pwr, cx, cy - 7.62, 0)
        sb.wire(cx, cy - 7.62, cx, cy - 5.08)
        sb.wire(cx, cy + 5.08, cx, cy + 7.62)
        sb.place_power("GND", cx, cy + 7.62, 0)

    for idx, (cref, val, cx, cy, pwr, px, py) in enumerate([
        ("C24", "4.7uF", 704.85, 116.84, "-16V5", 80.0, 75.5),
        ("C25", "100nF", 716.28, 116.84, "-16V5", 80.0, 78.5),
    ]):
        sb.add_comp(CompDef(cref, "C", val, FP_C0805, cx, cy, 0, px, py, 0,
                            pin_nets={"1": "GND", "2": pwr}), ["1", "2"], ref_off=(2.5, -1.5), val_off=(2.5, 1.5))
        sb.place_power("GND", cx, cy - 7.62, 180)
        sb.wire(cx, cy - 7.62, cx, cy - 5.08)
        sb.wire(cx, cy + 5.08, cx, cy + 7.62)
        sb.place_power(pwr, cx, cy + 7.62, 180)

    # Wire U3A follower: OUT1 (650.24, 88.90) -> V_FILT -> IN1- (619.76, 91.44) AND R_BAL -> IN2+!
    sb.wire(650.24, 88.90, 675.64, 88.90)
    sb.label("V_FILT", 662.94, 88.90, 0)
    sb.junction(675.64, 88.90)
    # Loop from (675.64, 88.90) down/around to IN1- (619.76, 91.44) via clean path:
    sb.wires([(662.94, 88.90), (662.94, 73.66), (614.68, 73.66), (614.68, 91.44), (619.76, 91.44)])
    sb.junction(662.94, 88.90)

    # R_BAL (10k) from V_FILT (675.64, 88.90) -> DRV_P -> IN2+ (619.76, 96.52)
    sb.add_comp(CompDef("R17", "R", "10k", FP_R0805, 685.80, 88.90, 0, 86.0, 66.0, 0,
                        pin_nets={"1": "V_FILT", "2": "DRV_P"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.wire(675.64, 88.90, 680.72, 88.90)
    sb.wires([(690.88, 88.90), (695.96, 88.90), (695.96, 78.74), (609.60, 78.74), (609.60, 96.52), (619.76, 96.52)])

    # Bipolar Level Shift network on DRV_N:
    #   R_REF (20k) from VREF_2V5 (695.96, 144.78) to DRV_N (718.82, 144.78)
    #   R_GND (24k) from GND to DRV_N
    #   R_FB (120k) || C_FB (10pF) from DRV_N to V_DRV (OUT2 at 650.24, 99.06)
    sb.add_comp(CompDef("R18", "R", "20k_0.1%", FP_R0805, 706.12, 144.78, 0, 86.0, 70.0, 0,
                        pin_nets={"1": "VREF_2V5", "2": "DRV_N"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.wire(695.96, 144.78, 701.04, 144.78)
    sb.wire(711.20, 144.78, 728.98, 144.78)

    sb.add_comp(CompDef("R19", "R", "24k_0.1%", FP_R0805, 728.98, 157.48, 90, 86.0, 74.0, 0,
                        pin_nets={"1": "DRV_N", "2": "GND"}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
    sb.wire(728.98, 144.78, 728.98, 152.40)
    sb.junction(728.98, 144.78)
    sb.wire(728.98, 162.56, 728.98, 165.10)
    sb.place_power("GND", 728.98, 165.10, 0)

    # Wire DRV_N back to IN2- (619.76, 101.60) AND up to R_FB / C_FB
    sb.wires([(728.98, 144.78), (728.98, 134.62), (614.68, 134.62), (614.68, 101.60), (619.76, 101.60)])
    sb.junction(728.98, 134.62)

    sb.add_comp(CompDef("R20", "R", "120k_0.1%", FP_R0805, 756.92, 99.06, 0, 86.0, 78.0, 0,
                        pin_nets={"1": "DRV_N", "2": "V_DRV"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.add_comp(CompDef("C21", "C", "10pF_C0G", FP_C0805, 756.92, 111.76, 90, 86.0, 81.5, 0,
                        pin_nets={"1": "DRV_N", "2": "V_DRV"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))
    sb.wire(728.98, 134.62, 744.22, 134.62)
    sb.wire(744.22, 134.62, 744.22, 99.06)
    sb.wire(744.22, 99.06, 751.84, 99.06)
    sb.wire(744.22, 111.76, 751.84, 111.76)
    sb.junction(744.22, 111.76)

    # V_DRV from U3 OUT2 (650.24, 99.06) -> over to R_FB/C_FB right (762.00) -> straight into Section 05!
    sb.wire(650.24, 99.06, 739.14, 99.06)
    sb.wires([(739.14, 99.06), (739.14, 88.90), (772.16, 88.90), (772.16, 99.06), (777.24, 99.06), (792.48, 99.06)])
    sb.wire(762.00, 99.06, 772.16, 99.06)
    sb.junction(772.16, 99.06)
    sb.wires([(762,111.76),(777.24,111.76),(777.24,99.06)])
    sb.junction(777.24,99.06)
    sb.label("V_DRV", 792.48, 99.06, 0)

    # --------------------------------------------------------------------------
    # SECTION 05: 3-RANGE ATTENUATOR + RELAYS (K1, K2, K3) + PROTECTION + HI/LO
    # --------------------------------------------------------------------------
    sb.add_box(304.80, 185.42, 825.50, 386.08, "05 / 3-RANGE ATTENUATOR (x1, /10, /100) + RELAY TREE + OUTPUT PROTECTION & HI/LO")

    sb.wire(335.28,210.82,335.28,220.98)
    sb.label("V_DRV",335.28,210.82)
    sb.junction(335.28,220.98)

    # Precision Ladder: R_ATT1 (2.7k), R_ATT2 (270R), R_ATT3 (30R) vertical stack at x=335.28
    sb.add_comp(CompDef("R21", "R", "2.7k_0.1%", FP_R0805, 335.28, 236.22, 90, 92.5, 58.0, 0,
                        pin_nets={"1": "V_DRV", "2": "TAP_DIV10"}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
    sb.wire(335.28, 220.98, 335.28, 231.14)
    sb.wire(335.28, 241.30, 335.28, 251.46)
    sb.junction(335.28, 246.38)
    sb.wire(335.28, 246.38, 370.84, 246.38)
    sb.label("TAP_DIV10", 355.60, 246.38, 0)

    sb.add_comp(CompDef("R22", "R", "270R_0.1%", FP_R0805, 335.28, 256.54, 90, 92.5, 62.0, 0,
                        pin_nets={"1": "TAP_DIV10", "2": "TAP_DIV100"}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
    sb.wire(335.28, 261.62, 335.28, 271.78)
    sb.junction(335.28, 266.70)
    sb.wire(335.28, 266.70, 370.84, 266.70)
    sb.label("TAP_DIV100", 355.60, 266.70, 0)

    sb.add_comp(CompDef("R23", "R", "30R_0.1%", FP_R0805, 335.28, 276.86, 90, 92.5, 66.0, 0,
                        pin_nets={"1": "TAP_DIV100", "2": "GND"}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
    sb.wire(335.28, 281.94, 335.28, 287.02)
    sb.place_power("GND", 335.28, 287.02, 0)

    # K2, K1, K3 moved cleanly to x=109.0 (board 140x90)
    sb.add_comp(CompDef(
        "K2", "G5V2", "G5V-2 DC5", FP_RELAY, 429.26, 256.54, 0, 109.0, 23.0, 90,
        pin_nets={
            "1": "+5V", "16": "K2_COIL_N", "4": "ATT_OUT", "13": "ATT_OUT",
            "6": "TAP_DIV100", "11": "TAP_DIV100", "8": "TAP_DIV10", "9": "TAP_DIV10"
        }
    ), ["1", "4", "6", "8", "9", "11", "13", "16"], ref_off=(0, -14.0), val_off=(0, 14.0))

    sb.place_power("+5V", 408.94, 243.84, 0)
    sb.wire(408.94, 243.84, 408.94, 248.92)
    sb.wire(408.94, 248.92, 414.02, 248.92)
    sb.wire(414.02, 254.00, 403.86, 254.00)
    sb.label("K2_COIL_N", 403.86, 254.00, 180)
    # Paralleled COM1 & COM2 -> ATT_OUT
    sb.wire(414.02, 259.08, 406.40, 259.08)
    sb.wire(414.02, 264.16, 406.40, 264.16)
    sb.wire(406.40, 259.08, 406.40, 281.94)
    sb.junction(406.40, 264.16)
    sb.wire(406.40, 281.94, 477.52, 281.94)
    sb.label("ATT_OUT", 436.88, 281.94, 0)
    # K2 NC1(6) & NC2(11) -> TAP_DIV100; NO1(8) & NO2(9) -> TAP_DIV10
    sb.wires([(370.84, 266.70), (393.70, 266.70), (393.70, 236.22), (452.12, 236.22), (452.12, 248.92), (444.50, 248.92)])
    sb.wire(452.12, 248.92, 452.12, 259.08)
    sb.junction(452.12, 248.92)
    sb.wire(444.50, 259.08, 452.12, 259.08)

    sb.wires([(370.84, 246.38), (388.62, 246.38), (388.62, 231.14), (457.20, 231.14), (457.20, 254.00), (444.50, 254.00)])
    sb.wire(457.20, 254.00, 457.20, 264.16)
    sb.junction(457.20, 254.00)
    sb.wire(444.50, 264.16, 457.20, 264.16)

    # K1 (G5V-2) at (515.62, 256.54): Selects V_DRV (NO) vs ATT_OUT (NC) -> SIG_SEL (COM)
    #   Left pins (x=500.38): 1=+5V, 16=K1_COIL_N, 4=SIG_SEL, 13=SIG_SEL
    #   Right pins (x=530.86): 6=ATT_OUT, 8=V_DRV, 11=ATT_OUT, 9=V_DRV
    sb.add_comp(CompDef(
        "K1", "G5V2", "G5V-2 DC5", FP_RELAY, 515.62, 256.54, 0, 109.0, 38.0, 90,
        pin_nets={
            "1": "+5V", "16": "K1_COIL_N", "4": "SIG_SEL", "13": "SIG_SEL",
            "6": "ATT_OUT", "11": "ATT_OUT", "8": "V_DRV", "9": "V_DRV"
        }
    ), ["1", "4", "6", "8", "9", "11", "13", "16"], ref_off=(0, -14.0), val_off=(0, 14.0))

    sb.place_power("+5V", 495.30, 243.84, 0)
    sb.wire(495.30, 243.84, 495.30, 248.92)
    sb.wire(495.30, 248.92, 500.38, 248.92)
    sb.wire(500.38, 254.00, 490.22, 254.00)
    sb.label("K1_COIL_N", 490.22, 254.00, 180)
    # K1 NC1/NC2 -> ATT_OUT
    sb.wire(477.52, 281.94, 538.48, 281.94)
    sb.wire(538.48, 281.94, 538.48, 248.92)
    sb.wire(530.86, 248.92, 538.48, 248.92)
    sb.wire(530.86, 259.08, 538.48, 259.08)
    sb.junction(538.48, 259.08)
    # K1 NO1/NO2 -> V_DRV (from 335.28, 220.98)
    sb.wire(335.28, 220.98, 543.56, 220.98)
    sb.wire(543.56, 220.98, 543.56, 264.16)
    sb.wire(530.86, 254.00, 543.56, 254.00)
    sb.junction(543.56, 254.00)
    sb.wire(530.86, 264.16, 543.56, 264.16)
    # K1 COM1/COM2 -> SIG_SEL -> R_OUT_PROT
    sb.wire(500.38, 259.08, 492.76, 259.08)
    sb.wire(500.38, 264.16, 492.76, 264.16)
    sb.wire(492.76, 259.08, 492.76, 294.64)
    sb.junction(492.76, 264.16)
    sb.wire(492.76, 294.64, 558.80, 294.64)

    # R_OUT_PROT (47R 1206 0.25-0.5W) at (563.88, 294.64) -> SIG_PROT
    sb.add_comp(CompDef("R24", "R", "47R_1206_0.5W", FP_R1206, 563.88, 294.64, 0, 103.0, 73.0, 0,
                        pin_nets={"1": "SIG_SEL", "2": "SIG_PROT"}), ["1", "2"], ref_off=(0, -3.5), val_off=(0, 3.5))

    # J_ARM (1x2 header) + LED_OUT + R_LED2
    sb.add_comp(CompDef("J6", "CONN_1x02", "ARM_LINK", FP_HDR2, 584.20, 236.22, 0, 100.0, 61.0, 90,
                        pin_nets={"1": "+5V", "2": "K3_COIL_P"}), ["1", "2"], ref_off=(0, -6.5), val_off=(0, 6.5))
    # J_ARM pin1=(572.77, 234.95), pin2=(595.63, 234.95)
    sb.place_power("+5V", 567.69, 229.87, 0)
    sb.wire(567.69, 229.87, 567.69, 234.95)
    sb.wire(567.69, 234.95, 572.77, 234.95)
    sb.wire(595.63, 234.95, 622.30, 234.95)
    sb.wire(622.30, 234.95, 622.30, 248.92)
    sb.label("K3_COIL_P", 609.60, 234.95, 0)

    # R_LED2 (1k) + LED_OUT (Red) across K3 coil
    sb.add_comp(CompDef("R25", "R", "1k", FP_R0805, 589.28, 215.90, 0, 100.0, 65.5, 0,
                        pin_nets={"1": "K3_COIL_P", "2": "LED_OUT_A"}), ["1", "2"], ref_off=(0, -3.0), val_off=(0, 3.0))
    sb.add_comp(CompDef("D13", "LED", "RED_OUT", FP_LED, 604.52, 215.90, 0, 100.0, 69.0, 0,
                        pin_nets={"2": "LED_OUT_A", "1": "K3_COIL_N"}), ["1", "2"], ref_off=(0, -3.0), val_off=(0, 3.0))
    sb.wire(579.12, 215.90, 584.20, 215.90)
    sb.wire(579.12, 215.90, 579.12, 223.52)
    sb.wire(579.12, 223.52, 604.52, 223.52)
    sb.wire(604.52, 223.52, 604.52, 234.95)
    sb.junction(604.52, 234.95)
    sb.wire(594.36, 215.90, 599.44, 215.90)
    sb.wire(609.60, 215.90, 617.22, 215.90)
    sb.wire(617.22, 215.90, 617.22, 254.00)

    # K3 (G5V-2) at (637.54, 256.54):
    #   Left (x=622.30): 1=K3_COIL_P, 16=K3_COIL_N, 4=OUT_HI, 13=GND
    #   Right (x=652.78): 6=OUT_BLEED, 8=SIG_PROT, 11=NC_K3_22, 9=OUT_FB_N
    sb.add_comp(CompDef(
        "K3", "G5V2", "G5V-2 DC5", FP_RELAY, 637.54, 256.54, 0, 109.0, 53.0, 90,
        pin_nets={
            "1": "K3_COIL_P", "16": "K3_COIL_N", "4": "OUT_HI", "13": "GND",
            "6": "OUT_BLEED", "8": "SIG_PROT", "11": "NC_K3_22", "9": "OUT_FB_N"
        }
    ), ["1", "4", "6", "8", "9", "11", "13", "16"], ref_off=(0, -14.0), val_off=(0, 14.0))
    sb.wire(612.14, 254.00, 622.30, 254.00)
    sb.label("K3_COIL_N", 612.14, 254.00, 180)
    sb.junction(617.22, 254.00)

    # K3 Pole 2 COM2 (622.30, 264.16) -> GND
    sb.wire(622.30, 264.16, 614.68, 264.16)
    sb.wire(614.68, 264.16, 614.68, 271.78)
    sb.place_power("GND", 614.68, 271.78, 0)
    sb.nc(652.78, 259.08)  # NC2

    # K3 Pole 2 NO2 (652.78, 264.16) -> OUT_FB_N + R_FB_PU (10k to +3V3)
    sb.add_comp(CompDef("R26", "R", "10k", FP_R0805, 675.64, 264.16, 0, 109.0, 63.0, 0,
                        pin_nets={"1": "OUT_FB_N", "2": "+3V3"}), ["1", "2"], ref_off=(0, -3.0), val_off=(0, 3.0))
    sb.wire(652.78, 264.16, 670.56, 264.16)
    sb.label("OUT_FB_N", 662.94, 264.16, 0)
    sb.wire(680.72, 264.16, 685.80, 264.16)
    sb.place_power("+3V3", 685.80, 259.08, 0)
    sb.wire(685.80, 264.16, 685.80, 259.08)

    # K3 Pole 1 NC1 (652.78, 248.92) -> R_BLEED (1k to GND)
    sb.add_comp(CompDef("R27", "R", "1k", FP_R0805, 675.64, 248.92, 0, 115.0, 63.0, 0,
                        pin_nets={"1": "OUT_BLEED", "2": "GND"}), ["1", "2"], ref_off=(0, -3.0), val_off=(0, 3.0))
    sb.wire(652.78, 248.92, 670.56, 248.92)
    sb.wire(680.72, 248.92, 695.96, 248.92)
    sb.wire(695.96, 248.92, 695.96, 251.46)
    sb.place_power("GND", 695.96, 251.46, 0)

    # K3 Pole 1 NO1 (652.78, 254.00) -> SIG_PROT (from R_OUT_PROT at 568.96, 294.64)
    sb.wires([(568.96, 294.64), (703.58, 294.64), (703.58, 238.76), (657.86, 238.76), (657.86, 254.00), (652.78, 254.00)])

    # K3 Pole 1 COM1 (622.30, 259.08) -> OUT_HI -> D_OUT_TVS + J_OUT
    sb.wires([(622.30, 259.08), (607.06, 259.08), (607.06, 312.42), (734.06, 312.42)])
    sb.label("OUT_HI", 721.36, 312.42, 0)

    sb.add_comp(CompDef("D11", "TVS_BI", "SMBJ18CA", FP_SMB, 734.06, 322.58, 0, 122.0, 67.0, 90,
                        pin_nets={"1": "OUT_HI", "2": "GND"}), ["1", "2"], ref_off=(2.8, -1.5), val_off=(2.8, 1.5))
    sb.wire(734.06, 312.42, 734.06, 317.50)
    sb.junction(734.06, 312.42)
    sb.wire(734.06, 327.66, 734.06, 330.20)
    sb.place_power("GND", 734.06, 330.20, 0)

    # J_OUT (2-pin 5.08mm terminal) at (769.62, 313.69) -> pin 1 at (756.92, 312.42), pin 2 at (756.92, 314.96)
    sb.add_comp(CompDef("J7", "TERM_2", "OUT_HI_LO", FP_TB2, 769.62, 313.69, 0, 121.0, 78.0, 0,
                        pin_nets={"1": "OUT_HI", "2": "GND"}), ["1", "2"], ref_off=(0, -6.5), val_off=(0, 6.5))
    sb.wire(734.06, 312.42, 756.92, 312.42)
    sb.wire(756.92, 314.96, 749.30, 314.96)
    sb.wire(749.30, 314.96, 749.30, 330.20)
    sb.place_power("GND", 749.30, 330.20, 0)

    # Test points & Mounting holes
    tps = [
        ("TP1", "GND", "GND", 332.74, 345.44, 52.0, 81.0),
        ("TP2", "VREF_2V5", "VREF_2V5", 373.38, 345.44, 63.0, 62.5),
        ("TP3", "V_FILT", "V_FILT", 414.02, 345.44, 75.5, 62.5),
        ("TP4", "V_DRV", "V_DRV", 454.66, 345.44, 92.5, 73.5),
        ("TP5", "OUT_HI", "OUT_HI", 495.30, 345.44, 130.0, 71.0),
    ]
    for ref, net, val, sx, sy, px, py in tps:
        sb.add_comp(CompDef(ref, "TP", val, FP_TP, sx, sy, 0, px, py, 0, in_bom=False, pin_nets={"1": net}),
                    ["1"], ref_off=(0, -2.5), val_off=(0, 2.5))
        sb.wire(sx - 2.54, sy, sx - 7.62, sy)
        if net == "GND":
            sb.place_power("GND", sx - 7.62, sy + 2.54, 0)
            sb.wire(sx - 7.62, sy, sx - 7.62, sy + 2.54)
        else:
            sb.label(net, sx - 7.62, sy, 180)

    for idx, (px, py) in enumerate([(5.0, 5.0), (135.0, 5.0), (5.0, 85.0), (135.0, 85.0)], start=1):
        sb.add_comp(CompDef(f"H{idx}", "MOUNT", "M3", FP_MH, 546.10 + (idx - 1) * 20.32, 345.44, 0, px, py, 0, in_bom=False),
                    [], ref_off=(0, -2.5), val_off=(0, 2.5))

    sb.add_note(546.10, 360.68, "H1..H4: M3 Non-Plated Mounting Holes (5 mm corner inset). TP1..TP5: 1.5 mm Scope/DMM Probe Pads.")
    # Protected link from the DevKit VIN rail to the instrument.
    sb.add_comp(CompDef("J8","CONN_1x02","VIN_LINK",FP_HDR2,59.69,121.92),["1","2"],ref_off=(0,-7),val_off=(0,7))
    sb.wire(48.26,120.65,43.18,120.65)
    sb.label("DEV_VIN",43.18,120.65,180)
    sb.add_comp(CompDef("F2","FUSE","1.1A PTC",FP_FUSE,85.09,120.65),["1","2"])
    sb.wire(71.12,120.65,80.01,120.65)
    sb.wire(90.17,120.65,100.33,120.65)
    sb.place_power("+5V",100.33,120.65)
    for ref,x,y,val,rail in [("C27",107.95,120.65,"10uF","+5V"),("C28",123.19,120.65,"10uF","+5V"),
                             ("C26",408.94,132.08,"100nF","VREF_2V5")]:
        sb.add_comp(CompDef(ref,"C",val,FP_C0805,x,y),["1","2"],ref_off=(5,-1.5),val_off=(5,1.5))
        sb.wire(x,y-5.08,x,y-10.16)
        if rail.startswith("+"): sb.place_power(rail,x,y-10.16)
        else: sb.label(rail,x,y-10.16)
        sb.place_power("GND",x,y+5.08)
    sb.add_comp(CompDef("R32","R","10k",FP_R0805,388.62,60.96),["1","2"])
    sb.place_power("+3V3A",383.54,60.96)
    sb.wire(393.70,60.96,398.78,60.96)
    sb.label("DAC_CS_N",398.78,60.96)
    sb.add_note(30.48,197.0,"ESP32-WROOM 30P. J4.9 GPIO17 drives K3. Leave J6 OPEN during tests.",1.6)
    sb.add_note(30.48,204.0,"J5 is for a wired 3.3 V display. Confirm pin order before connecting.",1.5)
    sb.add_note(31.75,143.51,"J8 open for simultaneous J1 + USB. Close only for a single 5 V source.",1.6)
    sb.add_note(31.75,151.13,"J2 optional dual supply. Omit PS1 for external +/-24 V. Common ground including LO and USB.",1.5)
    sb.add_note(31.75,160.02,"Use a regulated 5.2 V supply at J1. Check voltage under load at PS1 and the relay coils.",1.5)
    sb.add_note(318.77,162.56,"R13 from filtered logic supply. VREF is not powered until the DevKit 3V3 rail is present.",1.55)
    sb.add_note(549.91,157.48,"Nominal gain: 12 x V_FILT - 6 x VREF. Local 100 nF bypass at U3 pins 4 and 8.",1.6)
    sb.add_note(323.85,303.53,"De-energized: /100, K3 open to source, HI discharged through R27. J6 is the physical arm link.",1.6)

    sb.write()
    return sb


# ==============================================================================
# 5. FOOTPRINT PARSER & 2-LAYER PCB + OCTILINEAR ROUTER
# ==============================================================================
def extract_kicad_mod(fp_id: str) -> Tuple[str, List[Tuple[str, float, float, float, float]]]:
    """Read real .kicad_mod file and return (raw_body_sexp, pad_bboxes_local)."""
    lib_name, mod_name = fp_id.split(":")
    mod_path = (KICAD_DIR if lib_name=="LV10" else FP_LIB_DIR) / f"{lib_name}.pretty" / f"{mod_name}.kicad_mod"
    txt = mod_path.read_text(encoding="utf-8")
    return txt


def transform_pt(px: float, py: float, cx: float, cy: float, rot_deg: float) -> Tuple[float, float]:
    # KiCad PCB rotation is CCW in math coords where Y goes down ->Wait: in KiCad PCBnew, +angle rotates CCW on screen (Wait: screen Y is down, so angle +90 rotates vector (1,0) to (0,-1)!).
    # Let's verify using KiCad convention: x' = x*cos(a) + y*sin(a), y' = -x*sin(a) + y*cos(a)!
    rad = math.radians(rot_deg)
    rx = px * math.cos(rad) + py * math.sin(rad)
    ry = -px * math.sin(rad) + py * math.cos(rad)
    return (cx + rx, cy + ry)


def parse_fp_pads(mod_txt: str, cx: float, cy: float, rot_deg: float, net_map: Dict[str, Tuple[int, str]]):
    """Parse pads & return list of pad dicts (world x, y, w, h, layers, drill, net_id)."""
    pads = []
    # Match balanced (pad ...) blocks
    idx = 0
    while True:
        m = re.search(r'\(pad\s+"([^"]*)"\s+(\S+)\s+(\S+)', mod_txt[idx:])
        if not m:
            break
        pstart = idx + m.start()
        depth = 0
        pend = pstart
        for k, ch in enumerate(mod_txt[pstart:], pstart):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    pend = k + 1
                    break
        block = mod_txt[pstart:pend]
        idx = pend

        pnum = m.group(1)
        ptype = m.group(2)
        m_at = re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)', block)
        lx = float(m_at.group(1)) if m_at else 0.0
        ly = float(m_at.group(2)) if m_at else 0.0
        lrot = float(m_at.group(3)) if (m_at and m_at.group(3)) else 0.0
        m_sz = re.search(r'\(size\s+([-\d.]+)\s+([-\d.]+)\)', block)
        sw = float(m_sz.group(1)) if m_sz else 1.0
        sh = float(m_sz.group(2)) if m_sz else 1.0
        m_lay = re.search(r'\(layers\s+([^)]+)\)', block)
        layers_str = m_lay.group(1) if m_lay else '"F.Cu"'
        is_tht = ptype == "thru_hole" or ptype == "np_thru_hole" or '"*.Cu"' in layers_str
        wx, wy = transform_pt(lx, ly, cx, cy, rot_deg)
        tot_rot = (rot_deg + lrot) % 360.0
        if abs(tot_rot - 90) < 1 or abs(tot_rot - 270) < 1:
            ww, hh = sh, sw
        else:
            ww, hh = sw, sh
        net_id, net_name = net_map.get(pnum, (0, ""))
        pads.append({
            "num": pnum, "type": ptype, "wx": wx, "wy": wy, "w": ww, "h": hh,
            "tht": is_tht, "net_id": net_id, "net_name": net_name
        })
    return pads


def inject_fp_into_pcb(c: CompDef, net_map: Dict[str, Tuple[int, str]], ref_pos_override=None) -> Tuple[str, List[dict]]:
    mod_txt = extract_kicad_mod(c.fp)
    if c.ref=="SW1":
        mod_txt=mod_txt.split('(model "')[0]+")\n"
    pads = parse_fp_pads(mod_txt, c.pcb_x, c.pcb_y, c.pcb_rot, net_map)

    # Strip outer (footprint "..." ... ) wrapper cleanly and rewrite header/properties/pads
    lines = mod_txt.splitlines()
    # Replace first line with (footprint "<fp_id>"
    out_lines = [f'\t(footprint "{c.fp}"']
    i = 1
    top_layer_done = False
    inner_u = 0
    def next_inner_uid(_m):
        nonlocal inner_u
        inner_u += 1
        return f'(uuid "{uid(f"fp:{c.ref}:inner:{inner_u}")}")'

    while i < len(lines) - 1:
        line = re.sub(r'\(uuid "[^"]+"\)', next_inner_uid, lines[i])
        s = line.strip()
        if not top_layer_done and s.startswith("(layer "):
            top_layer_done = True
            out_lines.append('\t\t(layer "F.Cu")')
            out_lines.append(f'\t\t(uuid "{uid(f"fp:{c.ref}")}")')
            out_lines.append(f'\t\t(at {c.pcb_x:.3f} {c.pcb_y:.3f}' + (f' {c.pcb_rot:g}' if c.pcb_rot else '') + ')')
        elif s.startswith('(property "Reference"'):
            # Parse full balanced property block
            blk = [line]
            depth = line.count("(") - line.count(")")
            while depth > 0:
                i += 1
                blk.append(re.sub(r'\(uuid "[^"]+"\)', next_inner_uid, lines[i]))
                depth += lines[i].count("(") - lines[i].count(")")
            btxt = "\n".join(blk).replace("REF**", c.ref)
            out_lines.append(btxt)
        elif s.startswith('(property "Value"'):
            blk = [line]
            depth = line.count("(") - line.count(")")
            while depth > 0:
                i += 1
                blk.append(re.sub(r'\(uuid "[^"]+"\)', next_inner_uid, lines[i]))
                depth += lines[i].count("(") - lines[i].count(")")
            btxt = "\n".join(blk)
            btxt = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{c.val}"', btxt)
            out_lines.append(btxt)
        elif s.startswith('(pad '):
            blk = [line]
            depth = line.count("(") - line.count(")")
            while depth > 0:
                i += 1
                blk.append(re.sub(r'\(uuid "[^"]+"\)', next_inner_uid, lines[i]))
                depth += lines[i].count("(") - lines[i].count(")")
            btxt = "\n".join(blk)
            m_pn = re.search(r'\(pad "([^"]*)"', btxt)
            pn = m_pn.group(1) if m_pn else ""
            # Adjust pad rotation if footprint rotated (KiCad stores absolute pad rotation in .kicad_pcb!)
            if c.pcb_rot:
                def rot_pad_at(mm):
                    px, py = mm.group(1), mm.group(2)
                    pr = float(mm.group(3)) if mm.group(3) else 0.0
                    nr = (pr + c.pcb_rot) % 360.0
                    return f'(at {px} {py} {nr:g})'
                btxt = re.sub(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', rot_pad_at, btxt, count=1)
            nid, nname = net_map.get(pn, (0, ""))
            if nid > 0:
                btxt = btxt[:-1] + f'\n\t\t\t(net {nid} "{nname}")\n\t\t)'
            out_lines.append(btxt)
        elif s.startswith("(embedded_fonts"):
            pass
        else:
            out_lines.append("\t" + line)
        i += 1
    if c.ref in ("SW1","PS1","J3"):
        out_lines.append('    (model "${KIPRJMOD}/Envelopes/'+c.ref+'.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
    out_lines.append(f'\t\t(path "/{ROOT_UUID}/{c.uuid_str}")')
    out_lines.append('\t\t(embedded_fonts no)')
    out_lines.append("\t)")
    return "\n".join(out_lines), pads

def sync_canonical_nets_from_sch(sb: SchematicBuilder):
    """Export canonical KiCad XML netlist from .kicad_sch and update c.pin_nets for 100% parity."""
    import subprocess
    import xml.etree.ElementTree as ET
    kicad_cli = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
    sch_path = KICAD_DIR / "LV10_ESP32_Proto.kicad_sch"
    xml_tmp = ROOT / "05_Kiem_tra" / "_tmp_parity.xml"
    subprocess.run([kicad_cli, "sch", "export", "netlist", "--format", "kicadxml", str(sch_path), "-o", str(xml_tmp)], check=True)
    tree = ET.parse(xml_tmp)
    xml_tmp.unlink(missing_ok=True)
    comp_map = {c.ref: c for c in sb.comps}
    for c in sb.comps:
        c.pin_nets = {}
    for net_el in tree.getroot().findall("./nets/net"):
        nname = net_el.attrib["name"]
        for node in net_el.findall("node"):
            ref = node.attrib["ref"]
            pin = node.attrib["pin"]
            if ref in comp_map:
                comp_map[ref].pin_nets[pin] = nname


def build_pcb(sb: SchematicBuilder):
    sync_canonical_nets_from_sch(sb)
    # Collect all unique nets from canonical schematic netlist
    net_names: Set[str] = set()
    for c in sb.comps:
        for pn, nm in c.pin_nets.items():
            if nm:
                net_names.add(nm)
    # Assign deterministic net IDs (GND first, power rails next, signals sorted)
    prio = ["GND", "+5V", "+3V3", "+3V3A", "+16V5", "-16V5"]
    ordered_nets = [n for n in prio if n in net_names] + sorted(
        n for n in net_names if n not in prio
    )
    net_to_id = {n: i + 1 for i, n in enumerate(ordered_nets)}

    fp_blocks = []
    pads_by_net: Dict[int, List[dict]] = {nid: [] for nid in net_to_id.values()}
    from placement import positions

    for c in sb.comps:
        pmap: Dict[str, Tuple[int, str]] = {}
        for pn, nm in c.pin_nets.items():
            if nm:
                pmap[pn] = (net_to_id[nm], nm)
        c.pcb_x,c.pcb_y,c.pcb_rot=positions[c.ref]
        blk, pads = inject_fp_into_pcb(c, pmap)
        fp_blocks.append(blk)
        for pad in pads: pad["ref"]=c.ref
        for p in pads:
            pads_by_net.setdefault(p["net_id"],[]).append(p)

    from routing import route
    all_segs,all_vias=route(pads_by_net,net_to_id)
    gnd_id=net_to_id["GND"]

    # Build .kicad_pcb file
    net_defs = ['\t(net 0 "")'] + [f'\t(net {net_to_id[n]} "{n}")' for n in ordered_nets]
    seg_strs = [
        f'\t(segment (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) (width {w:.3f}) (layer "{lyr}") (net {nid}) (uuid "{uid(f"seg:{idx}")}"))'
        for idx, (x1, y1, x2, y2, w, lyr, nid) in enumerate(all_segs)
    ]
    via_strs = [
        f'\t(via (at {vx:.4f} {vy:.4f}) (size 0.65) (drill 0.3) (layers "F.Cu" "B.Cu") (net {nid}) (uuid "{uid(f"via:{idx}")}"))'
        for idx, (vx, vy, nid) in enumerate(all_vias)
    ]

    # Board outline 140 x 90 mm on Edge.Cuts
    outline = f'\t(gr_rect (start 0 0) (end 140 90) (stroke (width 0.1) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid("edge")}"))'

    # B.Cu solid GND copper pour
    gnd_zone = f"""\t(zone
\t\t(net {gnd_id})
\t\t(net_name "GND")
\t\t(layer "B.Cu")
\t\t(uuid "{uid("zone_gnd_b")}")
\t\t(hatch edge 0.5)
\t\t(connect_pads (clearance 0.22))
\t\t(min_thickness 0.25)
\t\t(filled_areas_thickness no)
\t\t(fill yes (thermal_gap 0.25) (thermal_bridge_width 0.25))
\t\t(polygon (pts (xy 0.5 0.5) (xy 139.5 0.5) (xy 139.5 89.5) (xy 0.5 89.5)))\n\t\t(polygon (pts (xy 14.75 37) (xy 32.75 37) (xy 32.75 46) (xy 14.75 46)))
\t)"""

    pcb_txt = f"""(kicad_pcb
\t(version 20260206)
\t(generator "pcbnew")
\t(generator_version "10.0")
\t(general (thickness 1.6) (legacy_teardrops no))
\t(paper "A4")
\t(title_block (title "LV10 ESP32") (rev "1.1"))
\t(layers
\t\t(0 "F.Cu" signal)
\t\t(2 "B.Cu" signal)
\t\t(9 "F.Adhes" user "F.Adhesive")
\t\t(11 "B.Adhes" user "B.Adhesive")
\t\t(13 "F.Paste" user)
\t\t(15 "B.Paste" user)
\t\t(5 "F.SilkS" user "F.Silkscreen")
\t\t(7 "B.SilkS" user "B.Silkscreen")
\t\t(1 "F.Mask" user)
\t\t(3 "B.Mask" user)
\t\t(17 "Dwgs.User" user "User.Drawings")
\t\t(19 "Cmts.User" user "User.Comments")
\t\t(21 "Eco1.User" user "User.Eco1")
\t\t(23 "Eco2.User" user "User.Eco2")
\t\t(25 "Edge.Cuts" user)
\t\t(27 "Margin" user)
\t\t(31 "F.CrtYd" user "F.Courtyard")
\t\t(29 "B.CrtYd" user "B.Courtyard")
\t\t(35 "F.Fab" user)
\t\t(33 "B.Fab" user)
\t)
\t(setup
\t\t(pad_to_mask_clearance 0)
\t\t(allow_soldermask_bridges_in_footprints no)
\t\t(pcbplotparams
\t\t\t(layerselection 0x00000000_00000000_55555555_5755f5ff)
\t\t\t(plot_on_all_layers_selection 0x00000000_00000000_00000000_00000000)
\t\t\t(disableapertmacros no)
\t\t\t(usegerberextensions no)
\t\t\t(usegerberattributes yes)
\t\t\t(usegerberadvancedattributes yes)
\t\t\t(creategerberjobfile yes)
\t\t\t(svgprecision 4)
\t\t\t(mode 1)
\t\t\t(useauxorigin no)
\t\t\t(outputformat 1)
\t\t\t(mirror no)
\t\t\t(drillshape 1)
\t\t\t(scaleselection 1)
\t\t\t(outputdirectory "")
\t\t)
\t)
{chr(10).join(net_defs)}
{chr(10).join(fp_blocks)}
{outline}
{chr(10).join(seg_strs)}
{chr(10).join(via_strs)}
{gnd_zone}
\t(embedded_fonts no)
)
"""
    (KICAD_DIR / "LV10_ESP32_Proto.kicad_pcb").write_text(pcb_txt, encoding="utf-8")
    print(f"Generated KiCad project: {len(sb.comps)} components, {len(ordered_nets)} nets, {len(all_segs)} segments, {len(all_vias)} vias.")


if __name__ == "__main__":
    write_project_files()
    sb = build_design()
    build_pcb(sb)
    from finish_board import finish
    finish()
