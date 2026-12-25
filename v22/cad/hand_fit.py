"""Which hands fit which setting, with the forearm on the table? Runs the jointed hand of hand_model on the real CAD.

For hands of 5 1/2 to 8 1/2 inches it finds how the hand holds the bar at every distance the game can reach: from 48 mm
(size S pulled in to the win stop) to 132 mm (size XL dragged out). Forearm on the table, palm on the 45-deg block,
four fingertips on the pulling face of the bar, thumb pad on the wrist side of the wing. The wrist only leaves the table
when the fingers cannot reach the bar otherwise, so the height of the wrist says how well a setting suits a hand.

Writes hand_fit.json (the numbers) and hand_poses.json (the posed hands, for the viewer and the figures).

Hand length = wrist crease to middle fingertip, hand flat. Reach = rear edge of the palm block to the pulling face of the bar.
Joint limits are kept inside published active ranges. A fingertip must hang at least 63 deg below horizontal to grip dry
printed plastic (friction 0.5). This is a calculation, not a test with real people.
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                                      # one hand per process instead

import base64
import json
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

import hand_model as hm
from build import P, finger_gap_at_win

ROOT = Path(__file__).resolve().parents[1]
INCHES = np.arange(5.5, 8.51, 0.25)
BARS = np.arange(48.0, 132.1, 3.0)                                                       # smallest win position to largest loss position
STROKE, REACHES = P["win_travel_mm"], sorted(P["reach_mm"])
SIZE = {r: P["size_by_reach"][str(int(r))] for r in REACHES}
LOW_WRIST = 8.0                                                                         # mm above the table that still count as "arm on the table"
TABLE = None


def start_bar(length: float) -> int:
    """Where along the bar positions a hand of this length is most at ease; its first pose is found there."""
    return int(np.argmin(abs(BARS - max(BARS[0], 0.31 * length))))


def follow_bar(job):
    length, pose = job
    h = hm.Holder(length, TABLE)
    poses = h.track(pose, start_bar(length), BARS)
    return poses, [h.report(p, b) for p, b in zip(poses, BARS)]


def compare(job):
    """Lets every pose of one hand also try how the next smaller and larger hand hold the bar, and keeps the better grip."""
    length, own, others = job
    h, out = hm.Holder(length, TABLE), []
    for k, bar in enumerate(BARS):
        tries = [h.settle(own[k], bar, 20)] + [h.adopt(poses[k], other / hm.MODEL_LENGTH, bar) for other, poses in others]
        out.append(min(tries, key=lambda a: a[1])[0])
    return np.array(out), [h.report(p, b) for p, b in zip(out, BARS)]


def solve():
    """Poses[hand][bar] and how good each one is. Neighbouring hands start from each other's pose, so they all hold the game the same way."""
    global TABLE
    TABLE = hm.Table()
    lengths = INCHES * 25.4
    mid = len(lengths) // 2
    h = hm.Holder(lengths[mid], TABLE)
    first = {mid: (h.first(BARS[start_bar(lengths[mid])]), h.hand.k)}
    for i in (*range(mid + 1, len(lengths)), *range(mid - 1, -1, -1)):
        near = first[i - 1 if i > mid else i + 1]
        h = hm.Holder(lengths[i], TABLE)
        first[i] = (h.adopt(*near, BARS[start_bar(lengths[i])])[0], h.hand.k)
    with ProcessPoolExecutor(4, mp_context=get_context("fork")) as ex:
        done = list(ex.map(follow_bar, [(lengths[i], first[i][0]) for i in range(len(lengths))]))
    with ProcessPoolExecutor(4, mp_context=get_context("fork")) as ex:
        done = list(ex.map(compare, [(lengths[i], done[i][0], [(lengths[j], done[j][0]) for j in (i - 1, i + 1) if 0 <= j < len(lengths)]) for i in range(len(lengths))]))
    return np.array([d[0] for d in done]), [d[1] for d in done]


def judge(length: float, reports: list) -> dict:
    """What one hand can do at each setting."""
    at = lambda key, bar: float(np.interp(bar, BARS, [r[key] for r in reports]))
    row = dict(hand_length_in=round(length / 25.4, 2), hand_length_mm=round(length))
    for r in REACHES:
        inside = [q for q, b in zip(reports, BARS) if r - STROKE - 0.1 <= b <= r + STROKE + 0.1]
        lost = [b for q, b in zip(reports, BARS) if b >= r and not q["holds"]]
        row[SIZE[r]] = dict(wrist_above_table_mm=dict(win=round(at("lift", r - STROKE), 1), start=round(at("lift", r), 1), loss=round(at("lift", r + STROKE), 1)),
                            holds_whole_stroke=all(q["holds"] for q in inside), loses_bar_after_mm=round(min(lost) - 3.0 - r) if lost and min(lost) <= r + STROKE + 0.1 else None,
                            thumb_on_wing_whole_stroke=all(q["thumb"] for q in inside), palm_flattens_mm=round(max(q["deepest"] for q in inside), 1))
    low = [r for r in REACHES if row[SIZE[r]]["wrist_above_table_mm"]["start"] <= LOW_WRIST]
    row["best"] = SIZE[max(low) if low else REACHES[0]]
    return row


