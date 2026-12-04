"""Independent measurements of the exported v18 meshes. Read-only on v18.

Run from anywhere:
  python measure_v18.py
Writes measure_v18_results.json next to this file.
"""
from pathlib import Path
import json
import numpy as np
import trimesh
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union
from manifold3d import Manifold, Mesh

V18 = Path(r"C:\Users\rober\Documents\3D Designs\Crimp Battle\v18")
OUT = Path(__file__).resolve().parent / "measure_v18_results.json"
ASM = V18 / "assembly"
PRT = V18 / "print"

NAMES = [
    "compact_frame_a",
    "compact_frame_b",
    "low_captured_sled",
    "adjustable_crimp_a",
    "adjustable_crimp_b",
]
STALE = [
    "centre_stitch_key_left",
    "centre_stitch_key_right",
    "frame_key_retainer_left",
    "frame_key_retainer_right",
]


def load(folder, name):
    mesh = trimesh.load_mesh(folder / f"{name}.stl", process=False)
    mesh.merge_vertices()
    return mesh


def dump_mesh(mesh):
    bounds = np.asarray(mesh.bounds, float)
    ext = bounds[1] - bounds[0]
    return {
        "bounds_mm": np.round(bounds, 3).tolist(),
        "extents_mm": np.round(ext, 3).tolist(),
        "min_z_mm": round(float(bounds[0, 2]), 3),
        "volume_mm3": round(float(mesh.volume), 1),
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "components": int(len(mesh.split(only_watertight=False))),
        "faces": int(len(mesh.faces)),
    }


def manifold_of(mesh):
    v = np.ascontiguousarray(mesh.vertices, dtype=np.float32)
    f = np.ascontiguousarray(mesh.faces, dtype=np.uint32)
    return Manifold(Mesh(v, f))


def overlap(a, b):
    if a.volume() <= 0 or b.volume() <= 0:
        return None
    return round(float((a ^ b).volume()), 3)


def section_union(mesh, origin, normal):
    cut = mesh.section(plane_origin=origin, plane_normal=normal)
    if cut is None:
        return Polygon()
    axis = int(np.argmax(np.abs(normal)))
    idx = [i for i in range(3) if i != axis]
    parts = []
    for loop in cut.discrete:
        pts = np.asarray(loop)[:, idx]
        if len(pts) < 3:
            continue
        poly = Polygon(pts)
        if not poly.is_valid:
            poly = poly.buffer(0)
        if poly.is_empty or poly.area < 1e-4:
            continue
        parts.append(poly)
    if not parts:
        return Polygon()
    return unary_union(parts)


def line_intervals(geom, z, x0, x1):
    if geom.is_empty:
        return []
    hit = geom.intersection(LineString([(x0, z), (x1, z)]))
    lines = []
    if hit.is_empty:
        return []
    geoms = getattr(hit, "geoms", [hit])
    out = []
    for g in geoms:
        if g.geom_type == "LineString" and g.length > 1e-6:
            xs = sorted(c[0] for c in g.coords)
            out.append([round(xs[0], 3), round(xs[-1], 3)])
        elif g.geom_type == "Point":
            continue
    out.sort()
    return out


def bed_area(mesh, tol=0.05):
    tri = mesh.triangles
    n = mesh.face_normals
    on = (tri[:, :, 2].max(axis=1) < mesh.bounds[0, 2] + tol) & (n[:, 2] < -0.95)
    if not np.any(on):
        return 0.0
    area = trimesh.triangles.area(tri[on]).sum()
    return round(float(area), 1)


