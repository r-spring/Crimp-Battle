"""A jointed right hand that holds Crimp Battle, checked against the real CAD.

The skin and its 25 joints are the "generic hand" of the WebXR Input Profiles project (right_hand.glb, MIT licence,
see LICENSE.md). A forearm is added behind the wrist. Everything here works in the player's frame, in mm:
x to the player's right, s forward from the wrist edge of the palm block, z up from the table.

How a hand is placed
  The forearm lies on the table and the palm lies against the 45-deg slope of the palm block. Four fingertip pads press
  on the far side of the crimp bar and the thumb pad on the wrist-facing side of the wing. The wrist only comes off the
  table when the fingers could not reach the bar otherwise; the elbow then stays down. Joints stay inside published
  ranges. No skin may enter the frame, sled, grip or key, apart from the 2.5 mm the soft palm flattens (1.2 mm at the pads).
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter

HERE = Path(__file__).resolve().parent
FINGERS = ("index", "middle", "ring", "little")
MODEL_LENGTH = 185.0                      # wrist crease to middle fingertip of the model as delivered
WRIST_SKIN = 19.0                         # wrist joint above the table when the arm lies flat, at that size
PALM_SOFT, PAD_SOFT = 2.5, 1.2            # mm the flesh may flatten

# Pose parameters: (lowest, highest, relaxed, spread). Position in mm, angles in degrees from the flat, relaxed hand.
JOINTS = dict(
    x=(-30, 42, 0, 8), s=(-120, -8, -60, 60), z=(12, 95, WRIST_SKIN, 1.5),
    yaw=(-15, 35, 10, 10), slope=(-4, 18, 0, 1.5),                   # forearm: turned inward, wrist end raised
    extend=(-15, 65, 38, 20), deviate=(-22, 12, -2, 7),             # wrist: bent back, toward the thumb
)
for _f, _spread in zip(FINGERS, (0, 6, 12, 14)):                    # the model's fingers are spread; these angles close them
    JOINTS.update({f"{_f}_side": (-14, 24, _spread, 6), f"{_f}_knuckle": (-15, 85, 32, 30), f"{_f}_middle": (3, 105, 55, 30), f"{_f}_end": (-5, 70, 35, 22)})
JOINTS.update(thumb_flex=(-34, 25, -12, 12), thumb_side=(-25, 25, 0, 10), thumb_roll=(-25, 25, 0, 12), thumb_knuckle=(-15, 50, 8, 14), thumb_end=(-20, 65, 10, 16))
NAMES = list(JOINTS)
AT = {n: i for i, n in enumerate(NAMES)}
LOW, HIGH, RELAXED, SPREAD = (np.array([JOINTS[n][k] for n in NAMES], float) for k in range(4))


# ---------------------------------------------------------------- the model
def read_glb(path: Path):
    """Skin (vertices, triangles, joint weights) and joints (rotations, positions) of a one-mesh glTF binary, metres to mm."""
    raw, off, gltf, blob = path.read_bytes(), 12, None, b""
    while off < len(raw):
        size, kind = struct.unpack("<II", raw[off:off + 8])
        gltf, blob = (json.loads(raw[off + 8:off + 8 + size]), blob) if kind == 0x4E4F534A else (gltf, raw[off + 8:off + 8 + size])
        off += 8 + size

    def read(i):
        a = gltf["accessors"][i]
        kind = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]
        width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        view = gltf["bufferViews"][a["bufferView"]]
        return np.frombuffer(blob, kind, a["count"] * width, view.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], width)

    prim, skin = gltf["meshes"][0]["primitives"][0], gltf["skins"][0]
    V, F = read(prim["attributes"]["POSITION"]) * 1000.0, read(prim["indices"]).reshape(-1, 3).astype(int)
    which, share = read(prim["attributes"]["JOINTS_0"]).astype(int), read(prim["attributes"]["WEIGHTS_0"]).astype(float)
    rest = np.linalg.inv(read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float))
    names = [gltf["nodes"][j]["name"].replace("pinky", "little") for j in skin["joints"]]
    W = np.zeros((len(V), len(names)))
    np.add.at(W, (np.arange(len(V))[:, None], which), share)
    _, first, same = np.unique(np.round(V * 1e3).astype(np.int64), axis=0, return_index=True, return_inverse=True)   # weld texture seams
    V, W, F = V[first].astype(float), W[first], same.reshape(-1)[F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    turn = np.array([[0, 0, 1.0], [0, -1.0, 0], [1.0, 0, 0]])                          # model axes -> right, forward, up
    R = turn @ (rest[:, :3, :3] / np.linalg.norm(rest[:, :3, :3], axis=1)[:, None, :])
    V, T = V @ turn.T, rest[:, :3, 3] * 1000.0 @ turn.T
    wrist = T[names.index("wrist")].copy()
    return V - wrist, F, W, R, T - wrist, names


def add_forearm(V, F, W, wrist, cuff=32.0, length=176.0, step=17.6):
    """Swap the flat cut at the wrist for a forearm whose underside is level with the wrist, so it can lie on the table.

    From `cuff` mm behind the wrist it wears a sleeve; the sleeve's triangles come last."""
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    cut = (V[F].mean(1)[:, 1] < -8.0) & (n[:, 1] < -0.8 * np.linalg.norm(n, axis=1))
    F = F[~cut]
    edges = {(t[i], t[(i + 1) % 3]) for t in F.tolist() for i in range(3)}
    ahead = {a: b for a, b in edges if (b, a) not in edges}
    loop = [min(ahead)]
    while ahead[loop[-1]] != loop[0]:
        loop.append(ahead[loop[-1]])
    P, m = V[loop], len(loop)
    low, mid = -WRIST_SKIN - 0.5, np.array([P[:, 0].mean(), 0.5 * (P[:, 2].min() + P[:, 2].max())])
    turn = np.arctan2((P[:, 2] - mid[1]) / 18.5, (P[:, 0] - mid[0]) / 26.0)
    rings = []

    def oval(y, more=0.0):                                                              # section y mm behind the wrist, flat side down
        g = max(0.0, (y - 20.0) / 190.0) ** 1.1
        wide, tall = 26.4 + 17.0 * g + more, 18.6 + 18.0 * g + 0.5 * more
        return np.stack([mid[0] + wide * np.cos(turn), np.full(m, -y), low + tall + tall * np.sin(turn)], axis=1)

    for u in (0.3, 0.65, 1.0):                                                          # from the slanted end of the hand to the first oval
        section = oval(cuff + 1.0)
        section[:, 1] = (1.0 - u) * P[:, 1] - u * (cuff + 1.0)
        section[:, ::2] += (1.0 - u * u * (3.0 - 2.0 * u)) * (P[:, ::2] - section[:, ::2])
        rings.append(section)
    for y, more in ((cuff, 2.2), (cuff - 1.0, 3.0), (cuff + 4.0, 3.2)):                    # rolled edge of the cuff
        rings.append(oval(y, more))
    for y in np.arange(cuff + 4.0 + step, cuff + length + 1.0, step):
        rings.append(oval(y, 3.2))
    end = oval(cuff + length, 3.2)                                                      # rounded elbow
    middle = np.array([mid[0], 0.0, 0.5 * (end[:, 2].min() + end[:, 2].max())])
    for a in np.radians((22.0, 42.0, 59.0, 74.0)):
        section = middle + (end - middle) * np.cos(a)
        section[:, 1] = -cuff - length - 40.0 * np.sin(a)
        rings.append(section)
    V2 = np.concatenate([V, *rings, [[middle[0], -cuff - length - 40.0, middle[2]]]])
    G, prev = [], loop
    for k in range(len(rings)):
        cur = [len(V) + k * m + i for i in range(m)]
        for i in range(m):
            j = (i + 1) % m
            G += [(prev[j], prev[i], cur[i]), (prev[j], cur[i], cur[j])]
        prev = cur
    G += [(prev[(i + 1) % m], prev[i], len(V2) - 1) for i in range(m)]
    F2, W2 = np.concatenate([F, G]), np.zeros((len(V2), W.shape[1] + 1))
    W2[:len(V), :-1] = W
    W2[len(V):, wrist] = 1.0
    bend = np.clip((18.0 - V2[:, 1]) / 44.0, 0.0, 1.0)                                  # the wrist bends over 44 mm of skin
    bend = bend * bend * (3.0 - 2.0 * bend)
    W2 *= (1.0 - bend)[:, None]
    W2[:, -1] += bend
    keep = np.unique(F2)
    new = np.full(len(V2), -1)
    new[keep] = np.arange(len(keep))
    return V2[keep], new[F2], W2[keep], 2 * m * (len(rings) - 3) + m


