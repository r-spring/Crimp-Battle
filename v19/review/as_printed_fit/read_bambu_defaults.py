"""Read the installed Bambu Studio system presets (resolved through 'inherits') and print the
settings that decide as-printed dimensions. Read only."""
import json
import sys
from pathlib import Path

PROFILES = Path(r'C:\Program Files\Bambu Studio\resources\profiles\BBL')


def flatten(name):
    choices = list(PROFILES.rglob(name + '.json'))
    assert len(choices) == 1, (name, choices)
    cur = json.loads(choices[0].read_text(encoding='utf-8'))
    out = flatten(cur['inherits']) if cur.get('inherits') else {}
    out.update(cur)
    out.pop('inherits', None)
    return out


PROCESS_KEYS = ['layer_height', 'initial_layer_print_height', 'elefant_foot_compensation', 'xy_hole_compensation',
                'xy_contour_compensation', 'line_width', 'outer_wall_line_width', 'inner_wall_line_width',
                'initial_layer_line_width', 'top_surface_line_width', 'wall_generator', 'min_bead_width',
                'min_feature_size', 'wall_loops', 'enable_support', 'support_type', 'support_threshold_angle',
                'support_top_z_distance', 'support_bottom_z_distance', 'support_object_xy_distance',
                'support_interface_top_layers', 'bridge_no_support', 'max_bridge_length', 'bridge_flow',
                'thick_bridges', 'slice_closing_radius', 'resolution', 'precise_z_height', 'detect_overhang_wall',
                'initial_layer_speed', 'outer_wall_speed', 'seam_position', 'detect_thin_wall',
                'top_shell_layers', 'bottom_shell_layers', 'sparse_infill_density', 'ironing_type',
                'enable_arc_fitting', 'brim_type', 'brim_width', 'brim_object_gap']
FILAMENT_KEYS = ['filament_type', 'filament_flow_ratio', 'nozzle_temperature', 'nozzle_temperature_initial_layer',
                 'textured_plate_temp', 'textured_plate_temp_initial_layer', 'hot_plate_temp',
                 'hot_plate_temp_initial_layer', 'filament_shrink', 'filament_max_volumetric_speed',
                 'fan_min_speed', 'fan_max_speed', 'overhang_fan_speed', 'close_fan_the_first_x_layers',
                 'temperature_vitrification', 'pressure_advance', 'filament_density']
MACHINE_KEYS = ['printer_model', 'nozzle_diameter', 'printable_area', 'printable_height', 'bed_exclude_area',
                'extruder_clearance_max_radius', 'min_layer_height', 'max_layer_height']

for kind, name, keys in [('process', sys.argv[1], PROCESS_KEYS), ('filament', sys.argv[2], FILAMENT_KEYS),
                         ('machine', sys.argv[3], MACHINE_KEYS)]:
    cfg = flatten(name)
    print(f'== {kind}: {name}')
    for k in keys:
        print(f'   {k} = {cfg.get(k, "<not set>")}')
ver = PROFILES.parent / 'BBL.json'
if ver.exists():
    print('BBL bundle version', json.loads(ver.read_text(encoding='utf-8')).get('version'))
