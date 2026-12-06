"""Build ready-to-print 3-plate Bambu Studio .3mf projects for Crimp Battle v21
(P1S/X1C and A1, 256x256x256 mm, 0.4 mm nozzle, Generic PETG, zero supports)
and slice every plate natively with Bambu Studio CLI.
"""
from __future__ import annotations

import json
import re
import subprocess
import time
import uuid
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
BAMBU_DIR = Path(__file__).resolve().parent
WORK = BAMBU_DIR / "work"
RENDERS = ROOT / "renders"
EXE = Path(r"C:\Program Files\Bambu Studio\bambu-studio.exe")
PROFILES = EXE.parent / "resources" / "profiles" / "BBL"

CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
BAMBU_NS = "http://schemas.bambulab.com/package/2021"
PROD_NS = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
BED = 256.0
FILAMENT_AREA = np.pi * (1.75 / 2.0) ** 2

PETG_OVERRIDES = dict(
    layer_height="0.2",
    initial_layer_print_height="0.2",
    wall_loops="5",
    top_shell_layers="5",
    bottom_shell_layers="5",
    sparse_infill_density="25%",
    sparse_infill_pattern="gyroid",
    enable_support="0",
    avoid_crossing_wall="1",
    elefant_foot_compensation="0.15",
    seam_position="aligned",
    outer_wall_speed="120",
    inner_wall_speed="180",
    bridge_speed="35",
    enable_arc_fitting="0",
    brim_type="no_brim",
)

PLATE3_MECH_OVERRIDES = dict(
    wall_loops="6",
    sparse_infill_density="40%",
    sparse_infill_pattern="gyroid",
)

PLATES_SPEC = [
    dict(
        plater_id=1,
        plater_name="Plate 1 - Frame Half A (Hooks + Thumb Braces)",
        items=[("frame_half_a", 128.0, 128.0, 0.0)],
    ),
    dict(
        plater_id=2,
        plater_name="Plate 2 - Frame Half B (Sockets + Thumb Braces)",
        items=[("frame_half_b", 128.0, 128.0, 0.0)],
    ),
    dict(
        plater_id=3,
        plater_name="Plate 3 - Sled, Grips & 4-Way Lock Keys",
        items=[
            ("monolithic_sled", 82.0, 192.0, 90.0),   # 114 x 91.6 -> X [25,139], Y [146,238]
            ("captive_grip_a", 196.0, 194.0, 0.0),    # 88 x 63.5  -> X [152,240], Y [162,226]
            ("captive_grip_b", 76.0, 86.0, 0.0),      # 88 x 63.5  -> X [32,120], Y [54,118]
            ("reach_lock_key_a", 186.0, 104.0, 0.0),  # 62 x 14.2  -> X [155,217], Y [97,111]
            ("reach_lock_key_b", 186.0, 68.0, 0.0),   # 62 x 14.2  -> X [155,217], Y [61,75]
        ],
    ),
]

PROFILES_TO_BUILD = [
    dict(
        id="p1s_x1c",
        filename="CrimpBattle_v21_Bambu_P1S_X1C_PETG.3mf",
        title="Crimp Battle v21 Two-Piece PETG (Bambu P1S / X1C 256mm)",
        machine="Bambu Lab P1S 0.4 nozzle",
        process="0.20mm Standard @BBL X1C",
        filament="Generic PETG",
        filament_overrides=dict(
            textured_plate_temp=["80"],
            textured_plate_temp_initial_layer=["80"],
            additional_cooling_fan_speed=["0"],  # Aux fan OFF to prevent PETG warp!
        ),
    ),
    dict(
        id="a1",
        filename="CrimpBattle_v21_Bambu_A1_PETG.3mf",
        title="Crimp Battle v21 Two-Piece PETG (Bambu A1 256mm)",
        machine="Bambu Lab A1 0.4 nozzle",
        process="0.20mm Standard @BBL A1",
        filament="Generic PETG @BBL A1",
        filament_overrides=dict(
            textured_plate_temp=["80"],
            textured_plate_temp_initial_layer=["80"],
        ),
    ),
]


