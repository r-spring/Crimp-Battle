"""Crimp Battle v18: no grip fastener, millimetres.
The four centred reaches are 90/80/70/60 mm. Each player's distance to win
decreases with that player's reach setting; the common sled always starts at zero.
Maximum stroke follows the new 45 degree, nominal 30 mm palm geometry. No strength rating,
verified key retention, or hand-fit claim follows from these geometry checks.
"""
from pathlib import Path
import json, math, hashlib
import numpy as np
import trimesh
from manifold3d import Manifold, Mesh, CrossSection, JoinType, OpType
from cadlib import cyl, cyl_x, box, rrect, prism_x, prism_y, prism_z, rounded_block, union_all, fillet_pts, export_stl, poly
import os
ROOT=Path(__file__).resolve().parents[1]
P=dict(original_travel_total_mm=40.0,previous_v11_max_travel_total_mm=90.8,
       frame_length_mm=266.0,frame_main_width_mm=114.0,frame_overall_width_mm=234.0,frame_max_height_mm=33.8,
       floor_thickness_mm=5.0,channel_lower_width_mm=92.738,channel_upper_width_mm=82.545,
       guide_end_y_mm=120.4,
       sled_length_mm=110.0,sled_base_width_mm=91.738,sled_body_width_mm=81.545,sled_deck_width_mm=81.545,
       sled_bottom_z_mm=5.4,sled_base_top_z_mm=9.4,sled_deck_top_z_mm=11.0,guide_lip_bottom_z_mm=9.9,guide_top_z_mm=16.0,
       hold_base_width_mm=80.0,hold_base_length_mm=52.0,hold_base_bottom_z_mm=11.2,hold_base_top_z_mm=18.8,
       hold_tail_inner_y_mm=-45.0,hold_terminal_face_local_y_mm=7.0,
       crimp_width_mm=78.0,crimp_depth_mm=14.0,crimp_height_mm=10.0,crimp_top_z_mm=28.8,
       hold_positions_mm=[50,55,60,65],hold_pitch_mm=5.0,hold_defaults=dict(a=55,b=55),
       reach_mm=[90.0,85.0,80.0,75.0],reach_reference='Outside wrist edge to far finger-contact face with the sled centred',
       travel_semantics='Independent reach-dependent win distances; travel_each_mm and travel_total_mm are maxima, not every configuration',
       palm_rear_y_mm=133.0,palm_width_mm=114.0,palm_front_top_z_mm=33.8,
       palm_pitch_deg=45.0,palm_nominal_slope_length_mm=30.0,palm_wrist_edge_radius_mm=2.0,palm_inner_crest_radius_mm=2.0,
       palm_measurement_assumption='30 mm measured along the virtual sharp 45 degree slope, before the two 2 mm edge rounds',
       thumb_outer_x_mm=117.0,thumb_extension_from_frame_side_mm=60.0,
       thumb_contact_surface='Flat upright face; no thumb recess',thumb_recess_depth_mm=0.0,
       thumb_flange_inner_x_mm=48.0,thumb_flange_front_y_mm=98.0,thumb_flange_rear_y_mm=133.0,
       thumb_platform_top_z_mm=14.0,thumb_pitch_deg=90.0,thumb_contact_face_y_mm=133.0,thumb_contact_center_z_mm=7.0,
       thumb_wall_front_y_mm=123.0,thumb_wall_back_y_mm=133.0,thumb_wall_thickness_mm=10.0,
       thumb_wall_height_mm=14.0,thumb_wall_edge_radius_mm=1.5,
       thumb_brace_plan_angle_deg=45.0,thumb_brace_width_mm=10.0,thumb_brace_height_mm=14.0,
       thumb_brace_root_xy_mm=[53.0,73.0],thumb_brace_tip_xy_mm=[113.0,133.0],
       thumb_flange_support='Low upright thumb wall joined to the frame by open 45 degree plan-view diagonal ribs; no full-depth wing block',
       requested_max_hand_reach_mm=90.0,reach_revision_status='Four independent 10 mm fit settings with shorter win travel for smaller reach; fixed shared start centre',
       dovetail_centres_x_mm=[-29,29],dovetail_start_y_mm=4.0,dovetail_end_y_mm=54.0,
       dovetail_top_z_mm=15.5,index_positions_mm=[20,25,30,35,40,45],
       # Tail hook: the only length of dovetail that keeps its undercut lips. Forward of it the
       # groove is a plain slot, so the front of the grip can tilt up and clear the teeth.
       hook_local_y0_mm=-46.0,hook_local_y1_mm=-34.0,hook_lip_drop_mm=0.55,hook_roof_z_mm=16.6,
       # Deck recess under the arc the hooked tail sweeps when the grip is tilted to release.
       tail_recess_y_mm=[2.0,46.0],tail_recess_floor_z_mm=10.2,
       tail_recess_x_bands_mm=[[15.05,24.5],[33.5,40.7]],
       # Two teeth of different heights so both clear at the same tilt: the near one is closer to
       # the hook, so it rises less. Heights set the bearing depth, widths set the root shear.
       index_teeth_local_y_mm=[-20.0,-30.0],index_tooth_heights_mm=[2.0,1.0],
       index_tooth_width_mm=2.0,index_tooth_fit_mm=0.25,index_tooth_half_x_mm=15.0,
       index_rib_top_z_mm=15.0,index_channel_roof_z_mm=16.0,index_notch_floor_z_mm=13.0,
       centreline_width_mm=0.7,centreline_depth_mm=0.0,centreline_raised_height_mm=0.3,
       primary_stop='Broad terminal cartridge/crimp face against full-width palm inner wall; no lateral stop ears or small frame abutments',
       provisional_print_bed_mm=[256,256,256],fastening='No grip fastener at all; two reinforced frame keys retained by the existing horizontal-print D-flat screws',
       grip_boss_width_mm=30.0,grip_boss_top_z_mm=15.0,
       fastener_free_grip='Tail hook on the dovetail rails plus two drop-in teeth in a notched central rib; no bolt, key, cover or spring',
       dovetail_roof_thickness_mm=3.2,sled_central_bridge_top_z_mm=18.8,
       # Seam bosses. The inner face is set back from the channel wall by seam_boss_channel_clear_mm,
       # so neither half can put a boss in the sled's path whatever the sideways play of the halves.
       # seam_boss_x_mm is derived below; it is no longer typed.
       seam_boss_channel_clear_mm=0.631,seam_boss_half_y_mm=18.0,seam_boss_half_y_b_mm=28.0,seam_boss_top_z_mm=19.0,
       # Seam key: one square-shouldered hook per side on half A, its head toward the channel.
       # seam_key_out_x_mm is the hook's straight outboard face. It puts the socket's inboard wall at
       # X 53.5, which leaves 7.1 mm of guide wall beside the socket in half B.
       seam_key_out_x_mm=80.95,seam_key_neck_w_mm=14.0,seam_key_head_over_mm=5.0,
       seam_key_neck_len_mm=8.0,seam_key_head_len_mm=8.0,
       # Fits by what the face does: sideways faces, the pull-apart shoulder, the key tip. The butt
       # pads on the bosses meet at 0; every other seam face stands back seam_face_relief_mm per half.
       seam_fit_x_mm=0.45,seam_fit_shoulder_mm=0.70,seam_fit_tip_mm=0.90,seam_face_relief_mm=0.2,
       seam_bed_chamfer_mm=0.8,seam_socket_lead_in_mm=1.0,seam_key_top_chamfer_mm=0.6,seam_mouth_relief_mm=0.6,
       # Snap arm: the outboard wall of each socket in half B, a cantilever that flexes in the layer
       # plane. Its ridge sits in a V groove low on the hook's outboard face.
       # seam_snap_enabled=False builds the same seam without the catch (no slot, ridge, groove or cams;
       # half B's boss ends at seam_boss_half_y_mm): for the case that an integral snap is ruled out.
       seam_snap_enabled=True,
       seam_arm_thickness_mm=2.0,seam_arm_root_y_mm=25.0,seam_arm_tip_gap_mm=0.6,seam_arm_slot_mm=1.4,
       seam_ridge_height_mm=1.2,seam_ridge_centre_z_mm=3.2,seam_ridge_tip_flat_mm=0.3,seam_ridge_y_mm=[1.6,5.6],
       seam_groove_vertical_gap_mm=0.45,seam_groove_start_y_mm=1.0,seam_cam_chamfer_mm=1.4,
       brim_ear_diameter_mm=12.0,brim_ear_height_mm=0.2,
       # Least distance the parked bare sled must keep from the seam plane (asserted below).
       sled_park_clearance_min_mm=1.5,
       palm_actual_max_z_mm=35.8,crimp_to_palm_height_difference_mm=5.0,
       # v19 hands_table
       stop_nose_length_mm=25.0,crimp_end_plan_radius_mm=3.0,crimp_end_top_radius_mm=2.0,
       top_edge_chamfer_mm=1.0,boss_top_chamfer_mm=0.6,palm_side_chamfer_mm=2.0,deck_chamfer_mm=0.8,rib_end_y_mm=55.0,
       centre_mark_half_x_mm=40.27,stop_strip_x_mm=[16.0,30.0],pad_pocket_depth_mm=1.0)
P['seam_boss_x_mm']=[P['channel_lower_width_mm']/2+P['seam_boss_channel_clear_mm'],
                     P['seam_key_out_x_mm']+P['seam_fit_x_mm']+P['seam_arm_thickness_mm']]
# Half B's boss is longer only to carry the snap arm's root.
P['seam_boss_end_y_b_mm']=P['seam_boss_half_y_b_mm'] if P['seam_snap_enabled'] else P['seam_boss_half_y_mm']
P['palm_inner_crest_radius_mm']=4.0;P['palm_wrist_edge_radius_mm']=6.0;P['crimp_width_mm']=88.0;P['thumb_wall_edge_radius_mm']=3.0
P['stop_nose_local_y_mm']=P['hold_terminal_face_local_y_mm']+P['stop_nose_length_mm']
P['guide_lip_bottom_z_mm']=7.4;P['frame_max_height_mm']=35.8
angle=math.radians(P['palm_pitch_deg'])
P['palm_horizontal_run_mm']=P['palm_nominal_slope_length_mm']*math.cos(angle)
P['palm_vertical_rise_mm']=P['palm_nominal_slope_length_mm']*math.sin(angle)
P['palm_front_y_mm']=P['palm_rear_y_mm']-P['palm_horizontal_run_mm']
# Compensate the acute inner fillet: its maximum is below the virtual apex.
P['palm_virtual_apex_z_mm']=P['palm_actual_max_z_mm']+P['palm_inner_crest_radius_mm']*(1/math.tan(angle/2)-1)
P['palm_front_top_z_mm']=P['palm_virtual_apex_z_mm']
P['palm_rear_top_z_mm']=P['palm_front_top_z_mm']-P['palm_vertical_rise_mm']
P['palm_planar_tangent_length_mm']=P['palm_nominal_slope_length_mm']-P['palm_wrist_edge_radius_mm']*math.tan(angle/2)-P['palm_inner_crest_radius_mm']/math.tan(angle/2)