def refine_plan(F, straight):
    """Butterfly subdivision of a closed mesh: for every new mid-edge point its 8 source points, and the new triangles.

    Edges between two `straight` points are halved without curving, which keeps the cuff crisp."""
    across = {(t[i], t[(i + 1) % 3]): t[(i + 2) % 3] for t in F.tolist() for i in range(3)}
    src, new, n = [], {}, int(F.max()) + 1
    for (a, b), c in across.items():
        if a < b:
            d = across[b, a]
            src.append((a, b, a, b, a, a, b, b) if straight[a] and straight[b] else (a, b, c, d, across[c, b], across[a, c], across[d, a], across[b, d]))
            new[a, b] = new[b, a] = n + len(src) - 1
    G = []
    for a, b, c in F.tolist():
        x, y, z = new[a, b], new[b, c], new[c, a]
        G += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
    return np.array(src), np.array(G)


BUTTERFLY = np.array([0.5, 0.5, 0.125, 0.125, -0.0625, -0.0625, -0.0625, -0.0625])


def refine(V, src):
    return np.concatenate([V, np.einsum("k,...kc->...c", BUTTERFLY, V[src])])


_V, _F, _W, _R, _T, _BONES = read_glb(HERE / "right_hand.glb")
_V, _F, _W, SLEEVE = add_forearm(_V, _F, _W, _BONES.index("wrist"))                       # the last SLEEVE triangles are the sleeve
assert abs(_W.sum(1) - 1.0).max() < 0.01                                                # every skin point is fully carried by its bones
_SRC, _FINE = refine_plan(_F, (_V[:, 1] < -30.0) & (_V[:, 1] > -40.0))
SLEEVE *= 4                                                                             # each triangle became four, in the same order
_BONE = {n: i for i, n in enumerate(_BONES)}
_CHAINS = [["wrist"] + [f"{f}-finger-{q}" for q in ("metacarpal", "phalanx-proximal", "phalanx-intermediate", "phalanx-distal", "tip")] for f in FINGERS]
_CHAINS.append(["wrist"] + [f"thumb-{q}" for q in ("metacarpal", "phalanx-proximal", "phalanx-distal", "tip")])
_PARENT = {_BONE[b]: _BONE[a] for c in _CHAINS for a, b in zip(c, c[1:])}


