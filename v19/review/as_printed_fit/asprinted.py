"""Simulated as-printed solids of the five v18 parts: PETG, 0.4 mm nozzle, 0.2 mm layers.

Input is v18's exported print-orientation STLs (never the CAD script). Each part is rebuilt as a
stack of 0.2 mm layers the way Bambu Studio slices it, then deviated the way a PETG print comes off
the bed, and finally moved back to its assembled position.

What is modelled, per layer k (top at z = 0.2 k, in print orientation):
  1. Z quantisation. The layer outline is the mesh section just below the layer's mid plane
     (z = 0.2 k - 0.1). "Just below" reproduces the slicer's tie rule, which was read back from a
     real Bambu Studio 02.08.02.61 slice of these same STLs (slice_probe.py): a face whose TOP lies
     exactly on a mid plane is printed one half layer taller (sled rail top 10.1 -> 10.2, centre
     mark 13.7 -> 13.8), a face whose BOTTOM lies exactly on a mid plane starts one half layer
     higher (frame guide lip underside 9.9 -> 10.0).
  2. XY growth g per face: the outline is offset outward by g, so outer faces grow and holes and
     slots shrink by the same amount.
  3. Elephant foot: the first `ef_layers` layers are offset by a further `ef`.
  4. Underside sag: any area of a layer that has nothing under it and is wider than
     `sag_min_width` (a flat overhang, a bridge, or an island that starts in mid air) is extended
     downward by `sag`. Sloped overhangs, whose per-layer step is narrower than that, are left
     alone.
  5. Thin features: anything narrower than MIN_WALL in a layer is not printed (see MIN_WALL).

Not modelled: warp, shrinkage (same on both parts of every interface if they are printed from the
same spool), seam blobs and stringing, corner bulge, support scars beyond the flat sag allowance,
first-layer squish in Z, and what an unsupported overhang really does (it is assumed supported).
"""
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold, Mesh, OpType

LAYER = 0.2
# Narrowest feature the default profile prints. Bambu Studio's 0.20 mm Standard profile uses the
# classic wall generator with thin-wall detection off: a region survives only if it is wider than
# the outer wall width plus 0.6 of the wall spacing, 0.42 + 0.6 * 0.377 = 0.65 mm. Confirmed on the
# sled slice: the 0.07 mm fin beside the outer tail recess has no extrusion, the 0.7 mm centre
# mark has.
MIN_WALL = 0.65
# Default source: the v18 folder of the repository this file sits in (<repo>/v19/review/as_printed_fit).
# Every script also takes the folder as its first argument; the review was run on a scratch copy.
V18 = Path(__file__).resolve().parents[3] / 'v18'
PARTS = ['compact_frame_a', 'compact_frame_b', 'low_captured_sled', 'adjustable_crimp_a', 'adjustable_crimp_b']

# g: XY growth per face.  ef: extra first-layer growth.  ef_layers: how many layers carry it.
# sag: how far a flat unsupported underside ends up below its sliced height.
SCENARIOS = {
    # Pure slicing: what the G-code asks for, no printing error at all.
    'sliced': dict(g=0.0, ef=0.0, ef_layers=0, sag=0.0),
    # Typical tuned Bambu printer, Generic PETG, default profile.
    'nominal': dict(g=0.10, ef=0.20, ef_layers=1, sag=0.20),
    # Untuned flow or damp filament, hot plate, feet over two layers.
    'worst': dict(g=0.15, ef=0.30, ef_layers=2, sag=0.40),
    # What-if: the same two prints with every elephant foot gone (chamfered away or compensated).
    # Shows what foot relief alone buys v19, before any clearance is changed.
    'nominal_no_foot': dict(g=0.10, ef=0.0, ef_layers=0, sag=0.20),
    'worst_no_foot': dict(g=0.15, ef=0.0, ef_layers=0, sag=0.40),
}


def load_stl(path):
    t = trimesh.load_mesh(path, process=True)
    m = Manifold(Mesh(vert_properties=np.asarray(t.vertices, dtype=np.float32),
                      tri_verts=np.asarray(t.faces, dtype=np.uint32)))
    assert str(m.status()) == 'Error.NoError' and m.volume() > 0, (path, m.status())
    return m


def print_to_assembly_offset(src, name):
    """v18's print_copy only translates these five parts; recover the translation from the bounds."""
    a = trimesh.load_mesh(Path(src) / 'assembly' / f'{name}.stl', process=True)
    p = trimesh.load_mesh(Path(src) / 'print' / f'{name}.stl', process=True)
    off = a.bounds[0] - p.bounds[0]
    assert float(np.abs((p.bounds + off) - a.bounds).max()) < 1e-4, name
    assert abs(float(a.volume) - float(p.volume)) < 1e-2, name
    return [float(v) for v in off]


def _same(a, b):
    if a.num_vert() != b.num_vert() or a.num_contour() != b.num_contour():
        return False
    if abs(a.area() - b.area()) > 1e-9:
        return False
    return bool(np.allclose(a.bounds(), b.bounds(), atol=1e-9))