def flat_outline() -> np.ndarray:
    """Outline of the hand laid flat, palm toward the reader: wrist crease at y = 0, tip of the middle finger at y = 1, thumb to the right."""
    V, F = hm.viewer_skin()[:2]
    q = np.stack([-V[:, 0], V[:, 1] - V[:, 1].max() + hm.MODEL_LENGTH], axis=1)[F[:len(F) - hm.SLEEVE]] / hm.MODEL_LENGTH
    u, v = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
    shape = unary_union([Polygon(t) for t in q[abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) > 1e-9]]).buffer(0.002).buffer(-0.002)
    return np.asarray(shape.exterior.simplify(0.0012).coords)


def pack(a, kind) -> str:
    return base64.b64encode(np.asarray(a).astype(kind).tobytes()).decode("ascii")


def viewer_payload(poses, reports, rows) -> dict:
    """The hand as points, triangles and moving parts. Matrices: rotation x 16384, shift x 64 per mm; points x 100 per mm."""
    V, F, part, share = hm.viewer_skin()
    bones = np.stack([hm.Hand(i * 25.4).viewer_bones(p) for i, p in zip(INCHES, poses)])
    bones[..., :3] *= 16384.0
    bones[..., 3] *= 64.0
    assert abs(bones).max() < 32767 and abs(V).max() < 327.0
    line = 100.0 * flat_outline()
    return dict(outline="M" + "L".join(f"{x:.1f} {-y:.1f}" for x, y in line) + "Z", inches=INCHES.tolist(), bars_mm=BARS.tolist(), best=[r["best"] for r in rows],
                wrist_mm=[[round(q["lift"], 1) for q in r] for r in reports], holds=["".join("01"[q["holds"]] for q in r) for r in reports],
                points=pack(np.round(V * 100.0), "<i2"), triangles=pack(F, "<u2"), sleeve_triangles=hm.SLEEVE,
                part=pack(part, "u1"), share=pack(share, "u1"), parts=len(hm.PARTS), bones=pack(np.round(bones), "<i2"),
                licence="Hand model: generic-hand, WebXR Input Profiles, Copyright (c) 2019 Amazon, MIT License")


def main():
    poses, reports = solve()
    rows = [judge(i * 25.4, r) for i, r in zip(INCHES, reports)]
    print("Height of the wrist above the table (mm) at the win / start / loss of each setting. Reach " + ", ".join(f"{SIZE[r]} {r:.0f}" for r in REACHES) + " mm.")
    print("hand length      " + "".join(f"{SIZE[r]:^18s}" for r in REACHES) + "best")
    for r in rows:
        w = [r[SIZE[q]] for q in REACHES]
        cells = "".join(f"{c['wrist_above_table_mm']['win']:4.0f}{c['wrist_above_table_mm']['start']:4.0f}{c['wrist_above_table_mm']['loss']:4.0f} {'' if c['holds_whole_stroke'] else 'lost':5s}" for c in w)
        print(f"{r['hand_length_in']:5.2f} in {r['hand_length_mm']:4d} mm {cells} {r['best']}")
    gaps = {SIZE[r]: round(finger_gap_at_win(hp), 1) for r, hp in zip(P["reach_mm"], P["hold_positions_mm"])}
    print("Space between bar and palm block at the win:", gaps)
    every = [q for r in reports for q in r]
    print(f"Thumb pad on its wing in {sum(q['thumb'] for q in every)} of {len(every)} poses. Deepest the soft palm flattens: "
          f"{max(q['deepest'] for r in reports for q in r if q['holds']):.1f} mm while it holds, {max(q['deepest'] for q in every):.1f} mm at worst.")
    grown = [r for r in rows if r["hand_length_mm"] >= 152]
    assert all(q["thumb"] for q in every), "a thumb leaves its wing"
    assert all(r[r["best"]]["holds_whole_stroke"] for r in grown), "a hand loses the bar at its own setting"
    assert all(r[r["best"]]["palm_flattens_mm"] <= 3.0 for r in grown), "a hand sinks into the plastic"
    note = "Forearm on the table, palm on the block. Wrist height is the gap under the wrist. Calculated, not tried with real hands."
    (ROOT / "hand_fit.json").write_text(json.dumps(dict(note=note, reach_mm={SIZE[r]: r for r in REACHES}, stroke_each_way_mm=STROKE, bar_to_palm_block_at_win_mm=gaps, hands=rows), indent=1), encoding="utf-8")
    data = viewer_payload(poses, reports, rows)
    data["angles"] = np.round(poses, 2).tolist()
    out = ROOT / "hand_poses.json"
    out.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote hand_fit.json and {out.name} ({out.stat().st_size / 1000:.0f} kB)")


if __name__ == "__main__":
    main()