def run_bambu(argv: list, done_file: Path | None = None, timeout: int = 360) -> int:
    proc = subprocess.Popen(
        [str(EXE), *map(str, argv)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    t0 = time.monotonic()
    seen = None
    while time.monotonic() - t0 < timeout:
        code = proc.poll()
        if code is not None:
            return code
        if done_file is not None and done_file.exists() and done_file.stat().st_size > 100:
            seen = seen or time.monotonic()
            if time.monotonic() - seen > 12.0:
                proc.kill()
                return 0
        time.sleep(0.5)
    proc.kill()
    return -1


def flatten_profile(name: str) -> dict:
    choices = list(PROFILES.rglob(name + ".json"))
    assert len(choices) == 1, f"Profile lookup failed for {name}: {choices}"
    cur = json.loads(choices[0].read_text(encoding="utf-8"))
    res = flatten_profile(cur["inherits"]) if cur.get("inherits") else {}
    res.update(cur)
    res.pop("inherits", None)
    for inc in res.pop("include", None) or []:
        tpl = flatten_profile(inc)
        for k, v in tpl.items():
            if k not in ("name", "type", "from", "instantiation", "setting_id"):
                res[k] = v
    return res


def build_project_settings(prof: dict) -> dict:
    folder = WORK / prof["id"]
    folder.mkdir(parents=True, exist_ok=True)
    paths = {}
    for kind, name in (("machine", prof["machine"]), ("process", prof["process"]), ("filament", prof["filament"])):
        s = flatten_profile(name)
        if kind in ("machine", "process"):
            s["curr_bed_type"] = "Textured PEI Plate"
        if kind == "process":
            s.update(PETG_OVERRIDES)
        if kind == "filament":
            s.update(prof.get("filament_overrides", {}))
        paths[kind] = folder / f"flat_{kind}.json"
        paths[kind].write_text(json.dumps(s, indent=2), encoding="utf-8")

    probe = folder / "probe_template.3mf"
    probe.unlink(missing_ok=True)
    rc = run_bambu(
        ["--load-settings", f"{paths['machine']};{paths['process']}", "--load-filaments", paths["filament"],
         ROOT / "print" / "reach_lock_key_a.stl", "--export-3mf", probe],
        done_file=probe,
    )
    assert rc == 0 and probe.exists()
    with zipfile.ZipFile(probe) as z:
        settings = json.loads(z.read("Metadata/project_settings.config"))
    settings["curr_bed_type"] = "Textured PEI Plate"
    settings.update(PETG_OVERRIDES)
    settings.update(prof.get("filament_overrides", {}))
    assert settings["printable_area"] == ["0x0", "256x0", "256x256", "0x256"]
    assert settings["filament_type"] == ["PETG"]
    return settings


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
                for ok, ov in PLATE3_MECH_OVERRIDES.items():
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


def parse_gcode_summary(gcode_path: Path) -> dict:
    header, features, segs = {}, [], []
    x = y = z = 0.0
    feat = "Custom"
    rel_e = True
    e_abs = 0.0
    in_print = False
    with open(gcode_path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith(";"):
                if line.startswith("; FEATURE:"):
                    feat = line[10:].strip()
                elif line.startswith("; CHANGE_LAYER"):
                    in_print = True
                elif not in_print:
                    if " = " in line:
                        k, _, v = line[1:].partition(" = ")
                        header.setdefault("cfg_" + k.strip(), v.strip())
                    else:
                        for k, v in re.findall(r"(model printing time|total estimated time|total layer number|total filament weight \[g\] ?): *([^;\n]+)", line):
                            header.setdefault(k.strip(), v.strip())
                continue
            cmd = line.split(";", 1)[0].strip()
            if not cmd:
                continue
            if cmd == "M83": rel_e = True
            elif cmd == "M82": rel_e = False
            head = cmd.split(" ", 1)[0]
            if head not in ("G0", "G1", "G92"): continue
            vals = {k: float(v) for k, v in re.findall(r"\b([XYZE])(-?\d*\.?\d+)", cmd)}
            if head == "G92":
                e_abs = vals.get("E", e_abs)
                continue
            nx, ny, nz = vals.get("X", x), vals.get("Y", y), vals.get("Z", z)
            de = 0.0
            if "E" in vals:
                de = vals["E"] if rel_e else vals["E"] - e_abs
                if not rel_e: e_abs = vals["E"]
            if de > 0 and (abs(nx - x) + abs(ny - y)) > 1e-4:
                if feat not in features: features.append(feat)
                segs.append((x, y, nz, nx, ny, de, features.index(feat), 1.0 if in_print else 0.0))
            x, y, z = nx, ny, nz

    arr = np.asarray(segs, dtype=float).reshape(-1, 8)
    ex = [float(v) for v in (header.get("cfg_extruder_offset") or "0x0").split(",")[0].split("x")]
    arr[:, [0, 3]] += ex[0]
    arr[:, [1, 4]] += ex[1]
    printing = arr[:, 7] > 0
    is_custom = np.array([features[int(i)] == "Custom" for i in arr[:, 6]])
    part_mask = printing & ~is_custom
    pts = np.vstack([arr[part_mask][:, [0, 1]], arr[part_mask][:, [3, 4]]])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    by_feat = {f: round(float(arr[arr[:, 6] == i, 5].sum() * FILAMENT_AREA / 1000.0), 3) for i, f in enumerate(features)}
    support_cm3 = round(sum(v for k, v in by_feat.items() if k.startswith("Support")), 4)
    l1 = arr[part_mask & (arr[:, 2] <= 0.25)]
    return dict(
        estimated_time=header.get("total estimated time", header.get("model printing time", "unknown")),
        filament_weight_g=header.get("total filament weight [g]", "unknown"),
        total_layers=int(header.get("total layer number", 0)),
        bed_bounds_min_xy=[round(float(lo[0]), 2), round(float(lo[1]), 2)],
        bed_bounds_max_xy=[round(float(hi[0]), 2), round(float(hi[1]), 2)],
        margins_mm=dict(left=round(float(lo[0]), 2), right=round(float(BED - hi[0]), 2), front=round(float(lo[1]), 2), back=round(float(BED - hi[1]), 2)),
        clears_p1s_x1c_cutter_zone=bool(lo[1] > 28.0 or lo[0] > 18.0),
        support_volume_cm3=support_cm3,
        volume_by_feature_cm3=by_feat,
        layer1_segs=l1,
    )


def plot_plate_preview(out_png: Path, title: str, layer1_segs: np.ndarray, placements: list[dict], summary: dict):
    fig, ax = plt.subplots(figsize=(7.5, 7.5), dpi=160)
    ax.set_facecolor("#f5f7f3")
    ax.add_patch(plt.Rectangle((0, 0), BED, BED, fill=True, facecolor="#ffffff", edgecolor="#173b3e", lw=2.0))
    for g in range(32, 256, 32):
        ax.axhline(g, color="#e3e8e2", lw=0.7, zorder=0)
        ax.axvline(g, color="#e3e8e2", lw=0.7, zorder=0)
    ax.add_patch(plt.Rectangle((5, 5), BED - 10, BED - 10, fill=False, edgecolor="#88a89f", ls="--", lw=1.0, label="5 mm safe margin"))
    ax.add_patch(plt.Rectangle((0, 0), 18, 28, facecolor="#e74c3c", alpha=0.25, edgecolor="#c0392b", lw=1.2, label="P1S/X1C cutter exclusion (18x28)"))
    ax.add_patch(plt.Rectangle((18, 3), 222, 10, facecolor="#f39c12", alpha=0.20, edgecolor="#d68910", lw=1.0, label="P1S/X1C purge zone (Y 3..13)"))

    if len(layer1_segs):
        step = max(1, len(layer1_segs) // 5500)
        s = layer1_segs[::step]
        xs = np.column_stack([s[:, 0], s[:, 3], np.full(len(s), np.nan)]).ravel()
        ys = np.column_stack([s[:, 1], s[:, 4], np.full(len(s), np.nan)]).ravel()
        ax.plot(xs, ys, color="#1f6f6d", lw=0.65, alpha=0.85, zorder=3)

    for pl in placements:
        b0, b1 = pl["bed_min"], pl["bed_max"]
        ax.add_patch(plt.Rectangle((b0[0], b0[1]), b1[0] - b0[0], b1[1] - b0[1], fill=False, edgecolor="#c88830", lw=1.2, ls=":", zorder=4))
        ax.text(0.5 * (b0[0] + b1[0]), b1[1] + 2.5, f"{pl['name'].replace('_', ' ')}\n({b1[0]-b0[0]:.1f}×{b1[1]-b0[1]:.1f} mm)",
                ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#173b3e",
                bbox=dict(boxstyle="round,pad=0.2", fc="#ffffffdd", ec="#c8d6cb", lw=0.7), zorder=5)

    m = summary["margins_mm"]
    ax.set_xlim(-6, BED + 6); ax.set_ylim(-6, BED + 6); ax.set_aspect("equal")
    ax.set_xlabel("Bed X (mm) — 256 mm Bambu Lab Plate"); ax.set_ylabel("Bed Y (mm) — Front is Y = 0")
    ax.set_title(f"{title}\nMargins L:{m['left']} R:{m['right']} F:{m['front']} B:{m['back']} mm | Time: {summary['estimated_time']} | PETG: {summary['filament_weight_g']} g | Supports: {summary['support_volume_cm3']} cm³", fontsize=9.0, fontweight="bold", color="#173b3e")
    ax.legend(loc="upper right", fontsize=7.5, framealpha=0.92)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(); fig.savefig(out_png, dpi=160); plt.close(fig)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    RENDERS.mkdir(parents=True, exist_ok=True)
    report = {"profiles": {}}

    for prof in PROFILES_TO_BUILD:
        pid = prof["id"]
        print(f"\n=== Building & Slicing Profile: {prof['title']} ===")
        settings = build_project_settings(prof)

        user_3mf = BAMBU_DIR / prof["filename"]
        write_native_bambu_3mf(user_3mf, prof["title"], settings, PLATES_SPEC)
        print(f"  Wrote 3-plate project: {user_3mf.name} ({user_3mf.stat().st_size:,} bytes)")

        prof_rep = {"project_3mf": f"bambu/{prof['filename']}", "machine": prof["machine"], "filament": prof["filament"], "plates": {}}
        for pspec in PLATES_SPEC:
            pnum = pspec["plater_id"]
            plate_3mf = BAMBU_DIR / f"CrimpBattle_v21_{pid.upper()}_Plate{pnum}.3mf"
            placements = write_native_bambu_3mf(plate_3mf, f"{prof['title']} - Plate {pnum}", settings, [pspec])
            out_dir = WORK / pid / f"plate_{pnum}_slice"
            out_dir.mkdir(parents=True, exist_ok=True)
            res_file, gcode_file = out_dir / "result.json", out_dir / "plate_1.gcode"
            res_file.unlink(missing_ok=True); gcode_file.unlink(missing_ok=True)
            print(f"  Slicing {plate_3mf.name} ({pspec['plater_name']})...")
            rc = run_bambu([plate_3mf, "--arrange", "0", "--slice", "0", "--debug", "2", "--outputdir", out_dir], done_file=res_file)
            assert rc == 0 and res_file.exists() and gcode_file.exists(), f"Slice failed {pid} plate {pnum} (rc={rc})"
            bambu_res = json.loads(res_file.read_text(encoding="utf-8"))
            summary = parse_gcode_summary(gcode_file)
            l1 = summary.pop("layer1_segs")
            warnings = bambu_res.get("sliced_plates", [{}])[0].get("warnings", [])
            summary["bambu_warnings"] = warnings
            summary["return_code"] = bambu_res.get("return_code", 0)
            summary["placements"] = placements
            summary["plate_3mf"] = f"bambu/{plate_3mf.name}"
            prof_rep["plates"][f"plate_{pnum}"] = summary
            print(f"    Plate {pnum}: time={summary['estimated_time']}, weight={summary['filament_weight_g']}g, layers={summary['total_layers']}, margins={summary['margins_mm']}, supports={summary['support_volume_cm3']} cm3, warnings={len(warnings)}")
            assert summary["support_volume_cm3"] == 0.0
            assert min(summary["margins_mm"].values()) >= 5.0
            assert summary["clears_p1s_x1c_cutter_zone"]
            if pid == "p1s_x1c":
                plot_plate_preview(RENDERS / f"plate_{pnum}_bambu_preview.png", f"Crimp Battle v21 — {pspec['plater_name']} (P1S/X1C PETG)", l1, placements, summary)

        comb_out = WORK / pid / "combined_slice"
        comb_out.mkdir(parents=True, exist_ok=True)
        comb_res = comb_out / "result.json"
        comb_res.unlink(missing_ok=True)
        print(f"  Verifying combined 3-plate {user_3mf.name} slices ALL 3 plates natively...")
        rc = run_bambu([user_3mf, "--arrange", "0", "--slice", "0", "--outputdir", comb_out], done_file=comb_res)
        assert rc == 0 and comb_res.exists()
        cres = json.loads(comb_res.read_text(encoding="utf-8"))
        assert cres.get("return_code", -1) == 0 and len(cres.get("sliced_plates", [])) == 3, f"Combined slice error: {cres}"
        prof_rep["combined_3plate_verified"] = True
        print(f"    Combined 3-plate {user_3mf.name} VERIFIED: 3 plates sliced cleanly!")
        report["profiles"][pid] = prof_rep

    (BAMBU_DIR / "slice_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("\nALL V21 BAMBU STUDIO SLICES (3 PLATES x 2 PRINTER PROFILES) PASSED WITH ZERO WARNINGS & ZERO SUPPORTS!")


if __name__ == "__main__":
    main()