# Bones that move as one: forearm, hand, three thumb bones, three bones in each finger
PARTS = [len(_BONES), _BONE["wrist"]] + [_BONE[f"thumb-{q}"] for q in ("metacarpal", "phalanx-proximal", "phalanx-distal")]
PARTS += [_BONE[f"{f}-finger-phalanx-{q}"] for f in FINGERS for q in ("proximal", "intermediate", "distal")]


def with_belly(V, k=1.0):
    """Skin points with the flesh an arm rests on: the forearm grows up to 14 mm thicker below, from 40 to 130 mm behind the wrist.

    Only for drawing, with points below the table pressed flat. The calculation keeps the slim arm of add_forearm."""
    back, half = -V[:, 1] / k, 20.2 + 18.0 * np.maximum(0.0, (-V[:, 1] / k - 20.0) / 190.0) ** 1.1
    grow = np.clip((back - 40.0) / 90.0, 0.0, 1.0)
    out = V.copy()
    out[:, 2] -= 14.0 * k * grow * grow * (3.0 - 2.0 * grow) * np.clip(1.0 - (V[:, 2] / k + WRIST_SKIN + 0.5) / half, 0.0, 1.0)
    return out


def viewer_skin():
    """The model at its own size for drawing: points, triangles (sleeve last) and for each point 4 parts with shares of 255."""
    V, W = with_belly(refine(_V, _SRC)), np.concatenate([_W, 0.5 * (_W[_SRC[:, 0]] + _W[_SRC[:, 1]])])
    part = np.zeros((len(V), len(PARTS)))
    for j in range(W.shape[1]):
        name = _BONES[j] if j < len(_BONES) else ""
        k = PARTS.index(j) if j in PARTS else PARTS.index(_PARENT[j]) if name.endswith("tip") else 1
        part[:, k] += W[:, j]
    top = np.argsort(-part, axis=1)[:, :4]
    share = np.take_along_axis(part, top, 1)
    share = np.round(255.0 * share / share.sum(1, keepdims=True))
    share[:, 0] += 255.0 - share.sum(1)
    return V, _FINE, top, share.astype(int)