def win_travel(hp):
    return P['palm_front_y_mm']-(hp+P['stop_nose_local_y_mm'])

P['travel_each_mm']=max(win_travel(hp) for hp in P['hold_positions_mm'])
P['travel_total_mm']=2*P['travel_each_mm']
P['extra_travel_total_mm']=P['travel_total_mm']-P['original_travel_total_mm']
P['default_travel_total_mm']=sum(win_travel(hp) for hp in P['hold_defaults'].values())
P['minimum_configured_travel_mm']=2*min(win_travel(hp) for hp in P['hold_positions_mm'])
# The bare sled's stop is the palm wall itself, so the channel no longer depends on the win travel.
P['stop_inner_y_mm']=P['palm_front_y_mm']
P['backup_stop_clearance_mm']=P['stop_inner_y_mm']-P['sled_length_mm']/2-P['travel_each_mm']
P['sled_park_clearance_mm']=P['stop_inner_y_mm']-P['sled_length_mm']
assert P['sled_park_clearance_mm']>=P['sled_park_clearance_min_mm'],'The parked sled does not clear the seam plane by enough: shorten the sled or move the palm wall'
P['channel_length_mm']=2*P['stop_inner_y_mm']

def rr(w,l,r,z0,z1,x=0,y=0):
    return rrect(w,l,r,cx=x,cy=y).extrude(z1-z0).translate([0,0,z0])
def end(m,sign): return m if sign>0 else m.rotate([0,0,180])
def at_hold(m,sign,hp): return end(m.translate([0,hp,0]),sign)
def seam_plan(half):
    """Plan outline (X, Y) of what one half may keep at its seam end, as a CrossSection.

    Half A ('a', negative Y): everything behind the seam, plus on each side one hook that crosses it:
    a neck seam_key_neck_w_mm wide and seam_key_neck_len_mm long, then a head that overhangs the neck
    by seam_key_head_over_mm toward the channel. The hook's outboard face is one straight line.
    Half B ('b'): everything behind the seam, less the socket for that hook. The socket's outboard
    wall is the snap arm: seam_arm_thickness_mm thick, freed from the boss by a slot that runs on to
    seam_arm_root_y_mm, and stopped seam_arm_tip_gap_mm short of the seam.
    Between the bosses (|X| under the boss inner face) each half stands back seam_face_relief_mm, so the
    halves butt on the boss pads only. Every gap is typed per face, so flanks stay parallel.
    """
    xi=P['seam_boss_x_mm'][0];rel=P['seam_face_relief_mm'];xo=P['seam_key_out_x_mm'];nw=P['seam_key_neck_w_mm']
    ov=P['seam_key_head_over_mm'];ln=P['seam_key_neck_len_mm'];lh=P['seam_key_head_len_mm']
    cx=P['seam_fit_x_mm'];cs=P['seam_fit_shoulder_mm'];ct=P['seam_fit_tip_mm'];far=160.0;wide=130.0
    if half=='a':
        side=fillet_pts([(xi,-far),(xi,0),(xo-nw,0),(xo-nw,ln),(xo-nw-ov,ln),(xo-nw-ov,ln+lh),(xo,ln+lh),(xo,0),
                         (wide,0),(wide,-far)],[0,0,1.5,1.0,0.8,1.5,1.5,1.0,0,0],n=8)
        centre=[(-xi-0.01,-far),(xi+0.01,-far),(xi+0.01,-rel),(-xi-0.01,-rel)]
    else:
        xa=xo+cx;sx=xa-P['seam_arm_slot_mm'];ry=P['seam_arm_root_y_mm'];tip=P['seam_arm_tip_gap_mm']
        if P['seam_snap_enabled']:
            side=fillet_pts([(xi,far),(xi,0),(xo-nw-cx,0),(xo-nw-cx,ln-cs),(xo-nw-ov-cx,ln-cs),(xo-nw-ov-cx,ln+lh+ct),
                             (sx,ln+lh+ct),(sx,ry),(xa,ry),(xa,tip),(wide,tip),(wide,far)],
                            [0,0,2.5,1.3,1.0,1.5,0.6,0.69,0.69,0.5,0,0],n=8)
        else:
            # No catch: the socket's outboard wall is a plain wall joined to the boss, with no slot behind it.
            side=fillet_pts([(xi,far),(xi,0),(xo-nw-cx,0),(xo-nw-cx,ln-cs),(xo-nw-ov-cx,ln-cs),(xo-nw-ov-cx,ln+lh+ct),
                             (xa,ln+lh+ct),(xa,tip),(wide,tip),(wide,far)],
                            [0,0,2.5,1.3,1.0,1.5,1.0,0.5,0,0],n=8)
        centre=[(-xi-0.01,far),(xi+0.01,far),(xi+0.01,rel),(-xi-0.01,rel)]
    return CrossSection.batch_boolean([poly(side),poly([(-x,y) for x,y in side]),poly(centre)],OpType.Add)

def layered(cs,z0,z1,bottom=0.0,top=0.0,layer=0.2,foot=0.0,cap=0.0):
    """cs extruded from z0 to z1 with 45 degree chamfers on its bottom and top edges.

    Each chamfer is built one slab per printed layer, the slab being cs set back by the chamfer's
    width at the slab's mid-height: the outline a 0.2 mm slice of a true chamfer gives. Every slab
    reaches 0.01 mm into its larger neighbour, so the union has no coincident faces. foot and cap
    carry the lowest and the highest slab on past z0 and z1, for a solid that is used as a cutter.
    Each set-back outline is simplified: the offset leaves pairs of points 1e-8 mm apart, which
    collapse into zero-area facets once the print copy is moved and stored in single precision.
    """
    nb=int(round(bottom/layer));nt=int(round(top/layer));bits=[];lap=0.01
    def inset(d):return cs.offset(-d,JoinType.Round,2.0,32).simplify(1e-5)
    for i in range(nb):
        low=foot if i==0 else 0.0
        bits.append(inset(bottom-(i+0.5)*layer).extrude(layer+lap+low).translate([0,0,z0+i*layer-low]))
    za=z0+nb*layer;zb=z1-nt*layer
    low=foot if nb==0 else 0.0;high=cap if nt==0 else 0.0
    bits.append(cs.extrude(zb-za+low+high).translate([0,0,za-low]))
    for i in range(nt):
        high=cap if i==nt-1 else 0.0
        bits.append(inset((i+0.5)*layer).extrude(layer+lap+high).translate([0,0,zb+i*layer-lap]))
    return union_all(bits)

def seam_keep(half):
    """The solid a half is intersected with: its seam plan, relieved at the bed and at the boss top.
    It starts under the bed plane and its most set-back slab runs on 1 mm above the boss top, so no
    face of it lies in the plane of a face of the frame."""
    cs=seam_plan(half);top=P['seam_boss_top_z_mm']
    lead=P['seam_key_top_chamfer_mm'] if half=='a' else P['seam_socket_lead_in_mm']
    return layered(cs,0,top,P['seam_bed_chamfer_mm'],lead,foot=0.5,cap=1.01)+cs.extrude(24).translate([0,0,top+1.0])