def overhangs(mesh, min_z_clear=0.4):
    """Downward faces steeper than a printed top skin. Angle is from horizontal."""
    n = mesh.face_normals
    tri = mesh.triangles
    z = tri[:, :, 2].mean(axis=1)
    down = n[:, 2] < -0.05
    # Ignore the bed skin.
    down &= z > mesh.bounds[0, 2] + min_z_clear
    if not np.any(down):
        return {"area_mm2": 0, "worst_from_horizontal_deg": None, "bands_mm2": {}}
    area = trimesh.triangles.area(tri[down])
    # Angle between the downward normal and -Z equals the face angle from horizontal.
    ang = np.degrees(np.arccos(np.clip(-n[down, 2], 0, 1)))
    bands = {}
    for lo, hi, label in ((0, 20, "0-20"), (20, 35, "20-35"), (35, 45, "35-45"), (45, 60, "45-60")):
        bands[label] = round(float(area[(ang >= lo) & (ang < hi)].sum()), 1)
    worst = float(ang.min()) if len(ang) else None
    # The shallowest downward face is the one most likely to need support.
    shallow = ang < 45
    return {
        "downward_area_mm2": round(float(area.sum()), 1),
        "shallow_under_45deg_area_mm2": round(float(area[shallow].sum()), 1),
        "shallowest_from_horizontal_deg": None if worst is None else round(worst, 2),
        "area_by_angle_from_horizontal_mm2": bands,
    }


def inner_material_x(poly, z, side):
    """Innermost material x of the right (side>0) or left wall at height z."""
    if poly.is_empty:
        return None
    intervals = line_intervals(poly, z, -130, 130)
    if not intervals:
        return None
    if side > 0:
        # Wall is the interval that contains the outer frame, x around +50.
        cands = [a for a, b in intervals if b > 40 and a < 80]
        return None if not cands else min(a for a, b in intervals if b > 40 and a < 80)
    cands = [b for a, b in intervals if a < -40 and b > -80]
    return None if not cands else max(b for a, b in intervals if a < -40 and b > -80)


def polygon_gap(a, b, window):
    if a.is_empty or b.is_empty:
        return {"empty": True}
    aa = a.intersection(window)
    bb = b.intersection(window)
    if aa.is_empty or bb.is_empty:
        return {"empty": True, "a_area": round(float(aa.area), 3), "b_area": round(float(bb.area), 3)}
    inter = aa.intersection(bb).area
    return {
        "overlap_area_mm2": round(float(inter), 3),
        "separation_mm": round(float(aa.distance(bb)), 3),
        "a_bounds": [round(v, 3) for v in aa.bounds],
        "b_bounds": [round(v, 3) for v in bb.bounds],
    }


def section_properties(mesh, y):
    """Same polygon-moment screen as structural_screen.py, one station."""
    cut = mesh.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    region = None
    from shapely.geometry import GeometryCollection
    from shapely.geometry.polygon import orient
    acc = GeometryCollection()
    for loop in cut.discrete:
        polygon = Polygon(loop[:, [0, 2]])
        if not polygon.is_valid:
            polygon = polygon.buffer(0)
        acc = acc.symmetric_difference(polygon)
    polygons = [acc] if acc.geom_type == "Polygon" else list(acc.geoms)
    area = first = second = 0.0
    for polygon in polygons:
        polygon = orient(polygon, sign=1.0)
        for ring in [polygon.exterior, *polygon.interiors]:
            pts = np.asarray(ring.coords)[:-1]
            x, z = pts[:, 0], pts[:, 1]
            nx, nz = np.roll(x, -1), np.roll(z, -1)
            cross = x * nz - nx * z
            area += cross.sum() / 2
            first += ((z + nz) * cross).sum() / 6
            second += ((z * z + z * nz + nz * nz) * cross).sum() / 12
    cz = first / area
    inertia = second - area * cz * cz
    low, high = acc.bounds[1], acc.bounds[3]
    st = inertia / (high - cz)
    force = 1000.0
    stress = force / area + force * (28.8 - cz) / st
    return {
        "y_mm": y,
        "area_mm2": round(float(area), 2),
        "centroid_z_mm": round(float(cz), 3),
        "z_bounds_mm": [round(float(low), 3), round(float(high), 3)],
        "nominal_stress_at_z28.8_MPa": round(float(stress), 2),
    }


