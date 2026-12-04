"""Where does the sled's side clearance go? Compare the channel at the seam boss with the channel elsewhere.

Also sections the socket walls of half B. Exported STLs only.
"""
import numpy as np
import trimesh
from manifold3d import Manifold
from common import *

a, b, sl, ga, gb = parts()
frame = a + b


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


R = {}
mid = frame ^ box(-200, 200, -20, 20, -5, 50)             # the 40 mm around the seam
rest = frame - box(-200, 200, -20, 20, -5, 50)
R['sled_side_play_against_frame_within_20mm_of_seam_mm'] = first_contact(lambda d: ov(sl.translate([d, 0, 0]), mid), 0, 3)
R['sled_side_play_against_rest_of_frame_mm'] = first_contact(lambda d: ov(sl.translate([d, 0, 0]), rest), 0, 3)
# the intruding material: frame solid inside the nominal lower channel (|X| < 46.369, Z 5 to 9.9)
chan = box(-46.369, 46.369, -110, 110, 5.0, 9.9)
intr = frame ^ chan
R['frame_material_inside_lower_channel_mm3'] = float(intr.volume())
if intr.volume() > 0:
    bb = np.asarray(intr.bounding_box()).reshape(2, 3)
    R['intrusion_bounds'] = dict(x=[round(float(bb[0, 0]), 3), round(float(bb[1, 0]), 3)],
                                 y=[round(float(bb[0, 1]), 3), round(float(bb[1, 1]), 3)],
                                 z=[round(float(bb[0, 2]), 3), round(float(bb[1, 2]), 3)])
    R['intrusion_pieces'] = len(intr.decompose())
# the sled passes the bosses at every travel: worst case sideways shift that still slides end to end
R['sled_yaw_free_against_seam_region_deg'] = first_contact(lambda t: ov(rot_about(sl, 'z', t, (0, 0, 7.4)), mid), 0, 5, tol=0.002)
R['sled_yaw_free_against_rest_deg'] = first_contact(lambda t: ov(rot_about(sl, 'z', t, (0, 0, 7.4)), rest), 0, 5, tol=0.002)

# socket walls of half B, plan section at Z = 10 on the +X side
tb = trimesh.load_mesh(V18 / 'assembly' / 'compact_frame_b.stl', process=True)
for z in (2.5, 10.0, 17.5):
    sec = tb.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    v = np.asarray(sec.vertices)[:, :2]
    near = v[(v[:, 0] > 40) & (v[:, 0] < 72) & (v[:, 1] < 19)]
    R[f'half_B_plan_points_near_socket_z{z}'] = sorted({(round(float(p[0]), 2), round(float(p[1]), 2)) for p in near})
save('boss_channel', R)