def _spin(axis, a):
    c, s, o, z = np.cos(a), np.sin(a), np.ones_like(a), np.zeros_like(a)
    rows = {"x": ((o, z, z), (z, c, -s), (z, s, c)), "y": ((c, z, s), (z, o, z), (-s, z, c)), "z": ((c, -s, z), (s, c, z), (z, z, o))}[axis]
    return np.stack([np.stack(r, -1) for r in rows], -2)


class Hand:
    """The model scaled to a hand length: skin V (mm, wrist joint at the origin), triangles F, joint weights W."""

    def __init__(self, length: float):
        self.length, self.k = length, length / MODEL_LENGTH
        self.V, self.F, self.T, self.R = refine(_V, _SRC) * self.k, _FINE, _T * self.k, _R
        self.W = np.concatenate([_W, 0.5 * (_W[_SRC[:, 0]] + _W[_SRC[:, 1]])])
        self.VH = np.concatenate([self.V, np.ones((len(self.V), 1))], axis=1)
        owner = self.W.argmax(1)
        own = lambda *names: np.isin(owner, [_BONE[n] for n in names])
        self.pad, self.pad_end, self.is_pad = {}, {}, np.zeros(len(self.V), bool)
        for f in (*FINGERS, "thumb"):                                                   # skin point at the middle of each fingertip pad
            stem = "thumb-" if f == "thumb" else f"{f}-finger-"
            j, mine = _BONE[stem + "phalanx-distal"], own(stem + "phalanx-distal", stem + "tip")
            q = (self.V - self.T[j]) @ self.R[j]
            self.pad_end[f] = {"thumb": 11.0, "little": 7.5}.get(f, 9.0) * self.k       # from the end of the finger
            along = -q[:, 2] - (-q[mine, 2]).max() + self.pad_end[f]
            c = np.where(mine & (q[:, 1] < 0) & (abs(q[:, 0]) < 3.5 * self.k))[0]
            self.pad[f] = int(c[np.argmin(abs(along[c]))])
            self.is_pad |= mine & (q[:, 1] < 0) & (abs(along) < 6.0 * self.k)
        self.is_palm = own("wrist", "thumb-metacarpal", "thumb-phalanx-proximal", *(f"{f}-finger-metacarpal" for f in FINGERS)) & (self.V[:, 1] > 2.0 * self.k)
        self.is_thumb = own("thumb-phalanx-proximal", "thumb-phalanx-distal", "thumb-tip")
        arm, bare = self.V[:, 1] < -20.0 * self.k, np.arange(len(self.V)) < len(_V)
        ends = own(*(f"{f}-finger-{q}" for f in FINGERS for q in ("phalanx-intermediate", "phalanx-distal", "tip")))
        self.may_touch = np.where(arm & bare | ~arm & ((self.V[:, 2] < 6.0 * self.k) | ends | self.is_thumb))[0]    # not the backs of hand and fingers
        self.under_wrist = abs(self.V[:, 1] + 16.0 * self.k) < 8.0

    def bones(self, P):
        """Rotation and position of every joint (last one: the forearm) for a batch of poses."""
        r, B = np.radians(P), len(P)
        G, t = np.zeros((B, len(_BONES) + 1, 3, 3)), np.zeros((B, len(_BONES) + 1, 3))
        arm = _spin("z", r[:, AT["yaw"]]) @ _spin("x", r[:, AT["slope"]])
        G[:, -1], t[:, -1] = arm, P[:, :3]
        G[:, _BONE["wrist"]], t[:, _BONE["wrist"]] = arm @ _spin("z", r[:, AT["deviate"]]) @ _spin("x", r[:, AT["extend"]]) @ _R[_BONE["wrist"]], P[:, :3]
        a = lambda n: r[:, AT[n]]
        bend = {_BONE["thumb-metacarpal"]: _spin("y", a("thumb_side")) @ _spin("x", -a("thumb_flex")) @ _spin("z", a("thumb_roll")),
                _BONE["thumb-phalanx-proximal"]: _spin("x", -a("thumb_knuckle")), _BONE["thumb-phalanx-distal"]: _spin("x", -a("thumb_end"))}
        for f in FINGERS:
            bend[_BONE[f"{f}-finger-phalanx-proximal"]] = _spin("y", a(f"{f}_side")) @ _spin("x", -a(f"{f}_knuckle"))
            bend[_BONE[f"{f}-finger-phalanx-intermediate"]] = _spin("x", -a(f"{f}_middle"))
            bend[_BONE[f"{f}-finger-phalanx-distal"]] = _spin("x", -a(f"{f}_end"))
        for j, p in _PARENT.items():
            G[:, j] = G[:, p] @ (_R[p].T @ _R[j])
            t[:, j] = t[:, p] + G[:, p] @ (_R[p].T @ (self.T[j] - self.T[p]))
            if j in bend:
                G[:, j] = G[:, j] @ bend[j]
        return G, t

    def viewer_bones(self, P):
        """What a drawing program needs: one 3x4 matrix per moving part, from the model's own size to the pose."""
        M = self.moves(P)[0][:, PARTS].copy()
        M[..., :3] *= self.k
        return M

    def moves(self, P):
        """3x4 matrix of every joint, from the relaxed skin to the pose, plus the joints themselves."""
        G, t = self.bones(np.atleast_2d(P))
        A = G.copy()
        A[:, :-1] = G[:, :-1] @ _R.transpose(0, 2, 1)[None]
        return np.concatenate([A, (t - np.einsum("bjik,jk->bji", A, np.concatenate([self.T, np.zeros((1, 3))])))[..., None]], -1), G, t

    def skin(self, P, only=None):
        """Skin points for a batch of poses (linear blend skinning), plus the joints."""
        move, G, t = self.moves(P)
        W, VH = (self.W, self.VH) if only is None else (self.W[only], self.VH[only])
        Q = (W @ move.transpose(1, 0, 2, 3).reshape(move.shape[1], -1)).reshape(len(W), len(G), 3, 4)
        return np.einsum("nbik,nk->bni", Q, VH), G, t


