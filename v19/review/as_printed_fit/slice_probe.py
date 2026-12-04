"""Slice v18 print STLs once with the installed Bambu Studio (A1 0.4, 0.20mm Standard, Generic PETG,
all defaults except arc fitting off so the G-code is plain G1) and read back, from the G-code:
  - which layer each off-boundary horizontal face lands on (the slicer's own Z quantisation),
  - where the first-layer outer wall sits (the slicer's own elephant-foot compensation),
  - whether features that start in mid-air are printed, and whether the slicer warns.
Usage: python slice_probe.py <v18_copy dir> <work dir>
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

EXE = Path(r'C:\Program Files\Bambu Studio\bambu-studio.exe')
PROFILES = EXE.parent / 'resources' / 'profiles' / 'BBL'
SRC = Path(sys.argv[1])
WORK = Path(sys.argv[2])
PARTS = sys.argv[3:] or ['low_captured_sled', 'adjustable_crimp_b', 'compact_frame_a']


def flatten(name):
    choices = list(PROFILES.rglob(name + '.json'))
    assert len(choices) == 1, (name, choices)
    cur = json.loads(choices[0].read_text(encoding='utf-8'))
    out = flatten(cur['inherits']) if cur.get('inherits') else {}
    out.update(cur)
    out.pop('inherits', None)
    return out


def settings():
    WORK.mkdir(parents=True, exist_ok=True)
    paths = {}
    for kind, name in [('machine', 'Bambu Lab A1 0.4 nozzle'), ('process', '0.20mm Standard @BBL A1'),
                       ('filament', 'Generic PETG @BBL A1')]:
        cfg = flatten(name)
        if kind in ('machine', 'process'):
            cfg['curr_bed_type'] = 'Textured PEI Plate'
        if kind == 'process':
            cfg['enable_arc_fitting'] = '0'   # encoding only; keeps the parser to straight G1 moves
        p = WORK / f'flat_{kind}.json'
        p.write_text(json.dumps(cfg, indent=1), encoding='utf-8')
        paths[kind] = p
    return paths


def parse(gcode):
    """Return {layer_top_z: [(feature, x0, y0, x1, y1), ...]} for extruding XY moves."""
    layers = {}
    z = None
    feature = ''
    x = y = 0.0
    rel = True
    last_e = 0.0
    for line in gcode.read_text(encoding='utf-8', errors='replace').splitlines():
        if line.startswith('; Z_HEIGHT:'):
            z = round(float(line.split(':')[1]), 4)
            layers.setdefault(z, [])
            continue
        if line.startswith('; FEATURE:'):
            feature = line[10:].strip()
            continue
        cmd = line.split(';')[0].strip()
        if cmd == 'M83':
            rel = True
        elif cmd == 'M82':
            rel = False
        if not cmd.startswith(('G1 ', 'G0 ')):
            continue
        vals = {k: float(v) for k, v in re.findall(r'\b([XYZE])([-+]?[\d.]+)', cmd)}
        nx, ny = vals.get('X', x), vals.get('Y', y)
        if 'E' in vals:
            de = vals['E'] if rel else vals['E'] - last_e
            if not rel:
                last_e = vals['E']
            if de > 0 and z is not None and (nx != x or ny != y):
                layers[z].append((feature, x, y, nx, ny))
        x, y = nx, ny
    return layers


def main():
    paths = settings()
    report = {}
    for part in PARTS:
        out = WORK / part
        out.mkdir(parents=True, exist_ok=True)
        for f in out.glob('*'):
            if f.is_file():
                f.unlink()
        t0 = time.monotonic()
        run = subprocess.run([str(EXE), '--load-settings', f"{paths['machine']};{paths['process']}",
                              '--load-filaments', str(paths['filament']), '--arrange', '1', '--slice', '0',
                              '--debug', '2', '--outputdir', str(out), str(SRC / 'print' / f'{part}.stl')],
                             capture_output=True, text=True, timeout=900, creationflags=subprocess.CREATE_NO_WINDOW)
        row = {'cli_exit': run.returncode, 'seconds': round(time.monotonic() - t0, 1)}
        res = out / 'result.json'
        if res.exists():
            r = json.loads(res.read_text(encoding='utf-8'))
            row['result_return_code'] = r.get('return_code')
            row['error_string'] = r.get('error_string')
            row['warnings'] = [p.get('warning_message') for p in r.get('sliced_plates', [])]
        g = sorted(out.glob('*.gcode'))
        row['gcode'] = [x.name for x in g]
        if g:
            layers = parse(g[0])
            np.save(out / 'layer_z.npy', np.array(sorted(layers)))
            segs = {f'{z:.3f}': layers[z] for z in sorted(layers)}
            (out / 'segments.json').write_text(json.dumps(segs), encoding='utf-8')
            zs = sorted(layers)
            row['layers'] = len(zs)
            row['first_layers_z'] = zs[:3]
            row['last_layer_z'] = zs[-1]
            feats = sorted({s[0] for z in zs for s in layers[z]})
            row['features'] = feats
        report[part] = row
        print(part, json.dumps(row), flush=True)
    (WORK / 'slice_probe_report.json').write_text(json.dumps(report, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
