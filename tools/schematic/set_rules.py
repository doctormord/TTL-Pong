import json
fn = '/home/claude/ttl/kicad/project/tennis.kicad_pro'
d = json.load(open(fn))
base = dict(bus_width=12, diff_pair_gap=0.25, diff_pair_via_gap=0.25, diff_pair_width=0.2, line_style=0, microvia_diameter=0.3, microvia_drill=0.1,
            pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)", wire_width=6, via_diameter=1.1, via_drill=0.5, clearance=0.3)
d['net_settings'] = {"classes": [dict(base, name="Default", track_width=0.3), dict(base, name="Power", track_width=0.6)],
                     "meta": {"version": 3}, "net_colors": None, "netclass_assignments": None,
                     "netclass_patterns": [{"netclass": "Power", "pattern": "+5V"}, {"netclass": "Power", "pattern": "GND"}]}
d['board'] = {"design_settings": {"defaults": {}, "rules": {"min_clearance": 0.3, "min_copper_edge_clearance": 0.5, "min_track_width": 0.3,
              "min_via_diameter": 1.1, "min_through_hole_diameter": 0.5, "min_via_annular_width": 0.3, "min_hole_to_hole": 0.25},
              "track_widths": [0.0, 0.3, 0.6, 1.0], "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 1.1, "drill": 0.5}]}}
json.dump(d, open(fn, 'w'), indent=2); print('Regeln gesetzt')