# ---------------------------------------------------------------- distance to the plastic
class DistanceMap:
    """Signed distance to a CAD solid, measured on 0.5 mm slices and kept on a grid of `cell` mm."""

    def __init__(self, solid, low, high, cell=1.0, on_table=False):
        h = 0.5
        nx, ns = (int(round((high[k] - low[k]) / h)) + 1 for k in (0, 1))
        layers = []
        for z in np.arange(low[2], high[2] + 1e-6, h):
            mask = np.zeros((ns, nx), bool)
            for q in solid.slice(float(max(z, 0.05) if on_table else z) + 1e-4).to_polygons():       # the part stands on the table: solid below it
                im = Image.new("1", (nx, ns))
                ImageDraw.Draw(im).polygon([((x - low[0]) / h, (s - low[1]) / h) for x, s in q], fill=1, outline=0)
                mask ^= np.asarray(im)
            layers.append(mask)
        solid_here = np.stack(layers, -1).transpose(1, 0, 2)
        d = distance_transform_edt(~solid_here, sampling=h) - distance_transform_edt(solid_here, sampling=h)
        n = int(round(cell / h))
        self.low, self.cell, self.d = np.array(low, float), cell, gaussian_filter(d - np.where(d > 0, h / 2, -h / 2), 0.5)[::n, ::n, ::n].astype(np.float32)

    def __call__(self, p):
        top = np.array(self.d.shape) - 1
        q = (p - self.low) / self.cell
        c = np.clip(q, 0, top - 1e-3)
        i = c.astype(np.int32)
        fx, fy, fz = np.moveaxis(c - i, -1, 0)
        Y, X = self.d.shape[2], self.d.shape[1] * self.d.shape[2]
        b, v = i[..., 0] * X + i[..., 1] * Y + i[..., 2], self.d.reshape(-1)
        line = lambda o: v[b + o] * (1 - fz) + v[b + o + 1] * fz
        near = (line(0) * (1 - fy) + line(Y) * fy) * (1 - fx) + (line(X) * (1 - fy) + line(X + Y) * fy) * fx
        return near + self.cell * np.linalg.norm(q - c, axis=-1)


