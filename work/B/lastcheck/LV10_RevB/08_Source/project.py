from parts import *
rules=dict(min_clearance=.15,min_track_width=.15,min_copper_edge_clearance=.30,min_hole_clearance=.25,min_hole_to_hole=.25,min_via_diameter=.6,min_via_annular_width=.13,min_through_hole_diameter=.3,min_text_height=.8,min_text_thickness=.12,min_silk_clearance=.1)
cfg={'meta':{'filename':'LV10_B.kicad_pro','version':3},'board':{'design_settings':{'rules':rules,'rule_severities':{'courtyards_overlap':'error'},'meta':{'version':2},'track_widths':[0,.18,.2,.32]}},'net_settings':{'meta':{'version':4},'classes':[{'name':'Default','clearance':.15,'track_width':.18,'via_diameter':.62,'via_drill':.3,'priority':2147483647}]},'sheets':[[uid('sheet'),'Root']]}
(CAD/'LV10_B.kicad_pro').write_text(json.dumps(cfg,indent=2))
(CAD/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "LV10")(type "KiCad")(uri "\u0024{KIPRJMOD}/LV10_B.kicad_sym")(options "")(descr "LV10 Rev B")))\n')