def main():
    asm = {n: load(ASM, n) for n in NAMES}
    prt = {n: load(PRT, n) for n in NAMES}
    report = {"assembly": {}, "print": {}, "stale_print": {}}
    for n in NAMES:
        report["assembly"][n] = dump_mesh(asm[n])
        row = dump_mesh(prt[n])
        row["bed_contact_area_mm2"] = bed_area(prt[n])
        row["margin_to_256_mm"] = [round(256 - float(v), 2) for v in (prt[n].bounds[1] - prt[n].bounds[0])]
        row["overhangs"] = overhangs(prt[n])
        report["print"][n] = row
    for n in STALE:
        path = PRT / f"{n}.stl"
        if path.exists():
            mesh = load(PRT, n)
            report["stale_print"][n] = dump_mesh(mesh)

    A, B = asm["compact_frame_a"], asm["compact_frame_b"]
    S, GA, GB = asm["low_captured_sled"], asm["adjustable_crimp_a"], asm["adjustable_crimp_b"]
    Am, Bm, Sm = manifold_of(A), manifold_of(B), manifold_of(S)
    GAm, GBm = manifold_of(GA), manifold_of(GB)

    # Seam plane and tooth reach.
    report["seam"] = {
        "frame_a_y_max_mm": round(float(A.bounds[1, 1]), 3),
        "frame_b_y_min_mm": round(float(B.bounds[0, 1]), 3),
        "frame_a_z_min_mm": round(float(A.bounds[0, 2]), 3),
        "frame_b_z_min_mm": round(float(B.bounds[0, 2]), 3),
        "closed_overlap_mm3": overlap(Am, Bm),
    }
    pulls = {}
    for d in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.5, 2.0):
        pulls[f"{d:.1f}"] = overlap(Am.translate([0, -d, 0]), Bm)
    report["seam"]["pull_apart_overlap_mm3"] = pulls

    # Tooth flank gap along Y, right tooth window, and the left one.
    flank = []
    for y in (0.2, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 5.5, 5.9):
        pa = section_union(A, [0, y, 0], [0, 1, 0])
        pb = section_union(B, [0, y, 0], [0, 1, 0])
        flank.append({
            "y_mm": y,
            "right": polygon_gap(pa, pb, sbox(46, -1, 74, 20)),
            "left": polygon_gap(pa, pb, sbox(-74, -1, -46, 20)),
        })
    report["seam"]["flank_gap"] = flank

    # Horizontal slices of the tooth: is the plan outline the same at two heights (vertical walls)?
    tooth_plan = []
    for z in (1.0, 8.0, 16.0):
        pa = section_union(A, [0, 0, z], [0, 0, 1])
        pb = section_union(B, [0, 0, z], [0, 0, 1])
        tooth_plan.append({
            "z_mm": z,
            "right": polygon_gap(pa, pb, sbox(46, -2, 74, 8)),
        })
    report["seam"]["tooth_plan_by_z"] = tooth_plan

    # Lip cantilever: inner wall x versus height, away from the seam boss and away from the palm.
    lip = []
    for y in (-40.0, -70.0):
        poly = section_union(A, [0, y, 0], [0, 1, 0])
        row = {"y_mm": y, "inner_x_by_z": {}}
        for z in (6.0, 8.0, 9.2, 9.7, 10.2, 11.0, 12.0, 14.0, 15.5):
            row["inner_x_by_z"][f"{z:.1f}"] = inner_material_x(poly, z, +1)
        # Point under the inner lip and a point inside the lip.
        row["point_x43_z8_inside"] = bool(poly.contains(LineString([(43, 8), (43.01, 8)]).centroid)) if not poly.is_empty else None
        # contains on a point:
        from shapely.geometry import Point
        row["air_under_lip_x43_z8"] = (not poly.contains(Point(43, 8))) if not poly.is_empty else None
        row["material_in_lip_x43_z12"] = bool(poly.contains(Point(43, 12))) if not poly.is_empty else None
        lip.append(row)
    report["guide_lip"] = lip

    # Sled versus the seam boss. Section both at y where the boss exists.
    boss_gaps = []
    for y in (2.0, 8.0, 16.0):
        ps = section_union(S, [0, y, 0], [0, 1, 0])
        # Frame half B owns +Y. Frame A owns -Y. Use whichever contains this y.
        frame = B if y >= 0 else A
        pf = section_union(frame, [0, y, 0], [0, 1, 0])
        for side, window in (("right", sbox(30, 5.5, 80, 9.3)), ("left", sbox(-80, 5.5, -30, 9.3))):
            boss_gaps.append({"y_mm": y, "side": side, "base_flange": polygon_gap(ps, pf, window)})
    report["sled_to_boss"] = boss_gaps

    # Bare-sled park. The backup stop is the low -Y face inside the channel,
    # not the thumb wall (y≈123) or the palm face (which reaches much higher).
    tri, nrm = B.triangles, B.face_normals
    face_y = tri[:, :, 1].mean(axis=1)
    face_z = tri[:, :, 2].mean(axis=1)
    face_x = np.abs(tri[:, :, 0]).mean(axis=1)
    # |x| mean sits near 43 because the stop spans the channel, and the face
    # reaches z=10, so the window has to include both.
    stop = (nrm[:, 1] < -0.95) & (face_x < 48) & (face_z > 5.0) & (face_z < 10.2) & (face_y > 105) & (face_y < 111.2)
    stop_y = float(np.median(face_y[stop])) if np.any(stop) else None
    sled_len = float(S.bounds[1, 1] - S.bounds[0, 1])
    report["park"] = {
        "backup_stop_y_mm": None if stop_y is None else round(stop_y, 3),
        "sled_length_mm": round(sled_len, 3),
        "trailing_end_when_sled_hits_stop_mm": None if stop_y is None else round(stop_y - sled_len, 3),
        "seam_is_y0": 0.0,
    }

    # Palm face and grip terminal, so the park-with-grips shortfall is measured.
    def plane_y(mesh, sign, y_guess, z_min=18.0, x_max=50.0):
        t, n = mesh.triangles, mesh.face_normals
        mask = (
            (sign * n[:, 1] > 0.99)
            & (np.abs(t[:, :, 1].mean(axis=1) - y_guess) < 4)
            & (t[:, :, 2].mean(axis=1) > z_min)
            & (np.abs(t[:, :, 0]).mean(axis=1) < x_max)
        )
        if not np.any(mask):
            return None
        return round(float(np.median(t[mask][:, :, 1])), 3)

    report["stops"] = {
        "palm_wall_b_y_mm": plane_y(B, -1, 111.8, 16, x_max=58),
        "grip_b_terminal_y_mm": plane_y(GB, +1, 62.0, 20),
        "grip_a_terminal_y_mm": plane_y(GA, -1, -62.0, 20),
        "crimp_top_z_mm": round(float(max(GA.bounds[1, 2], GB.bounds[1, 2])), 3),
        "palm_crest_z_mm": round(float(max(A.bounds[1, 2], B.bounds[1, 2])), 3),
        "crimp_a_x_extent_mm": None,
    }
    crimp_pts = GA.vertices[GA.vertices[:, 2] > 22]
    report["stops"]["crimp_a_width_mm"] = round(float(crimp_pts[:, 0].max() - crimp_pts[:, 0].min()), 3)
    report["stops"]["crimp_a_y_extent_mm"] = [round(float(crimp_pts[:, 1].min()), 3), round(float(crimp_pts[:, 1].max()), 3)]

    # Thumb contact face.
    t, n = A.triangles, A.face_normals
    thumb = (n[:, 1] < -0.99) & (t[:, :, 1].mean(axis=1) < -120) & (np.abs(t[:, :, 0]).mean(axis=1) > 60)
    if np.any(thumb):
        tv = t[thumb].reshape(-1, 3)
        report["thumb_a"] = {
            "contact_y_mm": round(float(tv[:, 1].mean()), 3),
            "x_span_mm": [round(float(np.abs(tv[:, 0]).min()), 2), round(float(np.abs(tv[:, 0]).max()), 2)],
            "z_span_mm": [round(float(tv[:, 2].min()), 2), round(float(tv[:, 2].max()), 2)],
        }

    # Closing the frame with the grips on the sled, parked against B's stop.
    if stop_y is not None:
        shift = stop_y - float(S.bounds[1, 1])  # move sled's +Y end onto the stop
        report["park"]["shift_applied_mm"] = round(shift, 3)
        parked_s = Sm.translate([0, shift, 0])
        report["park"]["bare_sled_vs_frame_a_mm3"] = overlap(parked_s, Am)
        report["park"]["bare_sled_vs_frame_b_mm3"] = overlap(parked_s, Bm)
        # Default grips (hold 55) and the two extreme holds. A's assembly y moves
        # opposite the hold delta because half A is rotated 180 degrees.
        grip_cases = {}
        for label, a_delta, b_delta in (("hold55", 0.0, 0.0), ("hold50", 5.0, -5.0), ("hold65", -10.0, 10.0)):
            ga = GAm.translate([0, shift + a_delta, 0])
            gb = GBm.translate([0, shift + b_delta, 0])
            moving = parked_s + ga + gb
            grip_cases[label] = {
                "vs_frame_a_mm3": overlap(moving, Am),
                "vs_frame_b_mm3": overlap(moving, Bm),
                "grip_a_only_vs_a_mm3": overlap(ga, Am),
                "grip_b_only_vs_b_mm3": overlap(gb, Bm),
            }
        report["park"]["with_grips"] = grip_cases

        # Vertical separation with the bare sled parked, and with it centred.
        lifts = {}
        for z in (0.0, 0.5, 2.0, 10.0, 40.0):
            lifts[f"{z:.1f}"] = {
                "a_up_vs_b_plus_parked_sled_mm3": overlap(Am.translate([0, 0, z]), Bm + parked_s),
                "a_up_vs_centred_sled_mm3": overlap(Am.translate([0, 0, z]), Sm),
            }
        report["vertical_separation"] = lifts

    # Grip tooth islands: horizontal slices should show a loose rectangle.
    islands = []
    for z in (12.5, 13.5, 14.5, 15.5, 16.5, 17.5):
        poly = section_union(GB, [0, 0, z], [0, 0, 1])
        parts = [poly] if poly.geom_type == "Polygon" else list(getattr(poly, "geoms", []))
        islands.append({
            "z_mm": z,
            "pieces": [
                {"area_mm2": round(float(p.area), 2), "bounds_xy": [round(v, 2) for v in p.bounds]}
                for p in parts if p.area > 0.5
            ],
        })
    report["grip_b_horizontal_slices"] = islands

    # Rail clearance at the hook and in the plain slot. Grip B is exported at hold 55.
    rail = []
    for y, label in ((15.0, "hook"), (40.0, "plain_slot")):
        ps = section_union(S, [0, y, 0], [0, 1, 0])
        pg = section_union(GB, [0, y, 0], [0, 1, 0])
        window = sbox(18, 9.0, 42, 17.2)
        rail.append({"y_mm": y, "region": label, "gap": polygon_gap(ps, pg, window)})
        # Per-height gap on the right flank: sled's outer x, then the next grip material.
        levels = []
        for z in (10.6, 11.4, 12.2, 13.0, 14.0, 15.2, 15.8):
            s_int = line_intervals(ps, z, 18, 42)
            g_int = line_intervals(pg, z, 18, 42)
            levels.append({"z_mm": z, "sled_x": s_int, "grip_x": g_int})
        rail[-1]["levels"] = levels
    report["rail_clearance_grip_b"] = rail

    # Tooth sits in a notch: sample points.
    samples = []
    # Grip B hold 55: teeth at world y = 55-20 = 35 (height 2, z 13-16) and 55-30 = 25 (height 1, z 14-16).
    queries = [
        ("tall_tooth_core", [0, 35, 14.0]),
        ("tall_tooth_should_miss_sled", [0, 35, 14.0]),
        ("notch_wall_beside_tall", [0, 36.6, 14.0]),
        ("air_under_short_tooth", [0, 25, 13.4]),
        ("short_tooth_core", [0, 25, 14.7]),
        ("notch_wall_beside_short", [0, 26.6, 14.7]),
        ("above_rib", [0, 35, 15.6]),
    ]
    # A small cube instead of trimesh.contains: this environment has no rtree.
    def hits(solid, p, r=0.2):
        cube = Manifold.cube([r, r, r]).translate([p[0] - r / 2, p[1] - r / 2, p[2] - r / 2])
        return overlap(solid, cube)

    for name, p in queries:
        samples.append({
            "name": name,
            "xyz": p,
            "sled_overlap_mm3": hits(Sm, p),
            "grip_overlap_mm3": hits(GBm, p),
        })
    report["tooth_point_samples"] = samples

    # Uplift until the hook catches the rail. Pure vertical, grip B, hold 55.
    catch = []
    first = None
    for step in np.round(np.arange(0.0, 2.01, 0.1), 2):
        vol = overlap(GBm.translate([0, 0, float(step)]), Sm)
        catch.append({"lift_mm": float(step), "overlap_mm3": vol})
        if first is None and vol is not None and vol > 0.05:
            first = float(step)
    report["hook_catch"] = {"first_overlap_above_0.05_mm3_at_lift_mm": first, "scan": catch}

    # One tilt check at the published 6.71 degrees, grip B, about the hook midpoint.
    # Hook local y -40, world y = 55-40 = 15. Pivot z = dovetail top 15.5.
    pivot = np.array([0.0, 15.0, 15.5])
    tilt = GBm.translate((-pivot).tolist()).rotate([6.71, 0, 0]).translate(pivot.tolist())
    report["tilt_6.71deg_grip_b_vs_sled_mm3"] = overlap(tilt, Sm)
    report["tilt_6.71deg_grip_b_vs_closed_frame_mm3"] = overlap(tilt, Am + Bm)

    # Sled section screen at the notch and beside it. Independent of structural_screen.json.
    report["sled_sections"] = [section_properties(S, y) for y in (0.0, 10.0, 20.0, 22.5)]

    # Notch and tooth widths from a horizontal slice.
    def gap_widths(mesh, z, x_window=(-14, 14)):
        poly = section_union(mesh, [0, 0, z], [0, 0, 1])
        if poly.is_empty:
            return []
        clipped = poly.intersection(sbox(x_window[0], -60, x_window[1], 60))
        parts = [clipped] if clipped.geom_type == "Polygon" else list(getattr(clipped, "geoms", []))
        rows = []
        for p in parts:
            if p.is_empty or p.area < 1:
                continue
            rows.append({"y_span_mm": round(float(p.bounds[3] - p.bounds[1]), 3), "bounds_y": [round(p.bounds[1], 3), round(p.bounds[3], 3)], "area": round(float(p.area), 1)})
        return rows

    report["sled_notch_slice_z14"] = gap_widths(S, 14.0)
    report["grip_tooth_slice_z14"] = gap_widths(GB, 14.0)

    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"wrote {OUT}")
    # Short console summary for the log.
    brief = {
        "print_extents": {n: report["print"][n]["extents_mm"] for n in NAMES},
        "margins_256": {n: report["print"][n]["margin_to_256_mm"] for n in NAMES},
        "seam_pull": pulls,
        "park": report["park"],
        "lip": lip,
        "boss": boss_gaps,
        "hook_catch_mm": first,
        "tilt_overlap": report["tilt_6.71deg_grip_b_vs_sled_mm3"],
        "sections": report["sled_sections"],
        "stops": report["stops"],
        "islands_13.5": islands[1] if len(islands) > 1 else None,
    }
    print(json.dumps(brief, indent=2))


if __name__ == "__main__":
    main()
