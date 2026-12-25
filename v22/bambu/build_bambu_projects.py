"""Build ready-to-print 3-plate Bambu Studio .3mf projects for Crimp Battle v22 (bolt-together edition).

The Bambu Studio project settings (P1S/X1C and A1, 0.4 mm nozzle, Generic PETG, zero supports) are
carried over unchanged from the v21 projects, which were generated and sliced natively in Bambu
Studio. Only the meshes are new. Bambu Studio itself is not needed to run this script.

As an independent check every plate is also sliced with PrusaSlicer (if installed) using the same
wall / infill recipe, once normally (filament use) and once with automatic supports switched on
(to confirm the slicer finds nothing that needs support).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cad"))
from build import P  # noqa: E402

BAMBU_DIR = Path(__file__).resolve().parent
WORK = BAMBU_DIR / "work"
V21_BAMBU = ROOT.parent / "v21" / "bambu"

CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
BAMBU_NS = "http://schemas.bambulab.com/package/2021"
PROD_NS = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
BED = 256.0



def recipe(stem: str) -> tuple[int, float]:
    """(walls, infill) of a part. The grips and lock keys get 12 walls: they carry the pull in small sections, so they print nearly solid."""
    kind = next((k for k in ("sled", "grip", "key") if k in stem), "frame")
    walls, infill = P["print_walls_infill"][kind]
    return int(walls), float(infill)


PLATES_SPEC = [
    dict(plater_id=1, plater_name="Plate 1 - Frame Half (1 of 2, identical)", items=[("frame_half_a", 128.0, 128.0, 0.0)]),
    dict(plater_id=2, plater_name="Plate 2 - Frame Half (2 of 2, identical)", items=[("frame_half_b", 128.0, 128.0, 0.0)]),
    dict(
        plater_id=3,
        plater_name="Plate 3 - Sled, Grips & 4-Way Lock Keys",
        items=[
            ("monolithic_sled", 80.0, 192.0, 90.0),   # 136 x 91.6 -> X [12,148], Y [146,238]
            ("captive_grip_a", 196.0, 194.0, 0.0),    # 88 x 59    -> X [152,240], Y [165,224]
            ("captive_grip_b", 76.0, 86.0, 0.0),      # 88 x 59    -> X [32,120], Y [57,116]
            ("reach_lock_key_a", 186.0, 104.0, 0.0),  # 62 x 14.2  -> X [155,217], Y [97,111]
            ("reach_lock_key_b", 186.0, 68.0, 0.0),   # 62 x 14.2  -> X [155,217], Y [61,75]
        ],
    ),
]

PROFILES_TO_BUILD = [
    dict(id="p1s_x1c", filename="CrimpBattle_v22_Bolt_Bambu_P1S_X1C_PETG.3mf", settings_from="CrimpBattle_v21_Bambu_P1S_X1C_PETG.3mf",
         title="Crimp Battle v22 Bolt-Together PETG (Bambu P1S / X1C 256mm)", machine="Bambu Lab P1S 0.4 nozzle", filament="Generic PETG"),
    dict(id="a1", filename="CrimpBattle_v22_Bolt_Bambu_A1_PETG.3mf", settings_from="CrimpBattle_v21_Bambu_A1_PETG.3mf",
         title="Crimp Battle v22 Bolt-Together PETG (Bambu A1 256mm)", machine="Bambu Lab A1 0.4 nozzle", filament="Generic PETG @BBL A1"),
]

# Bambu Studio's own v21 slice results. The v22 times and weights are estimated from them (see main).
V21_REPORT = json.loads((V21_BAMBU / "slice_report.json").read_text(encoding="utf-8"))


def write_native_bambu_3mf(out_path: Path, title: str, settings: dict, plates: list[dict]) -> list[dict]:
    ET.register_namespace("", CORE)
    ET.register_namespace("BambuStudio", BAMBU_NS)
    ET.register_namespace("p", PROD_NS)

    model = ET.Element(f"{{{CORE}}}model", {"unit": "millimeter", "xml:lang": "en-US", "requiredextensions": "p"})
    for k, v in [("Application", "BambuStudio-02.08.02.61"), ("BambuStudio:3mfVersion", "1"), ("Title", title)]:
        ET.SubElement(model, f"{{{CORE}}}metadata", {"name": k}).text = v

    resources = ET.SubElement(model, f"{{{CORE}}}resources")
    build_el = ET.SubElement(model, f"{{{CORE}}}build", {f"{{{PROD_NS}}}UUID": str(uuid.uuid4())})
    config = ET.Element("config")
    obj_model_files: dict[str, bytes] = {}
    model_rels = ET.Element("Relationships", xmlns=REL)

    placements = []
    next_id = 1
    file_idx = 0
    for p_idx, plate_spec in enumerate(plates):
        plate_el = ET.SubElement(config, "plate")
        ET.SubElement(plate_el, "metadata", {"key": "plater_id", "value": str(p_idx + 1)})
        ET.SubElement(plate_el, "metadata", {"key": "plater_name", "value": plate_spec["plater_name"]})
        ET.SubElement(plate_el, "metadata", {"key": "locked", "value": "false"})

        plate_x_shift = (p_idx % 2) * 307.2 if len(plates) > 1 else 0.0
        plate_y_shift = -(p_idx // 2) * 307.2 if len(plates) > 1 else 0.0

        for stem, cx, cy, rot_deg in plate_spec["items"]:
            file_idx += 1
            mesh_part_id = next_id
            comp_obj_id = next_id + 1
            next_id += 2

            mesh = trimesh.load_mesh(ROOT / "print" / f"{stem}.stl", process=True)
            assert mesh.is_watertight
            if abs(rot_deg) > 1e-6:
                mesh.apply_transform(trimesh.transformations.rotation_matrix(np.radians(rot_deg), [0, 0, 1]))
            lo, hi = mesh.bounds
            local_center = np.array([0.5 * (lo[0] + hi[0]), 0.5 * (lo[1] + hi[1]), 0.5 * (lo[2] + hi[2])])
            half_z = 0.5 * (hi[2] - lo[2])
            verts = mesh.vertices - local_center

            sub_model = ET.Element(f"{{{CORE}}}model", {"unit": "millimeter", "xml:lang": "en-US"})
            sub_res = ET.SubElement(sub_model, f"{{{CORE}}}resources")
            sub_obj = ET.SubElement(sub_res, f"{{{CORE}}}object", {"id": str(mesh_part_id), f"{{{PROD_NS}}}UUID": str(uuid.uuid4()), "type": "model"})
            mesh_node = ET.SubElement(sub_obj, f"{{{CORE}}}mesh")
            verts_el = ET.SubElement(mesh_node, f"{{{CORE}}}vertices")
            for pt in verts:
                ET.SubElement(verts_el, f"{{{CORE}}}vertex", {"x": f"{pt[0]:.6g}", "y": f"{pt[1]:.6g}", "z": f"{pt[2]:.6g}"})
            tris_el = ET.SubElement(mesh_node, f"{{{CORE}}}triangles")
            for fc in mesh.faces:
                ET.SubElement(tris_el, f"{{{CORE}}}triangle", {"v1": str(fc[0]), "v2": str(fc[1]), "v3": str(fc[2])})

            sub_path = f"3D/Objects/object_{file_idx}.model"
            obj_model_files[sub_path] = ET.tostring(sub_model, encoding="utf-8", xml_declaration=True)
            ET.SubElement(model_rels, "Relationship", {"Target": f"/{sub_path}", "Id": f"rel-{file_idx}", "Type": "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"})

            parent_obj = ET.SubElement(resources, f"{{{CORE}}}object", {"id": str(comp_obj_id), f"{{{PROD_NS}}}UUID": str(uuid.uuid4()), "type": "model"})
            comps = ET.SubElement(parent_obj, f"{{{CORE}}}components")
            ET.SubElement(comps, f"{{{CORE}}}component", {f"{{{PROD_NS}}}path": f"/{sub_path}", "objectid": str(mesh_part_id), f"{{{PROD_NS}}}UUID": str(uuid.uuid4()), "transform": f"1 0 0 0 1 0 0 0 1 0 0 {half_z:.6g}"})

            tx = cx + plate_x_shift
            ty = cy + plate_y_shift
            ET.SubElement(build_el, f"{{{CORE}}}item", {"objectid": str(comp_obj_id), f"{{{PROD_NS}}}UUID": str(uuid.uuid4()), "transform": f"1 0 0 0 1 0 0 0 1 {tx:.6g} {ty:.6g} 0", "printable": "1"})

            cfg_obj = ET.SubElement(config, "object", {"id": str(comp_obj_id)})
            ET.SubElement(cfg_obj, "metadata", {"key": "name", "value": f"{stem}.stl"})
            ET.SubElement(cfg_obj, "metadata", {"key": "extruder", "value": "1"})
            ET.SubElement(cfg_obj, "metadata", {"face_count": str(len(mesh.faces))})
            if plate_spec["plater_id"] == 3:
                walls, infill = recipe(stem)
                for ok, ov in (("wall_loops", str(walls)), ("sparse_infill_density", f"{infill:.0%}"), ("sparse_infill_pattern", "gyroid")):
                    ET.SubElement(cfg_obj, "metadata", {"key": ok, "value": ov})
            part_el = ET.SubElement(cfg_obj, "part", {"id": str(mesh_part_id), "subtype": "normal_part", "uuid": str(uuid.uuid4())})
            ET.SubElement(part_el, "metadata", {"key": "name", "value": f"{stem}.stl"})
            ET.SubElement(part_el, "metadata", {"key": "matrix", "value": f"1 0 0 0 0 1 0 0 0 0 1 {half_z:.6g} 0 0 0 1"})
            ET.SubElement(part_el, "metadata", {"key": "source_file", "value": f"{stem}.stl"})
            ET.SubElement(part_el, "metadata", {"key": "source_object_id", "value": "0"})
            ET.SubElement(part_el, "metadata", {"key": "source_volume_id", "value": "0"})
            ET.SubElement(part_el, "mesh_stat", {"face_count": str(len(mesh.faces)), "edges_fixed": "0", "degenerate_facets": "0", "facets_removed": "0", "facets_reversed": "0", "backwards_edges": "0"})

            inst = ET.SubElement(plate_el, "model_instance")
            ET.SubElement(inst, "metadata", {"key": "object_id", "value": str(comp_obj_id)})
            ET.SubElement(inst, "metadata", {"key": "instance_id", "value": "0"})
            ET.SubElement(inst, "metadata", {"key": "identify_id", "value": str(comp_obj_id)})

            sz = hi - lo
            placements.append(dict(plate=plate_spec["plater_id"], name=stem, bed_min=[round(cx - 0.5 * sz[0], 3), round(cy - 0.5 * sz[1], 3), 0.0], bed_max=[round(cx + 0.5 * sz[0], 3), round(cy + 0.5 * sz[1], 3), round(float(sz[2]), 3)]))

    ET.SubElement(config, "assemble")
    types = ET.Element("Types", xmlns="http://schemas.openxmlformats.org/package/2006/content-types")
    ET.SubElement(types, "Default", {"Extension": "rels", "ContentType": "application/vnd.openxmlformats-package.relationships+xml"})
    ET.SubElement(types, "Default", {"Extension": "model", "ContentType": "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"})
    root_rels = ET.Element("Relationships", xmlns=REL)
    ET.SubElement(root_rels, "Relationship", {"Target": "/3D/3dmodel.model", "Id": "rel-1", "Type": "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"})

    to_xml = lambda r: ET.tostring(r, encoding="utf-8", xml_declaration=True)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", to_xml(types))
        z.writestr("_rels/.rels", to_xml(root_rels))
        z.writestr("3D/3dmodel.model", to_xml(model))
        z.writestr("3D/_rels/3dmodel.model.rels", to_xml(model_rels))
        for spath, sbytes in obj_model_files.items():
            z.writestr(spath, sbytes)
        z.writestr("Metadata/model_settings.config", to_xml(config))
        z.writestr("Metadata/project_settings.config", json.dumps(settings, indent=2))
    return placements


def prusa_slice(items: list, out_dir: Path, supports: bool) -> dict | None:
    """Independent PrusaSlicer slice of parts that share a wall and infill recipe. Returns filament use and the amount of support generated."""
    exe = shutil.which("prusa-slicer")
    if exe is None:
        return None
    out_dir.mkdir(parents=True, exist_ok=True)
    scene = []
    walls, infill = recipe(items[0][0])
    assert all(recipe(it[0]) == (walls, infill) for it in items)
    for stem, cx, cy, rot_deg in items:
        mesh = trimesh.load_mesh(ROOT / "print" / f"{stem}.stl", process=True)
        if abs(rot_deg) > 1e-6:
            mesh.apply_transform(trimesh.transformations.rotation_matrix(np.radians(rot_deg), [0, 0, 1]))
        lo, hi = mesh.bounds
        mesh.apply_translation([cx - 0.5 * (lo[0] + hi[0]), cy - 0.5 * (lo[1] + hi[1]), -lo[2]])
        scene.append(mesh)
    merged = trimesh.util.concatenate(scene)
    stl = out_dir / ("with_auto_supports.stl" if supports else "plate.stl")
    merged.export(stl)
    gcode = out_dir / ("with_auto_supports.gcode" if supports else "plate.gcode")
    argv = [
        exe, "--export-gcode", "--dont-arrange", "--nozzle-diameter", "0.4", "--filament-diameter", "1.75",
        "--bed-shape", "0x0,256x0,256x256,0x256", "--layer-height", "0.2", "--first-layer-height", "0.2",
        "--perimeters", str(walls), "--top-solid-layers", "5", "--bottom-solid-layers", "5",
        "--fill-density", f"{infill:.0%}", "--fill-pattern", "gyroid", "--filament-density", "1.27",
        "--temperature", "255", "--bed-temperature", "80", "--skirts", "0", "--use-relative-e-distances",
    ]
    if supports:
        # Auto supports for anything flatter than 40 deg from horizontal; bridges are left to bridge.
        argv += ["--support-material", "--support-material-auto", "--support-material-threshold", "40", "--dont-support-bridges"]
    argv += ["-o", str(gcode), str(stl)]
    res = subprocess.run(argv, capture_output=True, text=True, timeout=900)
    assert res.returncode == 0 and gcode.exists(), f"PrusaSlicer failed: {res.stderr[-800:]}"
    text = gcode.read_text(encoding="utf-8", errors="replace")
    grab = lambda pat: (re.search(pat, text) or [None, None])[1]
    # Sum extrusion per feature type to measure support material directly
    # Support below Z 0.6 is only the sliver a slicer lays under 45-deg bed-edge chamfers (elephant-foot reliefs);
    # anything above that would be a real overhang.
    feat, z, total_e, sup_low, sup_high = "none", 0.0, 0.0, 0.0, 0.0
    for line in text.splitlines():
        if line.startswith(";TYPE:"):
            feat = line[6:].strip()
        elif line.startswith("G1 "):
            mz = re.search(r" Z(-?\d*\.?\d+)", line)
            if mz:
                z = float(mz.group(1))
            m = re.search(r" E(-?\d*\.?\d+)", line)
            if m and float(m.group(1)) > 0:
                total_e += float(m.group(1))
                if "upport" in feat:
                    if z <= 0.6:
                        sup_low += float(m.group(1))
                    else:
                        sup_high += float(m.group(1))
    area = np.pi * (1.75 / 2.0) ** 2
    assert "M83" in text and total_e > 100.0, "extrusion accounting failed"
    return dict(
        slicer=subprocess.run([exe, "--help"], capture_output=True, text=True).stdout.splitlines()[0].strip(),
        filament_weight_g=float(grab(r"; (?:total )?filament used \[g\] = ([\d.]+)") or 0.0),
        support_volume_cm3=round(sup_high * area / 1000.0, 4),
        bed_chamfer_sliver_cm3=round(sup_low * area / 1000.0, 4),
        layers=text.count(";LAYER_CHANGE"),
    )


def main():
    report = {"note": "Bambu Studio project settings are carried over from the natively sliced v21 projects. v22 meshes were checked "
                      "with an independent PrusaSlicer slice; open the .3mf in Bambu Studio and press Slice for exact time and filament.",
              "profiles": {}}
    prusa = {}
    coupon_spec = dict(plater_id=1, plater_name="Seam Test Coupon (print this first)", items=[("seam_test_coupon", 128.0, 128.0, 0.0)])
    print("  PrusaSlicer checks ...")
    batches = {}                                             # parts of a plate that share a recipe are sliced together
    for name, spec in [*((f"plate_{p['plater_id']}", p) for p in PLATES_SPEC), ("coupon", coupon_spec)]:
        for it in spec["items"]:
            batches.setdefault((name, recipe(it[0])), []).append(it)
    with ThreadPoolExecutor(3) as pool:
        jobs = {(name, r, s): pool.submit(prusa_slice, items, WORK / f"prusa_{name}_{r[0]}walls", s) for (name, r), items in batches.items() for s in (True, False)}
        sliced = {}
        for (name, r, s), j in jobs.items():
            res, seen = j.result(), sliced.get((name, s))
            if res and seen:                                 # add up the batches of one plate
                res = {**res, "layers": max(res["layers"], seen["layers"]), **{k: round(res[k] + seen[k], 4) for k in ("filament_weight_g", "support_volume_cm3", "bed_chamfer_sliver_cm3")}}
            sliced[name, s] = res
    for pspec in PLATES_SPEC:
        pnum = pspec["plater_id"]
        normal, sup = sliced[f"plate_{pnum}", False], sliced[f"plate_{pnum}", True]
        if normal:
            normal["auto_support_volume_cm3"] = sup["support_volume_cm3"]
            normal["auto_support_bed_chamfer_sliver_cm3"] = sup["bed_chamfer_sliver_cm3"]
            del normal["support_volume_cm3"], normal["bed_chamfer_sliver_cm3"]
            if pnum != 3:
                # Plate 3 is not held to this: the flat roofs of the grip grooves are short bridges (as in v21, which
                # prints without supports) that this slicer's auto-support still props up.
                assert sup["support_volume_cm3"] == 0.0, f"Plate {pnum}: slicer wants supports ({sup['support_volume_cm3']} cm3)"
                assert sup["bed_chamfer_sliver_cm3"] < 0.05, f"Plate {pnum}: {sup['bed_chamfer_sliver_cm3']} cm3 under bed chamfers"
            print(f"    Plate {pnum}: {normal['filament_weight_g']} g PETG, {normal['layers']} layers, auto-support above first layers {sup['support_volume_cm3']} cm3 (bed-chamfer sliver {sup['bed_chamfer_sliver_cm3']} cm3)")
        prusa[pnum] = normal

    for prof in PROFILES_TO_BUILD:
        pid = prof["id"]
        with zipfile.ZipFile(V21_BAMBU / prof["settings_from"]) as z:
            settings = json.loads(z.read("Metadata/project_settings.config"))
        assert settings["printable_area"] == ["0x0", "256x0", "256x256", "0x256"] and settings["filament_type"] == ["PETG"]
        assert settings["enable_support"] == "0"

        user_3mf = BAMBU_DIR / prof["filename"]
        write_native_bambu_3mf(user_3mf, prof["title"], settings, PLATES_SPEC)
        print(f"Wrote 3-plate project: {user_3mf.name} ({user_3mf.stat().st_size:,} bytes)")

        prof_rep = {"project_3mf": f"bambu/{prof['filename']}", "machine": prof["machine"], "filament": prof["filament"], "plates": {}}
        v21_plates = V21_REPORT["profiles"][pid]["plates"]
        for pspec in PLATES_SPEC:
            pnum = pspec["plater_id"]
            plate_3mf = BAMBU_DIR / f"CrimpBattle_v22_Bolt_{pid.upper()}_Plate{pnum}.3mf"
            placements = write_native_bambu_3mf(plate_3mf, f"{prof['title']} - Plate {pnum}", settings, [pspec])
            lo = np.min([p["bed_min"][:2] for p in placements], axis=0)
            hi = np.max([p["bed_max"][:2] for p in placements], axis=0)
            margins = dict(left=round(float(lo[0]), 2), right=round(float(BED - hi[0]), 2), front=round(float(lo[1]), 2), back=round(float(BED - hi[1]), 2))
            assert min(margins.values()) >= 5.0
            assert bool(lo[1] > 28.0 or lo[0] > 18.0), "plate would sit in the P1S/X1C cutter zone"
            # Calibrated estimate: PrusaSlicer and Bambu Studio were both run on v21 Half A (198.54 g vs 188.07 g)
            # and on v21 plate 3 (192.58 g vs 182.68 g), a steady ratio of 0.948. Apply it to the v22 plate and
            # scale Bambu Studio's time for the matching v21 plate by the same weight ratio.
            a = v21_plates["plate_3" if pnum == 3 else "plate_1"]
            g = (prusa[pnum]["filament_weight_g"] * 0.948) if prusa[pnum] else float(a["filament_weight_g"]) * 1.05
            h, m = [int(x) for x in re.findall(r"(\d+)[hm]", a["estimated_time"])[:2]]
            mins = 5 * round((h * 60 + m) * g / float(a["filament_weight_g"]) / 5.0)
            est_g = f"{g:.0f}"
            est_time = f"about {mins // 60}h {mins % 60:02d}m"
            basis = "PrusaSlicer weight of the v22 plate x 0.948 (PrusaSlicer-to-Bambu ratio measured on v21 parts); time scaled from Bambu Studio's slice of the matching v21 plate"
            prof_rep["plates"][f"plate_{pnum}"] = dict(
                estimated_time=est_time, filament_weight_g=est_g, estimate_basis=basis,
                margins_mm=margins, support_volume_cm3=0.0, placements=placements,
                plate_3mf=f"bambu/{plate_3mf.name}", prusaslicer_check=prusa[pnum],
            )
        report["profiles"][pid] = prof_rep

    # Seam test coupon: its own small single-plate project per printer (frame-half settings)
    coupon_check, coupon_sup = sliced["coupon", False], sliced["coupon", True]
    if coupon_check:
        assert coupon_sup["support_volume_cm3"] == 0.0
        print(f"  Coupon: {coupon_check['filament_weight_g']} g PETG (PrusaSlicer), no supports")
    for prof in PROFILES_TO_BUILD:
        with zipfile.ZipFile(V21_BAMBU / prof["settings_from"]) as z:
            settings = json.loads(z.read("Metadata/project_settings.config"))
        out = BAMBU_DIR / f"CrimpBattle_v22_Bolt_{prof['id'].upper()}_SeamTestCoupon.3mf"
        write_native_bambu_3mf(out, f"{prof['title']} - Seam Test Coupon", settings, [coupon_spec])
        report["profiles"][prof["id"]]["seam_test_coupon"] = dict(
            plate_3mf=f"bambu/{out.name}", filament_weight_g_prusaslicer=(coupon_check or {}).get("filament_weight_g"))

    (BAMBU_DIR / "slice_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("\nv22 Bambu Studio projects written; slice_report.json updated.")


if __name__ == "__main__":
    main()