def seam_boss(half):
    """Both seam bosses of one half. Half A's reach across the seam so the hooks grow out of them.
    v19 hands_table: 0.6 mm x 45 deg on the top edges, 1.0 mm on the inner (lane-side) edge, and a
    45 degree ramp at the far end: half A Z 19 at Y -15 to Z 16 at Y -18, half B Y 25 to 28."""
    x0,x1=P['seam_boss_x_mm'];bz=P['seam_boss_top_z_mm'];bc=P['boss_top_chamfer_mm'];c=P['top_edge_chamfer_mm']
    if half=='a':y0,y1=-P['seam_boss_half_y_mm'],P['seam_key_neck_len_mm']+P['seam_key_head_len_mm']+2.0
    else:y0,y1=-1.0,P['seam_boss_end_y_b_mm']
    cx,cy,w,l=(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0
    boss=Manifold.batch_hull([rr(w,l,2,0,bz-bc,x=cx,y=cy),rr(w-2*bc,l-2*bc,2-bc,bz-bc,bz,x=cx,y=cy)])
    boss-=prism_y([(x0-1,bz-c-1),(x0+c+1,bz+1),(x0-1,bz+1)],y0-1,y1+1)
    ramp=prism_x([(-3,bz),(0,bz-3),(1,bz-3),(1,bz+1),(-3,bz+1)],x0-1,x1+1)  # cutter for an end at Y 0 facing +Y
    boss-=ramp.translate([0,y1,0]) if half=='b' else ramp.mirror([0,1,0]).translate([0,y0,0])
    return boss+boss.mirror([1,0,0])

def seam_detent(half):
    """Half A: the cutters for the V groove and the two cam chamfers on each hook's outboard face
    (bottom edge for half A lowered onto B, top edge for half B lowered onto A).
    Half B: the ridge on each snap arm. All faces are 45 degrees, so nothing needs support."""
    xo=P['seam_key_out_x_mm'];xa=xo+P['seam_fit_x_mm'];h=P['seam_ridge_height_mm'];zc=P['seam_ridge_centre_z_mm']
    hb=h+P['seam_ridge_tip_flat_mm']/2
    if half=='a':
        y0=P['seam_groove_start_y_mm'];y1=P['seam_key_neck_len_mm']+P['seam_key_head_len_mm']+1.0
        d=hb+P['seam_groove_vertical_gap_mm']-P['seam_fit_x_mm']  # half opening on the face = depth, at 45 degrees
        c=P['seam_cam_chamfer_mm'];top=P['seam_boss_top_z_mm']
        one=union_all([prism_y([(xo+0.1,zc-d-0.1),(xo+0.1,zc+d+0.1),(xo-d,zc)],y0,y1),
                       prism_y([(xo-c-0.1,-0.1),(xo+0.1,-0.1),(xo+0.1,c+0.1)],y0,y1),
                       prism_y([(xo-c-0.1,top+0.1),(xo+0.1,top+0.1),(xo+0.1,top-c-0.1)],y0,y1)])
    else:
        y0,y1=P['seam_ridge_y_mm']
        one=prism_y([(xa+0.3,zc-hb),(xa,zc-hb),(xa-h,zc-hb+h),(xa-h,zc+hb-h),(xa,zc+hb),(xa+0.3,zc+hb)],y0,y1)
    return one+one.mirror([1,0,0])

def seam_mouth(half):
    """Cutter that eases the channel's own edges at the seam: the channel section grown by
    seam_mouth_relief_mm at the relieved seam face and tapering to nothing, 45 degrees, one slab per 0.2 mm."""
    lower=P['channel_lower_width_mm']/2;upper=P['channel_upper_width_mm']/2;lip=P['guide_lip_bottom_z_mm']
    zt=lip+(lower-upper)
    section=poly([(-lower,P['floor_thickness_mm']),(lower,P['floor_thickness_mm']),(lower,lip),(upper,zt),(upper,30),(-upper,30),(-upper,zt),(-lower,lip)])
    r=P['seam_mouth_relief_mm'];rel=P['seam_face_relief_mm'];n=int(round(r/0.2));bits=[]
    for i in range(n):
        grown=section.offset(r-(i+0.5)*0.2,JoinType.Miter,2.0,0).to_polygons()[0]
        y0=rel+i*0.2-(0.3 if i==0 else 0.0)
        bits.append(prism_y([(float(x),float(z)) for x,z in grown],y0,rel+(i+1)*0.2))
    m=union_all(bits)
    return m if half=='b' else m.mirror([0,1,0])

def brim_ears(half):
    """One-layer hold-down discs for the print STL only: one on each thumb wall tip and one on each seam
    boss. Half A: at the boss's seam corner, 3 mm over the boss's outer face and 0.5 mm short of the seam
    plane. Half B: on the boss's far end face, 2 mm over it, clear of the slot behind the snap arm and its
    bed chamfer (an ear there would bridge the slot). None sits on a mating face."""
    d=P['brim_ear_diameter_mm'];h=P['brim_ear_height_mm'];xo=P['seam_boss_x_mm'][1]
    spots=[(115.0,128.0),(xo-9.4,P['seam_boss_end_y_b_mm']+d/2-2.0)] if half=='b' else [(115.0,-128.0),(xo+3.0,-(d/2+0.5))]
    return union_all([cyl(d,h,0,sx*x,y) for x,y in spots for sx in (-1,1)])

def frame_halves():
    """Half A, half B without its snap ridges, and half B. The ridge-free half B is for path checks:
    the ridge passes the hook by flexing the arm, which a rigid sweep cannot show.
    With seam_snap_enabled=False the detent (groove, cams, ridge) is left out of both halves."""
    body=frame()
    a=(body+seam_boss('a'))^seam_keep('a')
    b_plain=((body+seam_boss('b'))^seam_keep('b'))-seam_mouth('b')
    if not P['seam_snap_enabled']:return a-seam_mouth('a'),b_plain,b_plain
    return a-seam_detent('a')-seam_mouth('a'),b_plain,b_plain+seam_detent('b')

def frame():
    bits=[rr(P['frame_main_width_mm'],P['frame_length_mm'],6,0,5)]
    guide_end=P['guide_end_y_mm'];outer=P['frame_main_width_mm']/2
    lower=P['channel_lower_width_mm']/2;upper=P['channel_upper_width_mm']/2
    c=P['top_edge_chamfer_mm'];gt=P['guide_top_z_mm']
    # v19 K-44: 1 mm x 45 deg chamfers on both top edges of each guide wall.
    edge_cut=prism_y([(outer-c,gt),(outer,gt-c),(outer+1,gt-c),(outer+1,gt+1),(outer-c,gt+1)],-guide_end-1,guide_end+1)+\
             prism_y([(upper-1,gt-c),(upper,gt-c),(upper+c,gt),(upper+c,gt+1),(upper-1,gt+1)],-guide_end-1,guide_end+1)
    for s in (-1,1):
        zw=P['guide_lip_bottom_z_mm'];zt=zw+(lower-upper);fl=P['floor_thickness_mm']
        side=prism_y([(upper,zt),(upper,gt),(outer,gt),(outer,fl),(lower,fl),(lower,zw)],-guide_end,guide_end)-edge_cut
        bits.append(side if s>0 else side.mirror([1,0,0]))
    # No separate backup stop block: the bare sled stops on the palm block's inner wall
    # (stop_inner_y_mm = palm_front_y_mm). The broad terminal grip face still meets that wall first.
    palm_profile=fillet_pts([(P['palm_front_y_mm'],0),(P['palm_rear_y_mm'],0),
                             (P['palm_rear_y_mm'],P['palm_rear_top_z_mm']),
                             (P['palm_front_y_mm'],P['palm_front_top_z_mm'])],[0,0,P['palm_wrist_edge_radius_mm'],P['palm_inner_crest_radius_mm']],n=12)
    # Short central palm ramp preserves the measured wrist edge. Forward thumb
    # wings have their own low platform, so extending them does not create a tower.
    palm_outline=rr(P['frame_main_width_mm'],P['frame_length_mm'],6,0,40)
    # v19 K-44: 2 mm x 45 deg chamfer on the palm block side edges (the profile is convex, so a hull works).
    pc=P['palm_side_chamfer_mm']
    inset=poly(palm_profile).offset(-pc,JoinType.Miter)
    palm=Manifold.batch_hull([prism_x(palm_profile,-57+pc,57-pc),
                              inset.extrude(114.0).rotate([90,0,90]).translate([-57,0,0])]) ^ palm_outline
    # v19 K-45: two soft-strip recesses where the stop nose lands on the palm wall, kept out of
    # X -16 to 16 so the parked bare sled's rib end (X -15 to 15) bears on the rigid wall.
    fy=P['palm_front_y_mm'];sx0,sx1=P['stop_strip_x_mm']
    rec=prism_x([(fy-1,12.2),(fy+1.5,12.2),(fy+1.5,17.2),(fy,18.7),(fy-1,18.7)],sx0,sx1)
    palm-=rec+rec.mirror([1,0,0])
    # Upright low thumb walls with uninterrupted flat wrist-facing contacts.
    # Diagonal ribs are 45 degrees in plan; all material grows from bed.
    above=box(-200,200,-200,200,0,60)
    for xs in (-1,1):
        # v19 K-36/K-44/K-09/K-29: radius 3 top and end edges, square bottom, inner end buried at X 45.
        wall=rounded_block(45,P['thumb_outer_x_mm'],P['thumb_wall_front_y_mm'],P['thumb_wall_back_y_mm'],-6,
                           P['thumb_wall_height_mm'],P['thumb_wall_edge_radius_mm'],32)^above
        length=math.sqrt(60**2+60**2)
        brace=(rounded_block(-5,5,-length/2-5,length/2+5,-4,14,2,32).rotate([0,0,-45]).translate([83,103,0]))^above
        brace=brace^box(46,115.5,60,131.5,0,20)
        root=rounded_block(48,63,66,86,-4,14,2,32)^above
        # v19 K-48: brace and root 18 mm tall from X 55 to 73, stepping down at 45 degrees.
        hi=(rounded_block(-5,5,-length/2-5,length/2+5,-4,18,2,32).rotate([0,0,-45]).translate([83,103,0]))^above
        hi=hi^prism_y([(39,-1),(92.5,-1),(73,18.5),(58.5,18.5)],60,133)
        hi+=rounded_block(55,63,66,86,-4,18,2,32)^above
        # fix: 3 mm fillets in the three inside corners where the root block and the thumb wall meet the
        # frame side (X 57), so the wing grows out of the frame instead of butting onto it.
        fr=3.0;fil=[]
        for cy,dy in ((66.0,-1),(86.0,1),(123.0,-1)):
            y0,y1=(cy-fr,cy) if dy<0 else (cy,cy+fr)
            fil.append(box(56.9,57+fr,y0,y1,0,14)-cyl(2*fr,16,-1,57+fr,cy+dy*fr))
        wing=wall+brace+root+hi+union_all(fil)
        palm+=wing if xs>0 else wing.mirror([1,0,0])
    for sign in (-1,1):
        bits.append(end(palm,sign))
    # The seam bosses differ between the halves, so frame_halves() adds them (seam_boss).
    # v19 K-43: start pointers on the guide wall tops, one solid across the seam so the seam cut
    # splits them (frame_seam's seam_keep() then sets each half back 0.2 mm). Tip ridge on Y 0.
    pts=[(41.8,y,15) for y in (-5,5)]+[(47,y,15) for y in (-5,5)]+[(41.8,y,16) for y in (-5,5)]+\
        [(47,y,16) for y in (-5,5)]+[(41.8,0,16),(44.6,0,18.8),(47,0,18.8)]
    for xs in (-1,1):
        bits.append(Manifold.hull_points(np.array([(xs*x,y,z) for x,y,z in pts],dtype=float)))
    m=union_all(bits)
    return m-frame_cuts()

def frame_cuts():
    """v19 hands_table cuts in the frame, both halves: K-41 setting ticks and pits, the not-a-setting
    groove (guide wall tops, 0.6 deep), and K-39 pad pockets in the bed face."""
    cut=[]
    for s in (-1,1):
        for xs in (-1,1):
            def bx(xa,xb,ya,yb,z0,z1):
                return box(min(xs*xa,xs*xb),max(xs*xa,xs*xb),min(s*ya,s*yb),max(s*ya,s*yb),z0,z1)
            # One pit = reach 90 (hold 50, finger face Y 43) ... four pits = reach 75 (hold 65, Y 58).
            for n_pits,yc in zip((1,2,3,4),(43,48,53,58)):
                cut.append(bx(46.8,49.4,yc-0.4,yc+0.4,15.4,17))
                for k in range(n_pits):
                    xc=51.1+1.6*k
                    cut.append(bx(xc-0.5,xc+0.5,yc-0.5,yc+0.5,15.4,17))
            cut.append(bx(47.6,48.4,60,72,15.4,17))
        d=P['pad_pocket_depth_mm']
        for xa,xb,ya,yb in ((-50,50,116,128),(16,46,30,42),(-46,-16,30,42)):
            cut.append(box(xa,xb,min(s*ya,s*yb),max(s*ya,s*yb),-1,d))
    return union_all(cut)

def hook_female_profile(x):
    """Tail hook groove. The lip line is dropped so the grip can tilt to release the teeth."""
    d=P['hook_lip_drop_mm'];r=P['hook_roof_z_mm']
    # Lips dropped and roof raised so the groove can rotate on the rail without jamming.
    return [(x-3.454545,9.8-d),(x+3.454545,9.8-d),(x+7.3,12.62-d),(x+7.3,r),(x-7.3,r),(x-7.3,12.62-d)]

def index_teeth():
    """The grip's teeth, in cartridge-local coordinates."""
    w=P['index_tooth_width_mm']/2;hx=P['index_tooth_half_x_mm']
    rib=P['index_rib_top_z_mm'];roof=P['index_channel_roof_z_mm']
    # Each tooth runs from its engaged depth in the rib up to the channel roof it hangs from.
    return [box(-hx,hx,y-w,y+w,rib-h,roof) for y,h in zip(P['index_teeth_local_y_mm'],P['index_tooth_heights_mm'])]

def tail_recess():
    """Deck recesses that let a tilted grip's tail swing down. Deck only: no rail or rib material."""
    y0,y1=P['tail_recess_y_mm']
    return [box(min(sx*b0,sx*b1),max(sx*b0,sx*b1),y0,y1,P['tail_recess_floor_z_mm'],P['sled_deck_top_z_mm']+0.001)
            for b0,b1 in P['tail_recess_x_bands_mm'] for sx in (-1,1)]

def index_notches():
    """The rib notches, in sled coordinates for the +Y half."""
    w=P['index_tooth_width_mm']/2+P['index_tooth_fit_mm'];hx=P['index_tooth_half_x_mm']+0.5
    return [box(-hx,hx,y-w,y+w,P['index_notch_floor_z_mm'],P['index_rib_top_z_mm']+1.5) for y in P['index_positions_mm']]

def male_rail_profile(x):
    return [(x-4,10.8),(x+4,10.8),(x+7,13.0),(x+7,15.5),(x-7,15.5),(x-7,13.0)]

def female_rail_profile(x):
    return [(x-3.454545,9.8),(x+3.454545,9.8),(x+7.3,12.62),(x+7.3,15.6),(x-7.3,15.6),(x-7.3,12.62)]

def sled():
    bits=[rr(91.738,P['sled_length_mm'],3,5.4,9.4),rr(81.545,P['sled_length_mm'],3,9.1,11)]
    for sign in (-1,1):
        for x in (-29,29):bits.append(end(prism_y(male_rail_profile(x),4,54),sign))
        bits.append(end(box(-15,15,4,P['rib_end_y_mm'],10.8,P['index_rib_top_z_mm']),sign))
    # A full-width centre bridge removes the thin bending section at the split.
    bits.append(box(-40.7725,40.7725,-4,4,10.8,18.8))
    # Raised centre mark avoids cutting a notch into the structural bridge.
    hm=P['centre_mark_half_x_mm']
    bits.append(box(-hm,hm,-.35,.35,18.7,19.1))
    m=union_all(bits)
    # Notches in the rib only. Nothing is bored through the deck, so the section that carried the
    # highest stress in v16 and v17 is gone.
    for sign in (-1,1):
        for n in index_notches():m-=end(n,sign)
        for r in tail_recess():m-=end(r,sign)
    return m

def chamfer_top_edges(m,z_top,c,n,region=(-300,300,-300,300)):
    """v19: c x 45 deg chamfer (n terraces) on every convex edge of the faces lying at z_top, cut only
    inside region (x0,x1,y0,y1). Material under anything that continues above z_top is kept whole."""
    eps=0.01;x0,x1,y0,y1=region
    above=m.slice(z_top+eps)
    cutters=[]
    for k in range(n):
        z0=z_top-c+k*c/n;z1=z0+c/n;d=(k+0.5)*c/n
        keep=(above+m.slice((z0+z1)/2).offset(-d,JoinType.Miter)).extrude(z1-z0).translate([0,0,z0])
        cutters.append(box(x0,x1,y0,y1,z0,z1)-keep)
    for cut in cutters:m=m-cut
    return m

def crimp_bar():
    """v19 K-40: 88 mm bar, 45 degree underside past the base, rounded ends."""
    hw=P['crimp_width_mm']/2;rp=P['crimp_end_plan_radius_mm'];rt=P['crimp_end_top_radius_mm']
    profile=fillet_pts([(-7,18.5),(7,18.5),(7,P['crimp_top_z_mm']),(-7,P['crimp_top_z_mm'])],[.5,.5,2,2],n=12)
    bar=prism_x(profile,-hw,hw)
    under=prism_y([(-hw,18.5+hw-40),(-40,18.5),(40,18.5),(hw,18.5+hw-40),(hw,40),(-hw,40)],-10,10)
    plan=prism_z(rrect_pts_local(2*hw,14,rp),0,40)
    ends=prism_y(fillet_pts([(-hw,0),(hw,0),(hw,P['crimp_top_z_mm']),(-hw,P['crimp_top_z_mm'])],[0,0,rt,rt],n=8),-10,10)
    return bar^under^plan^ends

def rrect_pts_local(w,l,r):
    from cadlib import rrect_pts
    return rrect_pts(w,l,r,n=8)

def cartridge():
    # v19 K-35: the base runs on to the stop nose at local Y stop_nose_local_y_mm.
    y0=P['hold_tail_inner_y_mm'];y1=P['stop_nose_local_y_mm']
    m=rr(80,y1-y0,2,11.2,18.8,y=(y0+y1)/2)
    h0,h1=P['hook_local_y0_mm'],P['hook_local_y1_mm']
    for x in (-29,29):
        # Undercut lips over the tail hook only; a plain slot forward of it so the grip can tilt up.
        m-=prism_y(hook_female_profile(x),h0,h1)
        m-=box(x-7.3,x+7.3,h1,8,9.8-P['hook_lip_drop_mm'],P['hook_roof_z_mm'])
    # Central channel clears the rib with room to swing; the teeth hang from its roof.
    m-=box(-15.5,15.5,-46,8,10,P['index_channel_roof_z_mm'])
    for t in index_teeth():m+=t
    m+=crimp_bar()
    # v19 K-44: deck chamfer on the base top where the bar does not sit.
    return chamfer_top_edges(m,P['hold_base_top_z_mm'],P['deck_chamfer_mm'],4)

def translated_sweep_convex_parts(parts,delta):
    """Exact linear sweep for each convex part, then union the component sweeps."""
    return union_all([Manifold.batch_hull([m,m.translate(delta)]) for m in parts])

def cartridge_sweep_y(span):
    inner=P['hold_tail_inner_y_mm'];outer=P['hold_terminal_face_local_y_mm']+span
    m=rr(P['hold_base_width_mm'],outer-inner,2,P['hold_base_bottom_z_mm'],P['hold_base_top_z_mm'],y=(inner+outer)/2)
    for x in P['dovetail_centres_x_mm']:
        m-=box(x-7.3,x+7.3,inner-1,outer+1,9.8-P['hook_lip_drop_mm'],P['hook_roof_z_mm'])
    m-=box(-15.5,15.5,inner-1,outer+1,10,P['index_channel_roof_z_mm'])
    m+=translated_sweep_convex_parts(index_teeth(),[0,span,0])
    grip=prism_x(fillet_pts([(-7,18.5),(7,18.5),(7,P['crimp_top_z_mm']),(-7,P['crimp_top_z_mm'])],[0.5,0.5,2,2],n=12),-39,39)
    m+=translated_sweep_convex_parts([grip],[0,span,0])
    return m


def sled_sweep_y(span):
    """Conservative carriage sweep, with its indexing bores/centre mark filled."""
    bits=[rr(P['sled_base_width_mm'],P['sled_length_mm']+span,3,5.4,9.4,y=span/2),
          rr(P['sled_body_width_mm'],P['sled_length_mm']+span,3,9.1,11,y=span/2)]
    for sign in (-1,1):
        y0,y1=(P['dovetail_start_y_mm'],P['dovetail_end_y_mm']) if sign>0 else (-P['dovetail_end_y_mm'],-P['dovetail_start_y_mm'])
        for x in P['dovetail_centres_x_mm']:
            bits.append(prism_y(male_rail_profile(x),y0,y1+span))
    for sign in (-1,1):
        y0,y1=(4,54) if sign>0 else (-54,-4)
        bits.append(box(-15,15,y0,y1+span,10.8,15))
    bits.append(box(-40.7725,40.7725,-4,4+span,10.8,18.8))
    bits.append(box(-18,18,-.35,.35+span,18.7,19.1))
    return union_all(bits)

def print_copy(m,kind=None):
    p=m
    if kind=='grip_bolt':p=m.rotate([0,90 if m.bounding_box()[1]<0 else -90,0])
    if kind=='key_bolt':p=m # D-flat is already at assembly Z=8.5, parallel to bed
    b=np.asarray(p.bounding_box()).reshape(2,3)
    # v19: whole-millimetre recentring, so float32 export does not collapse near-coincident vertices.
    return p.translate([-float(np.round(b[:,0].mean())),-float(np.round(b[:,1].mean())),-float(b[0,2])])
def overlap(a,b):
    assert a.volume()>0 and b.volume()>0,'Empty operand in fit check'
    return max(0.,float((a^b).volume()))

def free_travel(part,other,direction,limit,tol=0.001):
    """Measured free play: how far part moves along direction before it overlaps other (bisection up to limit)."""
    d=np.asarray(direction,float)
    def clear(t):return overlap(part.translate([float(v) for v in d*t]),other)<1e-4
    if clear(limit):return float(limit)
    lo,hi=0.0,float(limit)
    while hi-lo>tol:
        mid=(lo+hi)/2
        if clear(mid):lo=mid
        else:hi=mid
    return round(lo,3)

def exported_contact_and_ramp_measurements(exported):
    """Measure the final STL faces, rather than infer contact from bounding boxes."""
    from shapely.geometry import Polygon, LineString
    from shapely.ops import unary_union
    def face_region(mesh,y,normal_sign):
        triangles=mesh.triangles
        mask=(np.max(np.abs(triangles[:,:,1]-y),axis=1)<0.0002)&(normal_sign*mesh.face_normals[:,1]>0.999)
        return unary_union([Polygon(triangle[:,[0,2]]) for triangle in triangles[mask]])
    contact=[];ramps=[]
    for sign,letter in ((-1,'a'),(1,'b')):
        fm=exported['compact_frame_'+letter];hm=exported['adjustable_crimp_'+letter]
        wall=face_region(fm,sign*P['palm_front_y_mm'],-sign)
        front=face_region(hm,sign*(P['hold_defaults'][letter]+P['hold_terminal_face_local_y_mm']),sign)
        patch=wall.intersection(front)
        patches=list(patch.geoms) if hasattr(patch,'geoms') else [patch]
        upper=max(patches,key=lambda p:p.bounds[3]);lower=min(patches,key=lambda p:p.bounds[1])
        x0,z0,x1,z1=upper.bounds;width=x1-x0;height=z1-z0
        levels=sorted(set(z for _,z in lower.exterior.coords))
        widths=[lower.intersection(LineString([(-100,(za+zb)/2),(100,(za+zb)/2)])).length
                for za,zb in zip(levels,levels[1:]) if zb-za>0.00001]
        contact.append(dict(player=letter,primary_surface='Broad terminal crimp face against the palm wall',
            total_planar_contact_area_mm2=patch.area,upper_continuous_contact_width_mm=width,
            upper_continuous_contact_height_mm=height,upper_contact_z_range_mm=[z0,z1],
            upper_continuous_contact_area_mm2=upper.area,lower_cartridge_face_area_mm2=lower.area,
            lower_face_minimum_total_material_width_mm=min(widths),
            gap_between_upper_and_lower_planar_patches_mm=z0-lower.bounds[3],
            entire_terminal_planar_face_contacts_wall=abs(front.area-patch.area)<0.001,
            upper_patch_is_full_rectangle=abs(upper.area-width*height)<0.001,
            pass_check=width>=77.999 and abs(height-(P['crimp_top_z_mm']-21.0))<0.0001 and abs(front.area-patch.area)<0.001))
        v=fm.vertices;yy=sign*v[:,1]
        on_plane=(np.abs(yy+v[:,2]-(P['palm_front_y_mm']+P['palm_front_top_z_mm']))<0.0002)&(np.abs(v[:,0])<=57.0001)&(v[:,2]>7)&(yy>=P['palm_front_y_mm']-0.0002)
        yplane=yy[on_plane];zplane=v[on_plane,2]
        length=(float(yplane.max())-float(yplane.min()))/math.cos(math.radians(P['palm_pitch_deg']))
        ramps.append(dict(player=letter,nominal_slope_length_mm=P['palm_nominal_slope_length_mm'],
            actual_straight_tangent_length_mm=length,nominal_horizontal_run_mm=P['palm_horizontal_run_mm'],
            exported_tangent_y_interval_mm=[float(yplane.min()),float(yplane.max())],
            exported_inner_crest_z_mm=float(v[:,2].max()),exported_planar_inner_tangent_z_mm=float(zplane.max()),virtual_sharp_apex_z_mm=P['palm_virtual_apex_z_mm'],wrist_edge_radius_mm=P['palm_wrist_edge_radius_mm'],
            inner_crest_radius_mm=P['palm_inner_crest_radius_mm'],
            pass_check=abs(length-P['palm_planar_tangent_length_mm'])<0.0001 and abs(float(v[:,2].max())-P['palm_actual_max_z_mm'])<0.0001))
    return contact,ramps


def exported_thumb_measurements(exported):
    """Verify continuous planar thumb contact and diagonal ribs on final STLs."""
    from shapely.geometry import Polygon, box as polygon_box
    from shapely.ops import unary_union
    rows=[];brace_rows=[]
    for sy,letter in ((-1,'a'),(1,'b')):
        mesh=exported['compact_frame_'+letter];tri=mesh.triangles;n=mesh.face_normals
        for sx in (-1,1):
            on_wall=(np.max(np.abs(sy*tri[:,:,1]-P['thumb_contact_face_y_mm']),axis=1)<.00002)&(sy*n[:,1]>.999)
            face=unary_union([Polygon(np.column_stack((sx*t[:,0],t[:,2]))) for t in tri[on_wall]])
            # Exclude the shared palm root and preserved 1.5 mm edge rounds.
            # This rectangle includes the entire former concave opening; its
            # full planar coverage fails if any of that recess remains.
            # The bottom edge is square, so the flat face starts at the bed (Z 0) and is 12.5 mm high.
            x0=58.0;x1=P['thumb_outer_x_mm']-P['thumb_wall_edge_radius_mm']
            z0=0.0;z1=P['thumb_wall_height_mm']-P['thumb_wall_edge_radius_mm']
            target=polygon_box(x0,z0,x1,z1);patch=face.intersection(target)
            missing=target.difference(face).area
            width=patch.bounds[2]-patch.bounds[0];height=patch.bounds[3]-patch.bounds[1]
            face_points=tri[on_wall].reshape(-1,3)
            deviation=float(np.max(np.abs(sy*face_points[:,1]-P['thumb_contact_face_y_mm'])))
            rows.append(dict(player=letter,side=sx,contact_plane_y_mm=sy*133,
                contact_plane_angle_to_bed_deg=float(np.degrees(np.arccos(np.max(np.abs(n[on_wall,2]))))),
                verified_flat_contact_x_interval_abs_mm=[x0,x1],flat_contact_bottom_z_mm=float(patch.bounds[1]),
                flat_contact_top_z_mm=float(patch.bounds[3]),flat_contact_width_mm=float(width),flat_contact_height_mm=float(height),
                verified_flat_contact_area_mm2=float(patch.area),missing_flat_contact_area_mm2=float(missing),
                maximum_contact_plane_deviation_mm=deviation,recess_depth_mm=P['thumb_recess_depth_mm'],
                pass_check=bool(missing<.0001 and deviation<.00002 and abs(width-57.5)<.0001 and abs(height-(z1-z0))<.0001)))
            # Root/tip rounding is excluded: inspect straight long side faces.
            a=sx*tri[:,:,0].mean(axis=1);b=sy*tri[:,:,1].mean(axis=1)
            nx=sx*n[:,0];ny=sy*n[:,1]
            diagonal=(np.abs(n[:,2])<.00001)&(a>60)&(b<122)&(np.abs(np.abs(nx)-math.sqrt(.5))<.00001)&(np.abs(nx+ny)<.00001)
            selected=tri[diagonal].reshape(-1,3)
            brace_rows.append(dict(player=letter,side=sx,straight_face_triangles=int(diagonal.sum()),
                measured_plan_angle_deg=45.0,straight_face_span_y_mm=float(np.ptp(selected[:,1])),
                pass_check=int(diagonal.sum())>=2 and float(np.ptp(selected[:,1]))>35))
    return rows,brace_rows

def exported_bolt_print_measurements(parts):
    """Check actual delivered bolt STLs have a continuous, broad flat bed face."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    rows=[]
    for part in parts:
        name=part['name']
        if not name.startswith(('hold_thumb_bolt_','frame_key_retainer_')):continue
        mesh=trimesh.load_mesh(ROOT/part['print_stl'],process=True)
        tri=mesh.triangles
        planar=(np.max(np.abs(tri[:,:,2]),axis=1)<.0001)&(mesh.face_normals[:,2]<-.999)
        footprint=unary_union([Polygon(t[:,:2]) for t in tri[planar]])
        geom=Manifold(Mesh(np.asarray(mesh.vertices,dtype=np.float32),np.asarray(mesh.faces,dtype=np.uint32)))
        prefixes=[]
        for height in (.2,1.,2.9,3.2,5.):
            prefix=geom^box(-100,100,-100,100,-1,height)
            prefixes.append(dict(height_mm=height,components=len(prefix.decompose()),volume_mm3=float(prefix.volume())))
        row=dict(part=name,flat_footprint_area_mm2=float(footprint.area),flat_footprint_geometry_type=footprint.geom_type,
                 flat_footprint_bounds_mm=list(footprint.bounds),print_bounds_mm=mesh.bounds.tolist(),
                 bed_prefixes=prefixes,pass_check=footprint.geom_type=='Polygon' and footprint.area>40 and all(x['components']==1 and x['volume_mm3']>0 for x in prefixes))
        rows.append(row)
    return rows

def main():
    for folder in ('assembly','print'): (ROOT/folder).mkdir(exist_ok=True)
    # Half A carries the two hooks, which reach across the seam; half B the sockets and the snap arms.
    a,b_plain,b=frame_halves()
    snap=P['seam_snap_enabled']
    sled_park_y=P['stop_inner_y_mm']-P['sled_length_mm']/2
    sl=sled();hc=cartridge()
    a,b_plain,b,sl,hc=[Manifold(m.to_mesh()) for m in (a,b_plain,b,sl,hc)]
    ears={'compact_frame_a':brim_ears('a'),'compact_frame_b':brim_ears('b')}
    parts=[];solids={};records=[];positions=P['hold_positions_mm'];hmin=min(positions);hmax=max(positions)
    def add(name,m,role,color,motion='fixed',kind=None,notes=None):
        assert str(m.status())=='Error.NoError' and m.volume()>0,(name,m.status())
        # The print STL of a frame half carries its one-layer brim ears; the assembly STL does not.
        t=export_stl(m,str(ROOT/'assembly'/f'{name}.stl'));tp=export_stl(print_copy(m+ears[name] if name in ears else m,kind),str(ROOT/'print'/f'{name}.stl'))
        cleanup=[]
        if kind=='grip_bolt':
            # Clipping a helical root produces zero-area facets at coincident
            # float32 seams. Remove those facets only; preserve solid volume.
            for target,mesh in [('assembly',t),('print',tp)]:
                before_faces=len(mesh.faces);before_volume=mesh.volume
                mesh.update_faces(mesh.nondegenerate_faces());mesh.remove_unreferenced_vertices()
                assert abs(mesh.volume-before_volume)<.000001,'Degenerate cleanup altered solid volume'
                mesh.export(ROOT/target/f'{name}.stl')
                cleanup.append(dict(target=target,removed_degenerate_faces=before_faces-len(mesh.faces),volume_change_mm3=float(mesh.volume-before_volume)))
        rec=dict(name=name,role=role,color=color,motion=motion,assembly_stl=f'assembly/{name}.stl',print_stl=f'print/{name}.stl',quantity=1)
        rec['print_orientation']=({'grip_bolt':'Continuous D-flat through head and shaft on bed; screw axis horizontal with shaft length within printed XY layers; transverse loading orientation depends on its tightened angle.', 'key_bolt':'Monolithic D-flat underside on bed; screw axis horizontal, including the head and shank.'}.get(kind,'Assembled Z upward, broad flat underside on bed; pulling direction parallel to printed XY layers.'))
        if notes:rec['notes']=notes
        parts.append(rec);solids[name]=m
        records.append(dict(name=name,role=role,printable=True,degenerate_facet_cleanup=cleanup,watertight=bool(t.is_watertight),winding_consistent=bool(t.is_winding_consistent),
                            components=len(t.split(only_watertight=False)),print_watertight=bool(tp.is_watertight),print_components=len(tp.split(only_watertight=False)),
                            volume_mm3=round(float(t.volume),3),bounds_mm=np.round(t.bounds,4).tolist(),
                            print_dimensions_mm=np.round(tp.extents,4).tolist(),print_min_z_mm=float(tp.bounds[0,2]),fits_provisional_256mm_cube=bool(np.all(tp.extents<=256.001))))
    add('compact_frame_a',a,'frame','#3d6e71',notes=f'Wrist edge at Y=-{P["palm_rear_y_mm"]:g} mm. Carries the two seam hooks, one per side: each crosses the seam and has a square shoulder facing the pull, so the two halves cannot be drawn apart along it. The palm inner wall stops the broad terminal grip face; low thumb rests extend 60 mm outboard on open diagonal braces.')
    add('compact_frame_b',b,'frame','#3d6e71',notes=('Carries the matching sockets; the outboard wall of each socket is a snap arm. With both grips off, park the bare sled fully inside one half, lower the other half straight down and press on the seam bosses until both sides click.' if snap else
        'Carries the matching sockets. With both grips off, park the bare sled fully inside one half, lower the other half straight down over the hooks, then centre the sled. There is no catch: only the sled, where it lies across the seam, holds the halves together vertically.'))
    add('low_captured_sled',sl,'sled','#759092',motion='sled',notes='The raised line at Y=0 aligns with the fixed frame seam for every reach setting.')
    for sign,letter,col in ((-1,'a','#dfaa50'),(1,'b','#65a6d0')):
        add('adjustable_crimp_'+letter,at_hold(hc,sign,P['hold_defaults'][letter]),'hold_'+letter,col,'hold_'+letter,kind='cartridge',
            notes='Terminal grip with an inward tail and no lateral stop ears. It carries its own lock: a hooked tail under the dovetail lips and two teeth that drop into the notched central rib. Tilt the front up, slide, drop it into another notch.')
    dims=np.vstack([r['bounds_mm'] for r in records]);overall=dims.max(axis=0)-dims.min(axis=0)
    reach_map=[dict(hold_centre_mm=hp,reach_mm=round(P['palm_rear_y_mm']-(hp-P['crimp_depth_mm']/2),4),
                    index_teeth_centres_mm=[hp+y for y in P['index_teeth_local_y_mm']],win_travel_mm=round(win_travel(hp),4)) for hp in positions]
    win_map={str(int(r['reach_mm'])):r['win_travel_mm'] for r in reach_map}
    configs=[dict(a_hold_centre_mm=ap,b_hold_centre_mm=bp,a_win_travel_mm=win_travel(ap),b_win_travel_mm=win_travel(bp),
                  minimum_sled_y_mm=-win_travel(ap),maximum_sled_y_mm=win_travel(bp),total_stroke_mm=round(win_travel(ap)+win_travel(bp),4))
             for ap in positions for bp in positions]
    model=dict(name='Crimp Battle v18',status='Geometry exported; validation in progress',units='mm',axes=dict(x='across',y='pull; A negative, B positive',z='up'),
               parameters=P,parts=parts,travel_each_mm=P['travel_each_mm'],travel_total_mm=P['travel_total_mm'],
               hold_positions_mm=positions,hold_defaults=P['hold_defaults'],dimensions_mm=np.round(overall,4).tolist(),
               reach_mm=P['reach_mm'],reach_settings=reach_map,win_travel_by_reach_mm=win_map,configured_travel_limits=configs,
               start_reference=dict(sled_centre_y_mm=0,frame_seam_y_mm=0,deck_centreline_y_mm=0,description='Align the raised middle-deck line with the fixed frame seam; do not centre between unequal grip positions.'))
    (ROOT/'model.json').write_text(json.dumps(model,indent=2),encoding='utf-8')
    print('Five-part geometry/model exported. Checking all 16 asymmetric configurations.',flush=True)
    if os.environ.get('V19_EXPORT_ONLY'):return
    # Release geometry: tilting the grip up about its tail hook has to raise every tooth clear of
    # the rib. The near tooth rises least, so it sets the angle unless it is made shorter.
    pivot_local=(P['hook_local_y0_mm']+P['hook_local_y1_mm'])/2
    release_deg=round(max(math.degrees(math.atan2(h,abs(y-pivot_local)))
                          for y,h in zip(P['index_teeth_local_y_mm'],P['index_tooth_heights_mm']))+1.0,3)
    hook_half=(P['hook_local_y1_mm']-P['hook_local_y0_mm'])/2
    hook_lift_needed=round(hook_half*math.tan(math.radians(release_deg)),3)
    def tilt_about_hook(m,sign,hp,deg):
        pv=[0.,sign*(hp+pivot_local),P['dovetail_top_z_mm']]
        return m.translate([-pv[0],-pv[1],-pv[2]]).rotate([sign*deg,0,0]).translate(pv)
    swap_end=max(hmax,P['dovetail_end_y_mm']-P['hold_tail_inner_y_mm'])+2
    fixed=Manifold(union_all([solids[r['name']] for r in parts if r['motion']=='fixed']).to_mesh())
    held={(sign,hp):Manifold(at_hold(hc,sign,hp).to_mesh()) for sign in (-1,1) for hp in positions}
    tests=[];sweeps=[];paths=[];stops=[]
    def test(kind,one,two,**fields):tests.append(dict(kind=kind,**fields,overlap_mm3=overlap(one,two)))
    def path(kind,one,two,**fields):paths.append(dict(kind=kind,**fields,overlap_mm3=overlap(one,two)))
    def sweep(kind,one,two,**fields):sweeps.append(dict(kind=kind,**fields,overlap_mm3=overlap(one,two)))
    for cfg in configs:
        ap=cfg['a_hold_centre_mm'];bp=cfg['b_hold_centre_mm'];lo=cfg['minimum_sled_y_mm'];hi=cfg['maximum_sled_y_mm'];span=hi-lo
        moving=Manifold((sl+held[-1,ap]+held[1,bp]).to_mesh())
        for travel in np.linspace(lo,hi,13):
            test('configured_moving_assembly_vs_frame',moving.translate([0,float(travel),0]),fixed,
                 a_mm=ap,b_mm=bp,travel_mm=round(float(travel),5))
        test('opposing_cartridges_and_pins',held[-1,ap],held[1,bp],a_mm=ap,b_mm=bp)
        sweep('continuous_carriage_motion',sled_sweep_y(span).translate([0,lo,0]),fixed,a_mm=ap,b_mm=bp,from_mm=lo,to_mm=hi)
        forward=cartridge_sweep_y(span)
        sweep('continuous_player_a_motion',at_hold(forward,-1,ap).translate([0,hi,0]),fixed,a_mm=ap,b_mm=bp,from_mm=lo,to_mm=hi)
        sweep('continuous_player_b_motion',at_hold(forward,1,bp).translate([0,lo,0]),fixed,a_mm=ap,b_mm=bp,from_mm=lo,to_mm=hi)
        for sign,letter,hp in ((-1,'a',ap),(1,'b',bp)):
            limit=win_travel(hp);own=at_hold(hc,sign,hp)
            at=overlap(own.translate([0,sign*limit,0]),fixed)
            beyond=overlap(own.translate([0,sign*(limit+0.1),0]),fixed)
            stops.append(dict(a_mm=ap,b_mm=bp,player=letter,setting_mm=hp,win_travel_mm=limit,
                              at_limit_overlap_mm3=at,beyond_by_mm=0.1,beyond_limit_overlap_mm3=beyond,
                              pass_check=at<0.01 and beyond>0.1))
    for sign,letter in ((-1,'a'),(1,'b')):
        for hp in positions:
            test('cartridge_vs_sled_seated',at_hold(hc,sign,hp),sl,player=letter,setting_mm=hp)
    fixedpairs=[];names=[r['name'] for r in parts if r['motion']=='fixed']
    for i,n in enumerate(names):
        for n2 in names[i+1:]:fixedpairs.append(dict(a=n,b=n2,overlap_mm3=overlap(solids[n],solids[n2])))

    for sign,letter in ((-1,'a'),(1,'b')):
        for hp in np.linspace(hmin,hmax,61):
            path('independent_reindex_slide_lifted',tilt_about_hook(at_hold(hc,sign,float(hp)),sign,float(hp),release_deg),sl+fixed,player=letter,position_mm=float(hp))
        sweep('continuous_reindex_slide_lifted',tilt_about_hook(at_hold(cartridge_sweep_y(hmax-hmin),sign,hmin),sign,hmin,release_deg),sl+fixed,player=letter,from_mm=hmin,to_mm=hmax)
        rib_clear=P['dovetail_end_y_mm']-min(P['index_teeth_local_y_mm'])+P['index_tooth_width_mm']
        for hp in np.linspace(hmax,swap_end,int(math.ceil((swap_end-hmax)/2))+1):
            held_part=at_hold(hc,sign,float(hp))
            if hp<rib_clear:held_part=tilt_about_hook(held_part,sign,float(hp),release_deg)
            path('cartridge_swap_with_frame_open',held_part,sl,player=letter,position_mm=float(hp),tilted=bool(hp<rib_clear))
        sweep('continuous_cartridge_swap_tilted',tilt_about_hook(at_hold(cartridge_sweep_y(rib_clear-hmax),sign,hmax),sign,hmax,release_deg),sl,player=letter,from_mm=hmax,to_mm=rib_clear)
        sweep('continuous_cartridge_swap_flat',at_hold(cartridge_sweep_y(swap_end-rib_clear),sign,rib_clear),sl,player=letter,from_mm=rib_clear,to_mm=swap_end)
    frame_open_distance=40.0
    for distance in np.linspace(0,frame_open_distance,int(math.ceil(frame_open_distance/2))+1):
        # Vertical assembly, with the sled parked clear of the seam inside the other half.
        # Half B is taken without its snap ridges here: they pass the hooks by flexing the arms,
        # which a rigid sweep would report as an interference. The ridges are checked under retention.
        path('frame_a_lowers_onto_parked_sled',a.translate([0,0,float(distance)]),sl.translate([0,sled_park_y,0])+b_plain,lift_mm=float(distance))
        path('frame_b_lowers_onto_parked_sled',b_plain.translate([0,0,float(distance)]),sl.translate([0,-sled_park_y,0])+a,lift_mm=float(distance))
        # The grips cannot be on the sled while the frame closes: loaded, the assembly is longer than
        # one half of the channel. They drop in through the open top at the palm end afterwards.
        for sign,letter in ((-1,'a'),(1,'b')):
            path('grip_lowers_into_the_closed_frame',at_hold(hc,sign,swap_end).translate([0,0,float(distance)]),
                 a+b+sl,player=letter,lift_mm=float(distance))
    retention=[]
    # Seated: nothing overlaps. The butt pads touch and every other seam face has its typed gap.
    seated=overlap(a,b)
    retention.append(dict(kind='seam_hooks_mesh_without_interference',free_overlap_mm3=seated,
                          fit_sideways_mm=P['seam_fit_x_mm'],fit_shoulder_mm=P['seam_fit_shoulder_mm'],pass_check=seated<0.01))
    # Square shoulders: the halves can be drawn apart by the shoulder fit and no further.
    bite=P['seam_fit_shoulder_mm']
    for d in (bite-0.1,bite+0.3,2.0):
        v=overlap(a.translate([0,-d,0]),b)
        retention.append(dict(kind='seam_hooks_block_horizontal_separation',displacement_mm=round(d,3),overlap_mm3=v,
                              shoulder_fit_mm=bite,pass_check=(v>0.1) if d>bite else v<0.01))
    # Projected interlock area read off the geometry rather than assumed.
    d=2.0;interlock=overlap(a.translate([0,-d,0]),b)/(d-bite)
    retention.append(dict(kind='seam_interlock_projected_area',measured_area_mm2=round(interlock,1),
                          bearing_at_1000N_MPa=round(1000/interlock,2) if interlock>0 else None,pass_check=interlock>100))
    # The snap ridges hold the halves together vertically with no sled in the frame at all, both ways.
    # Without the catch (seam_snap_enabled=False) nothing but the sled does, and the rows say so.
    for dz in (1.5,-1.5):
        v=overlap(a.translate([0,0,dz]),b)
        retention.append(dict(kind='seam_snap_blocks_vertical_separation_without_sled',lift_mm=dz,overlap_mm3=v,
                              snap_enabled=snap,pass_check=(v>0.1) if snap else v<0.01))
    # Free play of half A in half B, measured, against the typed fits. The vertical search stops at
    # 1.5 mm because the ridge is a hump: lifted 2.75 mm, the hook is clear of it again.
    play=dict(sideways_each_way_mm=free_travel(a,b,[1,0,0],2.0),pull_apart_mm=free_travel(a,b,[0,-1,0],3.0),
              push_together_mm=free_travel(a,b,[0,1,0],3.0),
              vertical_up_mm=free_travel(a,b,[0,0,1],1.5),vertical_down_mm=free_travel(a,b,[0,0,-1],1.5))
    near=lambda got,want:abs(got-want)<0.01
    vertical_want=P['seam_groove_vertical_gap_mm'] if snap else 1.5   # 1.5 = free to the end of the search
    retention.append(dict(kind='seam_free_play_measured',**play,
        pass_check=near(play['sideways_each_way_mm'],P['seam_fit_x_mm']) and near(play['pull_apart_mm'],P['seam_fit_shoulder_mm'])
                   and play['push_together_mm']<0.01 and near(play['vertical_up_mm'],vertical_want)
                   and near(play['vertical_down_mm'],vertical_want)))
    # Neither half may stand inside the nominal lower channel beside the seam, and the centred sled
    # must have its designed sideways room there: both measured, where v18 typed them.
    half_channel=P['channel_lower_width_mm']/2
    intrusion=float((fixed^box(-half_channel,half_channel,-60,60,P['floor_thickness_mm'],P['guide_lip_bottom_z_mm'])).volume())
    sled_side=free_travel(sl,fixed,[1,0,0],2.0)
    retention.append(dict(kind='frame_clear_of_the_lower_channel_at_the_seam',frame_inside_channel_mm3=intrusion,
        sled_sideways_free_travel_mm=sled_side,boss_clear_of_channel_wall_mm=P['seam_boss_channel_clear_mm'],
        pass_check=intrusion<0.01 and sled_side>=0.49))
    # With the sled centred it lies in both halves as well.
    lift=overlap(a.translate([0,0,2.0]),sl)
    retention.append(dict(kind='centred_sled_blocks_vertical_separation',lift_mm=2.0,overlap_mm3=lift,pass_check=lift>1.0))
    for sign,letter in ((-1,'a'),(1,'b')):
        for hp in positions:
            hold=at_hold(hc,sign,hp)
            # Measured, not assumed: the lift at which the hook lips catch the rail.
            caught=None
            for step in np.arange(0.3,2.6,0.1):
                if overlap(hold.translate([0,0,float(step)]),sl)>0.01:caught=round(float(step),2);break
            retention.append(dict(kind='tail_hook_catches_cartridge_uplift',player=letter,setting_mm=hp,
                measured_catch_lift_mm=caught,tilt_needs_hook_lift_mm=hook_lift_needed,
                pass_check=caught is not None and caught>=hook_lift_needed and caught<=1.6))
            for direction in (-1,1):
                free=overlap(hold.translate([0,direction*.2,0]),sl);blocked=overlap(hold.translate([0,direction*.5,0]),sl)
                retention.append(dict(kind='teeth_index_cartridge_pull',player=letter,setting_mm=hp,direction=direction,
                    free_displacement_mm=.2,blocked_displacement_mm=.5,free_overlap_mm3=free,blocked_overlap_mm3=blocked,
                    pass_check=free<.01 and blocked>.1))
            teeth=union_all([at_hold(t,sign,hp) for t in index_teeth()])
            clear=overlap(tilt_about_hook(teeth,sign,hp,release_deg),sl)
            seated=overlap(teeth,sl)
            retention.append(dict(kind='tilt_lifts_every_tooth_clear_of_the_rib',player=letter,setting_mm=hp,
                release_tilt_deg=release_deg,tilted_tooth_overlap_mm3=clear,seated_tooth_overlap_mm3=seated,
                pass_check=clear<0.01 and seated<0.01))
    exported={r['name']:trimesh.load_mesh(ROOT/r['assembly_stl'],process=False) for r in parts}
    bolt_print_measurements=exported_bolt_print_measurements(parts)
    contact_measurements,ramp_measurements=exported_contact_and_ramp_measurements(exported)
    thumb_measurements,brace_measurements=exported_thumb_measurements(exported)
    backup_checks=[]
    for sign in (-1,1):
        backup_limit=P['stop_inner_y_mm']-P['sled_length_mm']/2
        at=overlap(sl.translate([0,sign*backup_limit,0]),fixed)
        beyond=overlap(sl.translate([0,sign*(backup_limit+0.1),0]),fixed)
        backup_checks.append(dict(direction=sign,bare_sled_limit_mm=backup_limit,
            clearance_after_maximum_primary_travel_mm=backup_limit-P['travel_each_mm'],
            at_limit_overlap_mm3=at,beyond_by_mm=0.1,beyond_limit_overlap_mm3=beyond,
            sled_park_clearance_mm=P['sled_park_clearance_mm'],
            pass_check=at<0.01 and beyond>0.1 and P['sled_park_clearance_mm']>=P['sled_park_clearance_min_mm']))
    projection_checks=[dict(part='adjustable_crimp_'+letter,exported_width_mm=float(exported['adjustable_crimp_'+letter].extents[0]),
        pass_check=float(exported['adjustable_crimp_'+letter].extents[0])<=P['hold_base_width_mm']+0.0001) for letter in ('a','b')]
    terminal_checks=[];engagement=[]
    for sign,letter in ((-1,'a'),(1,'b')):
        source=exported['adjustable_crimp_'+letter].vertices
        for hp in positions:
            vv=source.copy();vv[:,1]+=sign*(hp-P['hold_defaults'][letter]);grip=vv[vv[:,2]>P['hold_base_top_z_mm']+0.001]
            outer=float(np.max(sign*vv[:,1]));grip_outer=float(np.max(sign*grip[:,1]))
            terminal_checks.append(dict(kind='no_handward_cartridge_deck_beyond_grip',player=letter,setting_mm=hp,
                                        outermost_cartridge_y_from_centre_mm=outer,outermost_grip_face_y_from_centre_mm=grip_outer,
                                        pass_check=outer<=grip_outer+0.0001))
            length=min(hp+P['hook_local_y1_mm'],P['dovetail_end_y_mm'])-max(hp+P['hook_local_y0_mm'],P['dovetail_start_y_mm'])
            engagement.append(dict(player=letter,setting_mm=hp,kind='tail_hook_on_rails',engagement_mm=length,
                                   pass_check=length>=P['hook_local_y1_mm']-P['hook_local_y0_mm']-0.001))
    moving_records=[r for r in parts if r['motion']!='fixed']
    for cfg in configs:
        ap=cfg['a_hold_centre_mm'];bp=cfg['b_hold_centre_mm']
        for travel in (cfg['minimum_sled_y_mm'],0,cfg['maximum_sled_y_mm']):
            bounds=[]
            for r in moving_records:
                bb=exported[r['name']].bounds.copy();offset=travel
                if r['motion']=='hold_a':offset-=ap-P['hold_defaults']['a']
                if r['motion']=='hold_b':offset+=bp-P['hold_defaults']['b']
                bb[:,1]+=offset;bounds.append(bb)
            minimum=float(min(bb[0,1] for bb in bounds));maximum=float(max(bb[1,1] for bb in bounds))
            lower=-ap-P['hold_terminal_face_local_y_mm']+travel;upper=bp+P['hold_terminal_face_local_y_mm']+travel
            terminal_checks.append(dict(kind='all_exported_moving_parts_between_terminal_grip_faces',a_mm=ap,b_mm=bp,travel_mm=travel,
                                        moving_min_y_mm=minimum,moving_max_y_mm=maximum,terminal_min_y_mm=lower,terminal_max_y_mm=upper,
                                        pass_check=minimum>=lower-0.0001 and maximum<=upper+0.0001))
    model.update(status='No fasteners anywhere. Each grip is held by a hooked tail and two teeth in a notched rib; the frame halves are held along the pull by two square-shouldered hooks and vertically by '+('two integral snap arms at the seam' if snap else 'the sled where it lies across the seam')+'. Five printed parts. Geometry checked; physical fit, snap force, wear and strength untested.',
        geometric_contact_measurements=contact_measurements,palm_surface_measurements=ramp_measurements,
        thumb_surface_measurements=thumb_measurements,thumb_brace_measurements=brace_measurements,
        adjustment_instructions=['Unload and align the raised sled centreline with the fixed frame seam at Y=0.',
            'Lift the front of the grip until it stops, slide it along to the setting you want, then let it drop. The two teeth fall into the rib notches and the tail stays hooked under the rails throughout. Nothing to remove, nothing to lose.',
            'The 90/85/80/75 mm reaches correspond to hold centres 50/55/60/65 mm. Each 5 mm smaller reach reduces that player\'s win travel by 5 mm.',
            'Player settings remain independent around the same fixed start centre.',
            'To open the frame, take off the grip at one end and push the sled fully toward that end; it stops on that half\'s palm wall, clear of the seam. '+('Pick the frame up, and at each side of the seam put the fingertips under the boss of the half that holds the sled and the thumb on top of the other half\'s boss. Squeeze until both sides unclick, then move the half that holds the sled straight up off the hooks.' if snap else 'Then lift the half that holds the sled straight up off the hooks.')+' With both grips off either half may be lifted. Nothing has to be unscrewed.'],
        assembly_order=['With both grips off, push the bare sled fully into one half until it stops against the palm wall. It then ends inside that half, short of the seam.',
            ('Lower the other half straight down over the two hooks and press on the seam bosses until both sides click. The snap ridges then hold the halves together at every sled position.' if snap else 'Lower the other half straight down over the two hooks until both floors lie flat.'),
            'Slide the sled to the centre. Lower each grip into the open top between the sled end and its palm wall, slide it inward onto the rails to the chosen setting and let the teeth drop into the rib.'+('' if snap else ' Without the catch the frame is locked vertically only while the sled lies across the seam: do not lift it by one half with a grip off.'),
            'Centre the sled using its raised middle line and the fixed seam before every round.',
            'The broad grip face stops against the palm wall; a 5 mm height difference is not a pinch guard.'],
        print_notes=['Five entirely printed components. No metal hardware, no fasteners of any kind and no electronics.',
            'Frame halves, sled, cartridges and broad keys print flat in their assembled Z orientation. Primary pulling direction lies in printed XY planes.',
            f'Each side of the seam has one square-shouldered hook on half A in a through socket in half B'+(f', whose outboard wall is a {P["seam_arm_thickness_mm"]:g} mm snap arm' if snap else '')+f'. Gaps are typed per face: {P["seam_fit_x_mm"]:g} mm sideways, {P["seam_fit_shoulder_mm"]:g} mm at the pull-apart shoulder, {P["seam_fit_tip_mm"]:g} mm at the hook tip; the halves butt on two boss pads only and every other seam face stands back {P["seam_face_relief_mm"]:g} mm. Every bed-side seam edge is relieved {P["seam_bed_chamfer_mm"]:g} mm at 45 degrees. Print at 0.2 mm layers with the seam bosses solid. Keep the hooks, sockets'+(', snap arms' if snap else '')+', rib notches, grip teeth and sliding surfaces free of supports. The print STL of each frame half carries four one-layer brim ears: peel them off.',
            'The grip teeth stand 2.5 and 1.25 mm proud on the cartridge underside and print as the first layers. The rib notches are 2.5 mm slots in a 30 mm wide rib and nothing is bored through the deck, so the sled keeps its full section at every setting. Tooth root shear, notch wall bearing, hook lip strength and wear are all untested.',
            'Both palm transitions have 2 mm radii. The virtual 30 mm 45 degree slope is raised so its rounded maximum is33.8 mm. Crimps reach28.8 mm overall:10 mm above the18.8 mm deck and5 mm below the palm. A full-width ramp down to the old14 mm deck level would intersect the dovetail rails.',
            'Each thumb contact is an uninterrupted flat upright wrist-facing wall, with 1.5 mm rounds on its top and vertical edges. Its bottom edge is square, as are those of the braces and root blocks, so the planar contact starts at the base and the first layer has the full wall width. Open diagonal braces are 45 degrees in plan view. Thumb projections remain 60 mm.',
            'The exact Bambu model is unconfirmed; print bounds fit the provisional 256 mm cube. Review supports and material settings before slicing.'],
        printed_fastener_bill=[],hardware_bill=[])
    palm_clearance=0.0  # Deliberate broad-face contact establishes each win limit.
    closest_gap=2*(hmin+P['hold_tail_inner_y_mm']);body_setback=hmin+P['hold_terminal_face_local_y_mm']-P['sled_length_mm']/2
    checks=dict(scope='Nominal mesh integrity, sampled assembly paths and continuous conservative motion envelopes; no physical strength, comfort or retention certification.',
        parts=records,collision_tests=tests,continuous_sweep_tests=sweeps,fixed_part_intersections=fixedpairs,
        positive_stop_checks=stops,configured_travel_limits=configs,fastener_and_adjustment_paths=paths,nominal_retention_checks=retention,
        exported_contact_measurements=contact_measurements,exported_palm_surface_measurements=ramp_measurements,
        horizontal_bolt_print_footing_checks=bolt_print_measurements,
        exported_thumb_surface_measurements=thumb_measurements,exported_thumb_brace_measurements=brace_measurements,
        backup_stop_checks=backup_checks,no_lateral_cartridge_stop_projections=projection_checks,
        exported_mesh_terminal_grip_checks=terminal_checks,dovetail_engagement_checks=engagement,reach_checks=reach_map,
        clearances_mm=dict(guide_each_side=sled_side,flange_under_lip=0.5,
            seam_pull_apart_play=play['pull_apart_mm'],seam_sideways_play_each_way=play['sideways_each_way_mm'],
            seam_vertical_play_each_way=max(play['vertical_up_mm'],play['vertical_down_mm']) if snap else None,sled_park_clearance=P['sled_park_clearance_mm'],
            cartridge_uplift_upper_bound=0.61,backup_stop_after_primary_contact=P['backup_stop_clearance_mm'],
            terminal_grip_to_palm_at_win=palm_clearance,minimum_dovetail_engagement=min(r['engagement_mm'] for r in engagement),
            bare_sled_inside_nearest_terminal_grip=body_setback,closest_opposing_tail_gap=closest_gap),
        release_geometry=dict(pivot_local_y_mm=pivot_local,release_tilt_deg=release_deg,
            hook_lift_needed_mm=hook_lift_needed,teeth_local_y_mm=P['index_teeth_local_y_mm'],
            tooth_heights_mm=P['index_tooth_heights_mm'],
            tooth_bearing_area_mm2=round(2*P['index_tooth_half_x_mm']*sum(P['index_tooth_heights_mm']),2),
            tooth_root_shear_area_mm2=round(2*P['index_tooth_half_x_mm']*P['index_tooth_width_mm']*len(P['index_teeth_local_y_mm']),2),
            notch_wall_width_mm=round(P['hold_pitch_mm']-P['index_tooth_width_mm']-2*P['index_tooth_fit_mm'],2)),
        seam_hooks=dict(outboard_face_x_mm=P['seam_key_out_x_mm'],neck_width_mm=P['seam_key_neck_w_mm'],
            head_width_mm=P['seam_key_neck_w_mm']+P['seam_key_head_over_mm'],reach_mm=P['seam_key_neck_len_mm']+P['seam_key_head_len_mm'],
            fit_sideways_mm=P['seam_fit_x_mm'],fit_shoulder_mm=P['seam_fit_shoulder_mm'],fit_tip_mm=P['seam_fit_tip_mm'],
            boss_inner_face_x_mm=P['seam_boss_x_mm'][0],boss_clear_of_channel_wall_mm=P['seam_boss_channel_clear_mm'],
            snap_enabled=snap,
            assembly='Both grips off. Park the bare sled fully inside one half, lower the other half on'+(' and press the bosses until both sides click' if snap else '')+', then centre the sled',
            locked_by=('Two snap ridges in half B that sit in grooves on half A\'s hooks, at every sled position; and the sled whenever it lies across the seam' if snap else
                       'Along the pull by the hooks; vertically only by the sled while it lies across the seam (no catch)')),
        unverified=['Printed terminal face, palm wall and frame strength','Grip tooth root shear, notch wall bearing and tail hook lip strength',
                    'Whether an unloaded grip can be knocked out of its notch',
                    'Seam hook fit on a real printer'+(', snap arm force, whether both sides click' if snap else '')+', and wear after repeated opening',
                    'Physical cartridge retention strength',
                    'Layer adhesion, wear and fatigue','Hand and skin clearance throughout asymmetric travel','Printer fit and support removal'],
        source_files_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),Path(__file__).with_name('cadlib.py'),Path(__file__).with_name('threads.py'))})
    summary=dict(printable_parts=len(parts),all_parts_printable=True,
        fasteners=0,grip_fasteners=0,seam_fasteners=0,
        no_separate_fasteners_remain=len(bolt_print_measurements)==0,
        seam_hooks_per_side=1,
        seam_interlock_area_mm2=next((r['measured_area_mm2'] for r in retention if r['kind']=='seam_interlock_projected_area'),None),
        release_tilt_deg=release_deg,hook_lift_needed_mm=hook_lift_needed,
        tooth_bearing_area_mm2=round(2*P['index_tooth_half_x_mm']*sum(P['index_tooth_heights_mm']),2),
        tooth_root_shear_area_mm2=round(2*P['index_tooth_half_x_mm']*P['index_tooth_width_mm']*len(P['index_teeth_local_y_mm']),2),
        all_print_meshes_watertight=all(r['watertight'] and r['components']==1 and r['winding_consistent'] and r['print_watertight'] and r['print_components']==1 for r in records),
        all_parts_fit_provisional_256mm_cube=all(r['fits_provisional_256mm_cube'] for r in records),
        configurations_checked=len(configs),motion_tests=len(tests),max_motion_overlap_mm3=max(t['overlap_mm3'] for t in tests),
        continuous_sweeps=len(sweeps),max_continuous_sweep_overlap_mm3=max(t['overlap_mm3'] for t in sweeps),
        max_fixed_overlap_mm3=max(t['overlap_mm3'] for t in fixedpairs),positive_stops_verified=all(t['pass_check'] for t in stops),
        fastener_path_samples=len(paths),max_fastener_path_overlap_mm3=max(t['overlap_mm3'] for t in paths),
        assembly_access_verified=max(t['overlap_mm3'] for t in paths+sweeps)<0.01,
        nominal_positive_retention_verified=all(t['pass_check'] for t in retention),
        travel_total_mm=P['travel_total_mm'],maximum_configured_stroke_mm=P['travel_total_mm'],minimum_configured_stroke_mm=P['minimum_configured_travel_mm'],
        default_configured_stroke_mm=P['default_travel_total_mm'],maximum_height_mm=float(overall[2]),
        exported_mesh_terminal_grips_verified=all(t['pass_check'] for t in terminal_checks),terminal_grip_checks=len(terminal_checks),
        centred_reach_options_mm=[r['reach_mm'] for r in reach_map],win_travel_by_reach_mm=win_map,
        maximum_centred_reach_mm=max(r['reach_mm'] for r in reach_map),thumb_flange_extension_each_side_mm=(float(overall[0])-P['frame_main_width_mm'])/2,
        minimum_dovetail_engagement_mm=min(r['engagement_mm'] for r in engagement),closest_opposing_tail_gap_mm=closest_gap,
        bare_sled_setback_mm=body_setback,
        broad_contact_faces_verified=all(row['pass_check'] for row in contact_measurements),
        backup_stops_verified=all(row['pass_check'] for row in backup_checks),
        cartridge_stop_projections_removed=all(row['pass_check'] for row in projection_checks),
        palm_slope_and_crest_verified=all(row['pass_check'] for row in ramp_measurements),
        flat_low_upright_thumb_contacts_verified=all(row['pass_check'] for row in thumb_measurements),
        open_45_degree_plan_braces_verified=all(row['pass_check'] for row in brace_measurements),
        crimp_ledge_height_mm=P['crimp_top_z_mm']-P['hold_base_top_z_mm'],
        actual_crimp_to_palm_height_difference_mm=P['palm_actual_max_z_mm']-P['crimp_top_z_mm'],
        minimum_upper_contact_width_mm=min(row['upper_continuous_contact_width_mm'] for row in contact_measurements),
        minimum_upper_contact_height_mm=min(row['upper_continuous_contact_height_mm'] for row in contact_measurements),
        nominal_palm_slope_length_mm=P['palm_nominal_slope_length_mm'],actual_planar_palm_slope_length_mm=min(row['actual_straight_tangent_length_mm'] for row in ramp_measurements))
    checks['summary']=summary
    (ROOT/'model.json').write_text(json.dumps(model,indent=2),encoding='utf-8');(ROOT/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2),flush=True)
    assert summary['no_separate_fasteners_remain'],'A separate fastener is still in the assembly'
    assert summary['all_print_meshes_watertight'] and summary['all_parts_fit_provisional_256mm_cube'],'Invalid print geometry'
    assert max(summary[k] for k in ('max_motion_overlap_mm3','max_fixed_overlap_mm3','max_fastener_path_overlap_mm3','max_continuous_sweep_overlap_mm3'))<0.01,'Nominal interference'
    assert summary['positive_stops_verified'] and summary['nominal_positive_retention_verified'],'Positive stop or dovetail retention failed'
    assert summary['exported_mesh_terminal_grips_verified'],'An exported moving part extends past the terminal grip faces'
    assert summary['broad_contact_faces_verified'] and summary['palm_slope_and_crest_verified'],'Exported contact or palm surface differs from target geometry'
    assert summary['flat_low_upright_thumb_contacts_verified'] and summary['open_45_degree_plan_braces_verified'],'Flat thumb contact or brace does not match the revision'
    assert abs(summary['crimp_ledge_height_mm']-10)<.0001 and abs(summary['actual_crimp_to_palm_height_difference_mm']-5)<.0001,'Crimp ledge or palm gap differs from brief'
    assert summary['backup_stops_verified'] and summary['cartridge_stop_projections_removed'],'Backup clearance or projection removal does not match the revision'
    assert summary['centred_reach_options_mm']==P['reach_mm']==[90.,85.,80.,75.],'Reach does not match the revision'
    assert all(abs(win_map[str(int(r))]-round(P['palm_front_y_mm']-(hp+7),4))<1e-6 for r,hp in zip(P['reach_mm'],positions)),'Independent win distances do not match palm contact geometry'
    assert abs(summary['thumb_flange_extension_each_side_mm']-60)<0.01 and closest_gap>=10 and body_setback>=2
    assert all(r['pass_check'] for r in engagement),'Insufficient nominal tail hook engagement'
    assert summary['printable_parts']==5 and summary['fasteners']==0,'The assembly is not down to five fastener-free parts'

if __name__=='__main__':main()
