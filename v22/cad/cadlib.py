"""Shared CSG helpers for Crimp Battle v04 (manifold3d exact booleans, trimesh export). Units: mm.

Device frame used by every v04 script:
  X  across the device; player A's right hand side is +X
  Y  the pull axis; player A sits at -Y, player B at +Y
  Z  up; the table top is z = 0
"""
import json
import math
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

SEG = 64


def set_segments(n):
    global SEG
    SEG = int(n)


# ------------------------------------------------------------------ 2D profiles
def poly(points):
    """CrossSection from (x, y) points in either winding (normalised to CCW)."""
    p = np.asarray(points, dtype=float)
    area = 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))
    if area < 0:
        p = p[::-1]
    return CrossSection([p])


def rrect_pts(w, l, r, n=16, cx=0.0, cy=0.0):
    """Rounded rectangle outline, w along the first axis, l along the second."""
    r = max(0.0, min(r, w / 2 - 1e-6, l / 2 - 1e-6))
    if r <= 0:
        return [(cx - w / 2, cy - l / 2), (cx + w / 2, cy - l / 2), (cx + w / 2, cy + l / 2), (cx - w / 2, cy + l / 2)]
    pts = []
    for ccx, ccy, a0 in ((w / 2 - r, l / 2 - r, 0), (-w / 2 + r, l / 2 - r, 90), (-w / 2 + r, -l / 2 + r, 180), (w / 2 - r, -l / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((cx + ccx + r * math.cos(a), cy + ccy + r * math.sin(a)))
    return pts


def rrect(w, l, r, n=16, cx=0.0, cy=0.0):
    return poly(rrect_pts(w, l, r, n, cx, cy))


def fillet_pts(points, radii, n=10, max_share=0.49):
    """Closed polygon with a fillet radius per vertex (0 = sharp corner).

    Radii that would overlap a neighbouring fillet are reduced so each fillet uses at most
    max_share (49 percent) of either adjacent edge.
    """
    P = [np.asarray(p, dtype=float) for p in points]
    k = len(P)
    if np.isscalar(radii):
        radii = [float(radii)] * k
    out = []
    for i in range(k):
        p0, p1, p2 = P[i - 1], P[i], P[(i + 1) % k]
        r = float(radii[i])
        if r <= 0:
            out.append((float(p1[0]), float(p1[1])))
            continue
        ea, eb = p0 - p1, p2 - p1
        la, lb = float(np.linalg.norm(ea)), float(np.linalg.norm(eb))
        a, b = ea / la, eb / lb
        half = math.acos(float(np.clip(np.dot(a, b), -1.0, 1.0))) / 2.0
        if half < 1e-6 or abs(half - math.pi / 2) < 1e-9:
            out.append((float(p1[0]), float(p1[1])))
            continue
        t = r / math.tan(half)
        tmax = max_share * min(la, lb)
        if t > tmax:
            t = tmax
            r = t * math.tan(half)
        t1, t2 = p1 + a * t, p1 + b * t
        bis = (a + b) / np.linalg.norm(a + b)
        c = p1 + bis * (r / math.sin(half))
        a1 = math.atan2(t1[1] - c[1], t1[0] - c[0])
        a2 = math.atan2(t2[1] - c[1], t2[0] - c[0])
        d = a2 - a1
        while d > math.pi:
            d -= 2 * math.pi
        while d < -math.pi:
            d += 2 * math.pi
        for j in range(n + 1):
            ang = a1 + d * j / n
            out.append((float(c[0] + r * math.cos(ang)), float(c[1] + r * math.sin(ang))))
    return out


# ------------------------------------------------------------------ 3D primitives
def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def hull_pts(points):
    return Manifold.hull_points(np.asarray(points, dtype=float))


def sphere(c, r, seg=None):
    return Manifold.sphere(float(r), seg or SEG).translate([float(v) for v in c])


def ellipsoid(c, radii, seg=None):
    return Manifold.sphere(1.0, seg or SEG).scale([float(v) for v in radii]).translate([float(v) for v in c])


def capsule(p0, p1, r0, r1=None, seg=None):
    """Tapered capsule: convex hull of a sphere at p0 (radius r0) and one at p1 (radius r1)."""
    r1 = r0 if r1 is None else r1
    return Manifold.batch_hull([sphere(p0, r0, seg), sphere(p1, r1, seg)])


def rounded_block(x0, x1, y0, y1, z0, z1, r, seg=None):
    """Box with every edge and corner rounded by r (hull of 8 spheres)."""
    r = min(r, (x1 - x0) / 2 - 1e-6, (y1 - y0) / 2 - 1e-6, (z1 - z0) / 2 - 1e-6)
    s = [sphere((x, y, z), r, seg) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r) for z in (z0 + r, z1 - r)]
    return Manifold.batch_hull(s)


def cyl(d, h, z0=0.0, x=0.0, y=0.0, d_top=None, seg=None):
    """Cylinder (or cone frustum) along +Z from z0."""
    return Manifold.cylinder(float(h), d / 2.0, -1.0 if d_top is None else d_top / 2.0, seg or SEG).translate([x, y, z0])


def cyl_x(d, x0, x1, y=0.0, z=0.0, seg=None):
    """Cylinder along +X from x0 to x1."""
    return Manifold.cylinder(float(x1 - x0), d / 2.0, -1.0, seg or SEG).rotate([0, 90, 0]).translate([x0, y, z])


def cyl_y(d, y0, y1, x=0.0, z=0.0, seg=None):
    """Cylinder along +Y from y0 to y1."""
    return Manifold.cylinder(float(y1 - y0), d / 2.0, -1.0, seg or SEG).rotate([-90, 0, 0]).translate([x, y0, z])


def prism_x(profile_yz, x0, x1):
    """Extrude a closed (y, z) profile along X from x0 to x1."""
    return poly(profile_yz).extrude(float(x1 - x0)).rotate([90, 0, 90]).translate([x0, 0, 0])


def prism_y(profile_xz, y0, y1):
    """Extrude a closed (x, z) profile along Y from y0 to y1."""
    return poly(profile_xz).extrude(float(y1 - y0)).rotate([90, 0, 0]).translate([0, y1, 0])


def prism_z(profile_xy, z0, z1):
    """Extrude a closed (x, y) profile along Z from z0 to z1."""
    return poly(profile_xy).extrude(float(z1 - z0)).translate([0, 0, z0])


def union_all(parts):
    parts = [p for p in parts if p is not None]
    return Manifold.batch_boolean(parts, manifold_op_union()) if len(parts) > 1 else parts[0]


def manifold_op_union():
    from manifold3d import OpType
    return OpType.Add


# ------------------------------------------------------------------ export and reporting
def to_trimesh(m, name=None):
    mg = m.to_mesh()
    v = np.asarray(mg.vert_properties, dtype=float)[:, :3]
    f = np.asarray(mg.tri_verts, dtype=np.int64)
    t = trimesh.Trimesh(vertices=v, faces=f, process=True)
    if name:
        t.metadata['name'] = name
    return t


def export_stl(m, path):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    t = to_trimesh(m, os.path.splitext(os.path.basename(path))[0])
    t.export(path)
    return t


def describe(name, m):
    t = to_trimesh(m)
    b = t.bounds
    return dict(name=name,
                size=[round(float(x), 2) for x in (b[1] - b[0])],
                min=[round(float(x), 2) for x in b[0]],
                max=[round(float(x), 2) for x in b[1]],
                watertight=bool(t.is_watertight),
                volume_cm3=round(float(t.volume) / 1000.0, 2),
                faces=int(len(t.faces)),
                status=str(m.status()))


# ------------------------------------------------------------------ Blender manifest
class Manifest:
    """Everything make_blend.py needs to build the .blend: parts, materials, shots, animation."""

    def __init__(self, scene, out_dir):
        self.out_dir = out_dir
        self.d = dict(scene=scene, parts=[], materials={}, shots=[], animation=[],
                      collections_hidden=[], render_dir=os.path.join(out_dir, 'renders'),
                      blend_path=None, frame_range=None)

    def material(self, name, rgb, rough=0.5, metal=0.0, alpha=1.0):
        self.d['materials'][name] = dict(rgb=list(rgb), rough=rough, metal=metal, alpha=alpha)

    def part(self, name, stl, collection, material, location=(0, 0, 0), rotation_deg=(0, 0, 0)):
        self.d['parts'].append(dict(name=name, stl=os.path.abspath(stl), collection=collection, material=material,
                                    location=list(location), rotation_deg=list(rotation_deg)))

    def shot(self, name, loc, target, lens=50, ortho=None, collections=None, hide=None, resolution=(1600, 1100), frame=None):
        self.d['shots'].append(dict(name=name, loc=list(loc), target=list(target), lens=lens, ortho=ortho,
                                    collections=collections, hide=hide or [], resolution=list(resolution), frame=frame))

    def animate(self, objects, keys):
        """keys: [[frame, dx, dy, dz], ...] offsets from each object's base location."""
        self.d['animation'].append(dict(objects=list(objects), keys=[list(k) for k in keys]))

    def hide_collection(self, name):
        if name not in self.d['collections_hidden']:
            self.d['collections_hidden'].append(name)

    def save(self, path, blend_path):
        self.d['blend_path'] = os.path.abspath(blend_path)
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(self.d, fh, indent=1)
        return path