class Table:
    """One player's end of the game as distance maps: the frame, and everything that moves with the bar.

    The second map holds the grip and the sled with the lock key in all four positions at once, so a pose found with it
    suits every setting."""

    def __init__(self):
        import build
        P = self.P = build.P
        rear = P["palm_rear_y_mm"]
        mine = lambda m: m.rotate([0.0, 0.0, 180.0]).translate([0.0, rear, 0.0])        # player B's end, seen by that player
        a, b = build.build_frame_halves()
        self.frame = DistanceMap(mine(a + b), (-124, -14, -4), (124, 160, 46), on_table=True)
        grip, key, sled = build.build_grip(), build.build_lock_key(), build.build_sled()
        parts = None
        for r in P["reach_mm"]:
            m = build.pose_grip_for_reach(grip, int(r), +1) + build.pose_key_for_reach(key, int(r), +1) + sled
            m = mine(m).translate([0.0, -float(r), 0.0])                                 # pulling face of the bar at s = 0
            parts = m if parts is None else parts + m
        self.sled, self.deck = DistanceMap(parts, (-50, -44, 4), (50, 64, 44), cell=0.5), P["grip_deck_top_z_mm"]
        self.bar_half = P["crimp_width_mm"] / 2.0
        line = np.array(build.thumb_wall_line())
        half = P["thumb_wall_thickness_mm"] / 2.0
        self.wing = lambda x: np.interp(np.abs(x), line[:, 0], rear - line[:, 1]) - half        # how far forward the thumb's side of the wing wall is
        self.wing_end = line[-1, 0] - 6.5                                               # the whole pad (13 mm wide) still on the straight part of the wall

    def __call__(self, p, bar):
        """Distance from points to the plastic, with the bar's pulling face `bar` mm from the rear edge."""
        return np.minimum(self.frame(p), self.sled(p - np.array([0.0, bar, 0.0])))


# ---------------------------------------------------------------- placing a hand
def easing(x, a):
    """Counts like x at first and like its square root past a: a wish that can be given up when it cannot be met."""
    return np.sign(x) * a * np.sqrt(2.0 * (np.sqrt(1.0 + (x / a) ** 2) - 1.0))


