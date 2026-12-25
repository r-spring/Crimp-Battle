"""Build standalone offline interactive 3D HTML artifact (v22/index.html)."""
from __future__ import annotations

import base64
import json
from pathlib import Path
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent


def mesh_to_b64(stl_path: Path) -> str:
    mesh = trimesh.load_mesh(stl_path, process=False)
    pos = np.asarray(mesh.triangles, dtype="<f4").reshape(-1, 3)
    norm = np.repeat(np.asarray(mesh.face_normals, dtype="<f4"), 3, axis=0)
    return base64.b64encode(np.concatenate([pos, norm], axis=1).astype("<f4").tobytes()).decode("ascii")


def main():
    model = json.loads((ROOT / "model.json").read_text(encoding="utf-8"))
    slice_report = json.loads((ROOT / "bambu" / "slice_report.json").read_text(encoding="utf-8"))
    template = (ROOT / "viewer_template.html").read_text(encoding="utf-8")

    parts_out = []
    for p in model["parts"]:
        entry = dict(p)
        entry["asm_geom_b64"] = mesh_to_b64(ROOT / p["assembly_stl"])
        entry["prt_geom_b64"] = mesh_to_b64(ROOT / p["print_stl"])
        entry["print_stl_b64"] = base64.b64encode((ROOT / p["print_stl"]).read_bytes()).decode("ascii")
        parts_out.append(entry)

    hardware_out = []
    for h in model["hardware"]:
        entry = dict(h)
        entry["asm_geom_b64"] = mesh_to_b64(ROOT / h["assembly_stl"])
        hardware_out.append(entry)

    bambu_downloads = []
    for fn, label, meta, feat in [
        ("CrimpBattle_v22_Bolt_Bambu_P1S_X1C_PETG.3mf", "Bambu Studio 3-Plate Project (P1S / X1C PETG)", "3 Plates · 256mm · 0 Supports", True),
        ("CrimpBattle_v22_Bolt_Bambu_A1_PETG.3mf", "Bambu Studio 3-Plate Project (A1 PETG)", "3 Plates · 256mm · 0 Supports", True),
        ("CrimpBattle_v22_Bolt_P1S_X1C_SeamTestCoupon.3mf", "P1S / X1C — Seam Test Coupon (print first)", "101×37×20 mm · ~35 g", False),
        ("CrimpBattle_v22_Bolt_A1_SeamTestCoupon.3mf", "A1 — Seam Test Coupon (print first)", "101×37×20 mm · ~35 g", False),
        ("CrimpBattle_v22_Bolt_P1S_X1C_Plate1.3mf", "P1S / X1C — Plate 1 (Frame Half, print twice)", "234×161×40 mm", False),
        ("CrimpBattle_v22_Bolt_P1S_X1C_Plate3.3mf", "P1S / X1C — Plate 3 (Sled, Grips, Keys)", "5 Parts", False),
        ("CrimpBattle_v22_Bolt_A1_Plate1.3mf", "A1 — Plate 1 (Frame Half, print twice)", "234×161×40 mm", False),
        ("CrimpBattle_v22_Bolt_A1_Plate3.3mf", "A1 — Plate 3 (Sled, Grips, Keys)", "5 Parts", False),
    ]:
        fp = ROOT / "bambu" / fn
        if fp.exists():
            bambu_downloads.append(dict(filename=fn, label=label, meta=meta, featured=feat, b64=base64.b64encode(fp.read_bytes()).decode("ascii")))

    plate_placements = {
        "1": [{"name": "frame_half_a", "cx": 128.0, "cy": 128.0, "rot_deg": 0.0}],
        "2": [{"name": "frame_half_b", "cx": 128.0, "cy": 128.0, "rot_deg": 0.0}],
        "3": [
            {"name": "monolithic_sled", "cx": 80.0, "cy": 192.0, "rot_deg": 90.0},
            {"name": "captive_grip_a", "cx": 196.0, "cy": 194.0, "rot_deg": 0.0},
            {"name": "captive_grip_b", "cx": 76.0, "cy": 86.0, "rot_deg": 0.0},
            {"name": "reach_lock_key_a", "cx": 186.0, "cy": 104.0, "rot_deg": 0.0},
            {"name": "reach_lock_key_b", "cx": 186.0, "cy": 68.0, "rot_deg": 0.0},
        ],
    }

    payload = dict(
        version=model["version"], title=model["title"], parameters=model["parameters"],
        reach_key_spec=model["reach_key_spec"], win_travel_by_reach_mm=model["win_travel_by_reach_mm"],
        slice_report=slice_report, plate_placements=plate_placements, bambu_downloads=bambu_downloads, parts=parts_out, hardware=hardware_out,
        bill_of_hardware=model["bill_of_hardware"],
        hands={k: v for k, v in json.loads((ROOT / "hand_poses.json").read_text(encoding="utf-8")).items() if k != "angles"},
        strength=json.loads((ROOT / "strength.json").read_text(encoding="utf-8")),
    )
    encoded = json.dumps(payload, separators=(",", ":"), ensure_ascii=True).replace("</", "<\\/")
    out = ROOT / "index.html"
    out.write_text(template.replace("__V22_PAYLOAD__", encoded), encoding="utf-8")
    print(f"Built standalone interactive 3D artifact: {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