def drop_thin(cs, seg=24):
    """Remove what the slicer does not print: features narrower than MIN_WALL in a layer.

    Opening by MIN_WALL / 2 finds them; only pieces of real area are removed, so sharp corners are
    kept (an opening would also round every convex corner)."""
    r = MIN_WALL / 2
    core = cs.offset(-r, JoinType.Round, 2.0, seg)
    opened = core.offset(r + 1e-4, JoinType.Round, 2.0, seg) ^ cs if not core.is_empty() else core
    lost = (cs - opened).simplify(1e-6)
    big = [c for c in lost.decompose() if c.area() > 0.25]
    if not big:
        return cs, 0.0
    gone = CrossSection.batch_boolean(big, OpType.Add)
    return (cs - gone).simplify(1e-6), float(gone.area())


def layer_sections(m, g=0.0, ef=0.0, ef_layers=0, seg=24):
    """As-printed layer outlines (CrossSection), layer 1 first, and the thin features dropped."""
    top = float(m.bounding_box()[5])
    n = int(np.ceil(top / LAYER - 1e-6))
    out, dropped = [], []
    for k in range(1, n + 1):
        cs, gone = drop_thin(m.slice(LAYER * k - LAYER / 2 - 1e-4), seg)
        if gone > 0:
            dropped.append(dict(layer_top_z_mm=round(LAYER * k, 3), area_mm2=round(gone, 2)))
        d = g + (ef if k <= ef_layers else 0.0)
        if d > 0:
            cs = cs.offset(d, JoinType.Round, 2.0, seg)
        out.append(cs)
    return out, dropped


def as_printed(m, g=0.0, ef=0.0, ef_layers=0, sag=0.0, sag_min_width=1.2, seg=24):
    """As-printed solid in print orientation, plus a short record of what was done."""
    secs, dropped = layer_sections(m, g, ef, ef_layers, seg)
    slabs = []
    for k, cs in enumerate(secs, start=1):
        z0, z1 = LAYER * (k - 1), LAYER * k
        if slabs and _same(slabs[-1][0], cs):
            slabs[-1] = (slabs[-1][0], slabs[-1][1], z1)
        else:
            slabs.append((cs, z0, z1))
    solids = [Manifold.extrude(cs, z1 - z0).translate([0, 0, z0]) for cs, z0, z1 in slabs if not cs.is_empty()]
    sagged = []
    r = sag_min_width / 2
    for k in range(2, len(secs) + 1):
        # simplify() drops the zero-area slivers a 2D difference leaves along arcs; with them in,
        # the negative offset below can return nothing at all.
        free = (secs[k - 1] - secs[k - 2]).simplify(1e-6)
        if free.is_empty():
            continue
        core = free.offset(-r, JoinType.Round, 2.0, seg)
        if core.is_empty():
            continue
        wide = core.offset(r + 1e-3, JoinType.Round, 2.0, seg) ^ free
        if wide.is_empty():
            continue
        z = LAYER * (k - 1)
        sagged.append(dict(underside_z_mm=round(z, 3), area_mm2=round(float(wide.area()), 2)))
        if sag > 0:
            solids.append(Manifold.extrude(wide, sag).translate([0, 0, z - sag]))
    out = Manifold.batch_boolean(solids, OpType.Add)
    assert str(out.status()) == 'Error.NoError'
    info = dict(layers=len(secs), top_z_mm=round(LAYER * len(secs), 3), distinct_slabs=len(slabs),
                triangles=int(out.num_tri()), volume_mm3=round(float(out.volume()), 1),
                flat_unsupported_undersides=sagged, thin_features_not_printed=dropped)
    return out, info


def build_all(src=V18, scenario='nominal'):
    """{part: as-printed Manifold in ASSEMBLED coordinates}, plus per-part info."""
    p = SCENARIOS[scenario]
    solids, infos = {}, {}
    for name in PARTS:
        m = load_stl(Path(src) / 'print' / f'{name}.stl')
        off = print_to_assembly_offset(src, name)
        pm, info = as_printed(m, **p)
        # The print STL is centred on the bed in XY; put the part back where it is assembled.
        solids[name] = pm.translate(off)
        info['print_to_assembly_offset_mm'] = off
        info['nominal_volume_mm3'] = round(float(m.volume()), 1)
        infos[name] = info
    return solids, infos


def build_cad(src=V18):
    """The untouched v18 assembly meshes, as the control case."""
    return {name: load_stl(Path(src) / 'assembly' / f'{name}.stl') for name in PARTS}


if __name__ == '__main__':
    import json
    import sys
    import time
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else V18
    for scen in SCENARIOS:
        t0 = time.monotonic()
        solids, infos = build_all(src, scen)
        print(f'== {scen} {SCENARIOS[scen]}  built in {time.monotonic() - t0:.1f} s')
        for name, info in infos.items():
            flat = info.pop('flat_unsupported_undersides')
            thin = info.pop('thin_features_not_printed')
            print('  ', name, json.dumps(info))
            for row in flat:
                print('       flat unsupported underside', row)
            if thin:
                print('       thin features not printed: layers', thin[0]['layer_top_z_mm'], 'to', thin[-1]['layer_top_z_mm'],
                      ' area per layer', sorted({r['area_mm2'] for r in thin}))