class Holder:
    """Finds how one hand holds the bar."""

    def __init__(self, length: float, table: Table):
        h = self.hand = Hand(length)
        self.table, self.relaxed = table, RELAXED.copy()
        self.relaxed[AT["z"]] = self.flat = WRIST_SKIN * h.k
        self.elbow = 1.35 * length                                                     # wrist to elbow, when the arm slopes up from the elbow
        self.near = h.may_touch
        where = np.full(len(h.V), -1)
        where[self.near] = np.arange(len(self.near))
        self.pads, self.thumb_pad = where[[h.pad[f] for f in FINGERS]], where[h.pad["thumb"]]
        self.palm, self.thumb = h.is_palm[self.near], h.is_thumb[self.near]
        self.soft = np.where(h.is_palm, PALM_SOFT, np.where(h.is_pad, PAD_SOFT, 0.4))[self.near]
        self.tip_end = np.array([h.pad_end[f] for f in FINGERS])
        self.pad_gap = np.array([16.0, 15.7, 14.0]) * h.k + 0.6                        # fingers side by side
        self.joint_gap = np.array([17.3, 16.8, 15.3]) * h.k
        self.pad_half = 6.5 * h.k                                                      # half the width of a pressed fingertip
        self.middle, self.end = ([_BONE[f"{f}-finger-phalanx-{q}"] for f in FINGERS] for q in ("intermediate", "distal"))

    def close(self, p, bar, within=9.0):
        """Skin that a small move could bring into contact (and the pads); the rest cannot change the outcome."""
        X = self.hand.skin(p[None], self.near)[0][0]
        use = np.minimum(self.table(X, bar), X[:, 2]) < within
        use[self.pads] = use[self.thumb_pad] = True
        return np.where(use)[0]

    def misses(self, P, bar, firm=1.0, with_thumb=True, only=None):
        """Everything that is not as it should be, as one row of numbers per pose; the sum of squares is what gets minimised."""
        only = np.arange(len(self.near)) if only is None else only
        soft, palm, thumb = self.soft[only], self.palm[only], self.thumb[only]
        fingertips, thumb_pad = np.searchsorted(only, self.pads), np.searchsorted(only, self.thumb_pad)
        X, G, t = self.hand.skin(P, self.near[only])
        B, out = len(X), []
        add = lambda a: out.append(a.reshape(B, -1))
        frame = self.table.frame(X)
        d, z = np.minimum(frame, self.table.sled(X - np.array([0.0, bar, 0.0]))), X[..., 2]
        if not with_thumb:
            d, z = np.where(thumb, 9.0, d), np.where(thumb, 9.0, z)
        add(firm * np.maximum(0, -d - soft) / 0.25)                               # skin inside the plastic
        add(firm * np.maximum(0, -d - 0.2) / 3.0)
        add(firm * np.maximum(0, -z - 0.5) / 0.4)                                      # or inside the table
        pads = X[:, fingertips]
        u = -G[:, self.end][..., 2]
        down = np.degrees(np.arctan2(-u[..., 2], u[..., 1]))                           # how steeply the end segments hang down
        add((pads[..., 1] - (bar - 0.8)) / 0.35)                                       # four pads on the pulling face, fingertips just above the deck
        add((pads[..., 2] - self.table.deck - 0.6 - self.tip_end * np.sin(np.radians(np.clip(down, 0.0, 90.0)))) / 1.6)
        add((np.diff(pads[..., 0], axis=1) - self.pad_gap) / 0.7)
        add(pads[..., 0].mean(1) / 6.0)                                                # centred if possible, all four fingers on the bar in any case
        add(np.maximum(0, abs(pads[..., 0]) - self.table.bar_half + self.pad_half) / 0.7)
        add(np.minimum(0, np.diff(t[:, self.middle, 0], axis=1) - self.joint_gap) / 0.7)
        add((down - 88.0) / 28.0)
        add(easing(np.minimum(0, down - 65.0) / 0.7, 4.0))                             # flatter than 63 deg they slide off (friction 0.5)
        add((1.0 - 1.5 * np.log(np.maximum(np.exp(-frame[:, palm] / 1.5).sum(1), 1e-9) / 12.0)) / 0.5)      # palm against the block
        if with_thumb:
            q, back = X[:, thumb_pad], G[:, _BONE["thumb-phalanx-distal"]][:, 1, 1]
            gap = np.clip(frame[:, thumb_pad] + 0.6, -9.0, 30.0) / 0.35
            add(gap / np.sqrt(1.0 + (gap / 20.0) ** 2))                                # thumb pad on the wing; it may let go when dragged far out
            add((q[:, 2] - 7.5) / 3.0)
            add(np.maximum(0, q[:, 1] - self.table.wing(q[:, 0]) - 1.5))               # on the player's side of it
            add(np.maximum(0, -q[:, 0] - self.table.wing_end) / 2.0 + np.minimum(0, -q[:, 0] - 66.0) / 3.0)      # anywhere along the wing
            add(np.maximum(0, back + 0.92) / 0.12)
        off = (P - self.relaxed) / SPREAD
        lift = np.clip((P[:, AT["z"]] - self.flat) / self.elbow, 0.0, 0.5)
        off[:, AT["slope"]] = (P[:, AT["slope"]] - np.degrees(np.arcsin(lift))) / SPREAD[AT["slope"]]
        off[:, AT["z"]] = easing(off[:, AT["z"]], 4.5)
        add(off)
        for q in ("knuckle", "middle", "end"):                                         # neighbouring fingers bend alike
            add(np.diff(P[:, [AT[f"{f}_{q}"] for f in FINGERS]], axis=1) / 22.0)
        return np.concatenate(out, axis=1)

    def settle(self, p, bar, rounds=60, tol=1e-3, free=None, **kw):
        """Levenberg-Marquardt inside the joint limits."""
        n, damp = len(p), 1e-2
        free = np.ones(n, bool) if free is None else free
        p = np.clip(p, LOW, HIGH)
        cost = (self.misses(p[None], bar, **kw)[0] ** 2).sum()
        for _ in range(rounds):
            eps = np.where(p + 0.05 > HIGH, -0.05, 0.05)
            r = self.misses(np.concatenate([p[None], p[None] + np.diag(eps)]), bar, only=None if kw else self.close(p, bar), **kw)
            r = r[:, np.any(r != 0, axis=0)]
            J = (r[1:] - r[0]) / eps[:, None]
            A, g = J @ J.T, J @ r[0]
            use = free & ~(((p <= LOW) & (g > 0)) | ((p >= HIGH) & (g < 0)))
            for _ in range(9):
                step, M = np.zeros(n), A[np.ix_(use, use)]
                step[use] = -np.linalg.solve(M + damp * np.diag(np.diag(M) + 1e-6), g[use])
                q = np.clip(p + step, LOW, HIGH)
                new = (self.misses(q[None], bar, **kw)[0] ** 2).sum()
                if new < cost:
                    break
                damp *= 6.0
            else:
                return p, cost
            p, damp, gain, cost = q, max(damp / 4.0, 1e-6), cost - new, new
            if gain < tol * cost:
                break
        return p, cost

    def first(self, bar):
        """A pose from scratch: fingers and palm first, then the thumb from several sides, then everything together."""
        t = np.array([n.startswith("thumb") for n in NAMES])
        p = self.relaxed.copy()
        p[AT["s"]] = -75.0 * self.hand.k
        for firm in (0.03, 0.15, 0.5, 1.0):
            p, _ = self.settle(p, bar, 25, 3e-3, ~t, firm=firm, with_thumb=False)
        tries = []
        for flex in (-30, -12, 5):
            for side in (-15, 5, 20):
                q = p.copy()
                q[AT["thumb_flex"]], q[AT["thumb_side"]] = flex, side
                q, _ = self.settle(q, bar, 8, 1e-2, t, firm=0.2)
                tries.append(self.settle(q, bar, 12, 1e-2, t))
        return self.settle(min(tries, key=lambda a: a[1])[0], bar)[0]

    def adopt(self, p, k, bar):
        """The pose of a hand of another size (scale k) taken over by this one."""
        p = p.copy()
        p[:3] *= self.hand.k / k
        return self.settle(p, bar)

    def follow(self, p, was, bar, step=4.0):
        """The pose after the bar has moved: the hand goes along in small steps, so the fingertips stay on the pulling side."""
        n = max(1, math.ceil(abs(bar - was) / step))
        for k in range(1, n + 1):
            p = p.copy()
            p[AT["s"]] += (bar - was) / n
            p, _ = self.settle(p, was + (bar - was) * k / n, 60 if k == n else 6, 1e-3 if k == n else 2e-2)
        return p

    def track(self, p, k, bars):
        """Poses for a rising list of bar distances, starting from pose p at bars[k], so the hand moves smoothly."""
        poses = {k: p}
        for i in (*range(k + 1, len(bars)), *range(k - 1, -1, -1)):
            j = i - 1 if i > k else i + 1
            poses[i] = self.follow(poses[j], bars[j], bars[i])
        return np.array([poses[i] for i in range(len(bars))])

    def report(self, p, bar) -> dict:
        """How good a pose is, in mm and degrees."""
        h = self.hand
        X, G, _ = h.skin(p[None])
        X = X[0]
        d, pads = self.table(X, bar), X[[h.pad[f] for f in FINGERS]]
        u = -G[0, self.end][:, :, 2]
        down = np.degrees(np.arctan2(-u[:, 2], u[:, 1]))
        soft = np.where(h.is_palm, PALM_SOFT, np.where(h.is_pad, PAD_SOFT, 0.4))
        off, sink = float(abs(pads[:, 1] - (bar - 0.8)).max()), float(np.maximum(0, -d - soft).max())
        low = max(30.0 - pads[:, 2].min(), pads[:, 2].max() - 38.0)
        crowd = float(max((self.pad_gap - np.diff(pads[:, 0])).max(), abs(pads[:, 0]).max() + self.pad_half - self.table.bar_half))
        thumb = float(self.table.frame(X[[h.pad["thumb"]]])[0])
        return dict(holds=bool(off < 1.2 and sink < 1.0 and down.min() > 63.0 and low < 0.8 and crowd < 1.2), thumb=bool(thumb < 1.0),
                    lift=max(0.0, float(X[h.under_wrist, 2].min())), pad_off=off, sink=sink, deepest=float(-d.min()), fingertip_deg=float(down.min()),
                    thumb_gap=thumb, palm_gap=float(self.table.frame(X[h.is_palm]).min()))
