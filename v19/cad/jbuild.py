# jbuild.py: the judge's build of the v19 sled and grip (sled_grips_judge).
# Stand-alone: uses only cadlib.py (a copy of v18's). Run by path. The functions use build.py's helper names
# (rr, end, at_hold, P) and parameter names, so they can be pasted into build.py as they are.
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from manifold3d import Manifold
from cadlib import box,rrect,rrect_pts,prism_x,prism_y,prism_z,union_all,fillet_pts,export_stl

P={
 # ---- values the frame owns (frame_seam_judge); used here for the proxy and the checks
 'palm_front_y_mm':111.787,'floor_thickness_mm':5.0,'guide_top_z_mm':16.0,
 'channel_lower_width_mm':92.738,'channel_upper_width_mm':82.545,
 'guide_lip_bottom_z_mm':7.4,                       # v18 9.9: now the foot of the 45 degree lip underside
 # ---- existing build.py names, v19 values
 'sled_length_mm':110.0,'sled_base_width_mm':91.738,'sled_bottom_z_mm':5.4,
 'sled_deck_top_z_mm':11.2,                          # v18 11.0
 'hold_base_width_mm':80.0,'hold_base_bottom_z_mm':11.2,
 'hold_base_top_z_mm':20.8,                          # v18 18.8
 'hold_tail_inner_y_mm':-45.0,
 'crimp_width_mm':88.0,'crimp_top_z_mm':30.8,        # v18 78.0, 28.8
 'hold_positions_mm':[50,55,60,65],
 'dovetail_top_z_mm':17.6,'index_rib_top_z_mm':17.6, # v18 15.5, 15.0
 'index_notch_floor_z_mm':15.8,                      # v18 13.0
 'index_channel_roof_z_mm':18.2,'hook_roof_z_mm':18.2, # v18 16.0, 16.6
 # ---- names hands_table introduced
 'stop_nose_local_y_mm':32.0,'deck_chamfer_mm':0.8,'rib_end_y_mm':55.0,'centre_mark_half_x_mm':40.27,
 'crimp_end_plan_radius_mm':3.0,'crimp_end_top_radius_mm':2.0,
 # ---- new, sled_grips judge
 'v19_bed_relief_mm':0.4,
 'v19_flange_edge_top_z_mm':7.334,'v19_flange_bevel_top_x_mm':42.0,
 'v19_rail_x_mm':29.0,'v19_rail_neck_half_mm':4.8,'v19_rail_head_half_mm':7.0,
 'v19_rib_neck_half_mm':12.8,'v19_rib_head_half_mm':15.0,'v19_rail_flank_z_mm':[12.0,14.2],
 'v19_rail_end_y_mm':54.0,'v19_rail_end_chamfer_mm':1.0,
 'v19_tooth_face_local_y_mm':[-15.0,-20.0,-25.0],'v19_tooth_tip_mm':1.2,'v19_tooth_tip_z_mm':16.6,
 'v19_tooth_back_slope':2.0,'v19_tooth_root_fill_mm':0.3,
 'v19_fit_loaded_mm':0.35,'v19_fit_back_mm':0.40,'v19_notch_fill_mm':0.4,
 'v19_groove_half_mm':7.4,'v19_channel_half_mm':15.4,'v19_slot_local_y_mm':[-46.0,8.0],
 'v19_lip_out_mm':1.4,'v19_lip_local_y_mm':[-45.0,-40.0,-34.0],'v19_lip_free_lift_mm':[0.9,1.7],
 'v19_nose_chamfer_mm':3.0,'v19_corner_fill_mm':0.4,'v19_centre_mark_mm':[1.2,0.4],
}
assert P['dovetail_top_z_mm']==P['index_rib_top_z_mm'] and P['index_channel_roof_z_mm']==P['hook_roof_z_mm']

def rr(w,l,r,z0,z1,x=0,y=0):
    return rrect(w,l,r,cx=x,cy=y).extrude(z1-z0).translate([0,0,z0])
def end(m,sign): return m if sign>0 else m.rotate([0,0,180])
def at_hold(m,sign,hp): return end(m.translate([0,hp,0]),sign)
def win_travel(hp): return P['palm_front_y_mm']-(hp+P['stop_nose_local_y_mm'])

# ---------------------------------------------------------------- sled
def sled_body():
    """Flange with a 0.4 x 45 bed relief all round, a vertical edge to Z 7.334 and a 45 degree bevel to the deck."""
    L=P['sled_length_mm'];r=P['v19_bed_relief_mm'];W=P['sled_base_width_mm'];e=P['v19_flange_edge_top_z_mm']
    z0=P['sled_bottom_z_mm'];dt=P['sled_deck_top_z_mm'];wt=2*P['v19_flange_bevel_top_x_mm']
    s=lambda w,l,rad,z:rr(w,l,rad,z,z+0.001)
    return Manifold.batch_hull([s(W-2*r,L-2*r,3-r,z0),s(W,L,3,z0+r),s(W,L,3,e),s(wt,L,3,dt-0.001)])

def male_rail_profile(x):
    n=P['v19_rail_neck_half_mm'];h=P['v19_rail_head_half_mm'];z0,z1=P['v19_rail_flank_z_mm'];top=P['dovetail_top_z_mm']
    return [(x-n,10.8),(x+n,10.8),(x+n,z0),(x+h,z1),(x+h,top),(x-h,top),(x-h,z1),(x-n,z0)]

def rib_profile():
    n=P['v19_rib_neck_half_mm'];h=P['v19_rib_head_half_mm'];z0,z1=P['v19_rail_flank_z_mm'];top=P['index_rib_top_z_mm']
    return [(-n,10.8),(n,10.8),(n,z0),(h,z1),(h,top),(-h,top),(-h,z1),(-n,z0)]

def notch_positions():
    """Sled Y (on the +Y half) of the tooth faces at every setting: one notch for each."""
    return sorted({hp+y for hp in P['hold_positions_mm'] for y in P['v19_tooth_face_local_y_mm']})

def notch_profile_yz(yt):
    """(Y,Z) section of one notch. The loaded land face (outboard side of the notch) is vertical, with a
    0.4 x 45 fill at its foot; the other side is parallel to the tooth's sloped back."""
    k=P['v19_tooth_back_slope'];tz=P['v19_tooth_tip_z_mm'];fz=P['index_notch_floor_z_mm'];f=P['v19_notch_fill_mm']
    face=yt+P['v19_fit_loaded_mm'];top=P['index_rib_top_z_mm']+0.5
    c=yt-P['v19_tooth_tip_mm']-P['v19_fit_back_mm']+k*tz;back=lambda z:c-k*z
    if back(fz)<face-f:return [(back(fz),fz),(face-f,fz),(face,fz+f),(face,top),(back(top),top)]
    zi=(c-(face-f)+fz)/(1+k)                         # the sloped back meets the fill: V bottom
    return [(back(zi),zi),(face,fz+f),(face,top),(back(top),top)]

def sled():
    ye=P['rib_end_y_mm'];yr=P['v19_rail_end_y_mm'];rx=P['v19_rail_x_mm'];cm=P['centre_mark_half_x_mm'];mw,mh=P['v19_centre_mark_mm']
    rh=P['v19_rail_head_half_mm'];bh=P['v19_rib_head_half_mm'];c=P['v19_rail_end_chamfer_mm'];top=P['index_rib_top_z_mm']
    bits=[sled_body()]
    for sign in (-1,1):
        for x in (-rx,rx):bits.append(end(prism_y(male_rail_profile(x),4,yr),sign))
        bits.append(end(prism_y(rib_profile(),4,ye),sign))
    bits.append(box(-40.7725,40.7725,-4,4,10.8,18.8))
    bits.append(box(-cm,cm,-mw/2,mw/2,18.7,18.8+mh))
    m=union_all(bits)
    for sign in (-1,1):
        for yt in notch_positions():m-=end(prism_x(notch_profile_yz(yt),-37,37),sign)
        # plan lead-in on the end corners of the rail and rib heads (the top edge stays square: it blocks a fifth seat)
        for x0,h,y1 in ((-rx,rh,yr),(rx,rh,yr),(0.0,bh,ye)):
            for s in (-1,1):
                xc=x0+s*h
                m-=end(prism_z([(xc-s*c,y1+0.01),(xc+s*0.01,y1+0.01),(xc+s*0.01,y1-c)],P['sled_deck_top_z_mm'],top+1),sign)
    return m

# ---------------------------------------------------------------- grip
def tooth_profile_yz(y):
    """(Y,Z) section of one tooth, grip-local. Loaded face vertical at y, with a small 45 degree fill at its
    root (kept 0.3 above the land tops for bridge sag); back sloped; hangs from the roof."""
    k=P['v19_tooth_back_slope'];t=P['v19_tooth_tip_mm'];tz=P['v19_tooth_tip_z_mm'];r0=P['index_channel_roof_z_mm']
    f=P['v19_tooth_root_fill_mm'];rz=r0+0.05
    return [(y-t,tz),(y,tz),(y,r0-f),(y+f,r0),(y+f,rz),(y-t-k*(rz-tz),rz)]

def lip_section(wall,side,neck,lift):
    """(X,Z) section of a hook lip standing on the slot wall at X=wall and pointing along side (+1 or -1) at the
    neck face at X=neck. Its 45 degree top face lies `lift` below the rail or rib flank."""
    out=P['v19_lip_out_mm'];z0=P['v19_rail_flank_z_mm'][0];bed=P['hold_base_bottom_z_mm']
    tip=wall+side*out;zt=z0+abs(neck-tip)-lift;top=(wall,zt+out);we=wall-side*0.3   # 0.3 into the leg
    if zt>=bed:
        lo=max(bed,zt-out);return [(tip-side*(zt-lo),lo),(we,lo),(we,zt+out),top,(tip,zt)]
    return [(tip-side*(bed-zt),bed),(we,bed),(we,zt+out),top]

def hook_lips():
    """Four lips, one on each face of the two inner legs: constant free lift from ya to yb, tapering to yc."""
    ya,yb,yc=P['v19_lip_local_y_mm'];l0,l1=P['v19_lip_free_lift_mm'];out=[]
    ch=P['v19_channel_half_mm'];g=P['v19_groove_half_mm'];rx=P['v19_rail_x_mm']
    rn=P['v19_rib_neck_half_mm'];n=P['v19_rail_neck_half_mm']
    for wall,side,neck in ((ch,-1,rn),(-ch,1,-rn),(rx-g,1,rx-n),(-(rx-g),-1,-(rx-n))):
        out.append(prism_y(lip_section(wall,side,neck,l0),ya,yb))
        a=prism_y(lip_section(wall,side,neck,l0),yb-0.01,yb);b=prism_y(lip_section(wall,side,neck,l1),yc-0.01,yc)
        out.append(Manifold.batch_hull([a,b]))
    return out

def crimp_bar():
    """hands_table's 88 mm bar (45 degree underside past the base, rounded ends), set on the v19 deck."""
    hw=P['crimp_width_mm']/2;rp=P['crimp_end_plan_radius_mm'];rt=P['crimp_end_top_radius_mm']
    z0=P['hold_base_top_z_mm']-0.3;zt=P['crimp_top_z_mm']
    bw=P['hold_base_width_mm']/2-P['deck_chamfer_mm']+0.3   # where the deck chamfer is 0.3 below the deck
    profile=fillet_pts([(-7,z0),(7,z0),(7,zt),(-7,zt)],[0,0,2,2],n=12)   # square at the deck: no crevice at the root
    bar=prism_x(profile,-hw,hw)
    under=prism_y([(-hw,z0+hw-bw),(-bw,z0),(bw,z0),(hw,z0+hw-bw),(hw,zt+10),(-hw,zt+10)],-10,10)
    plan=prism_z(rrect_pts(2*hw,14,rp,n=8),0,zt+10)
    ends=prism_y(fillet_pts([(-hw,0),(hw,0),(hw,zt),(-hw,zt)],[0,0,rt,rt],n=8),-10,10)
    return bar^under^plan^ends

def cartridge():
    y0=P['hold_tail_inner_y_mm'];y1=P['stop_nose_local_y_mm'];W=P['hold_base_width_mm'];L=y1-y0;yc=(y0+y1)/2
    bed=P['hold_base_bottom_z_mm'];top=P['hold_base_top_z_mm'];r=P['v19_bed_relief_mm'];c=P['deck_chamfer_mm']
    s=lambda d,z:rr(W-2*d,L-2*d,2-d,z,z+0.001,y=yc)
    m=Manifold.batch_hull([s(r,bed),s(0,bed+r),s(0,top-c),s(c,top-0.001)])
    # nose end: 45 degree chamfer on the top edge of the stop face
    n=P['v19_nose_chamfer_mm']
    m-=prism_x([(y1-n-0.01,top+0.01),(y1+0.01,top-n-0.01),(y1+0.01,top+0.01)],-W/2-1,W/2+1)
    # slots for the rib and the two rails, open at the tail, ending at local Y 8, with a bed-side relief
    sy0,sy1=P['v19_slot_local_y_mm'];rz=P['index_channel_roof_z_mm'];ch=P['v19_channel_half_mm'];g=P['v19_groove_half_mm']
    rx=P['v19_rail_x_mm'];slots=[(-ch,ch),(rx-g,rx+g),(-rx-g,-rx+g)]
    for x0,x1 in slots:
        m-=box(x0,x1,sy0,sy1,bed-1,rz)
        m-=prism_y([(x0-r,bed-0.01),(x1+r,bed-0.01),(x1,bed+r),(x0,bed+r)],sy0,sy1)
    # three teeth across all three slots, 0.2 into the slot walls
    for y in P['v19_tooth_face_local_y_mm']:
        for x0,x1 in slots:m+=prism_x(tooth_profile_yz(y),x0-0.2,x1+0.2)
    # hook lips and 45 degree fills in the roof corners of the two inner legs
    for lip in hook_lips():m+=lip
    f=P['v19_corner_fill_mm']
    for wall,side in ((ch,-1),(-ch,1),(rx-g,1),(-(rx-g),-1)):
        we=wall-side*0.3
        m+=prism_y([(we,rz-f),(wall,rz-f),(wall+side*f,rz),(wall+side*f,rz+0.3),(we,rz+0.3)],sy0+1.4,sy1-1.4)
    m+=crimp_bar()
    # 1 x 45 fill at the root of the finger face
    m+=prism_x([(-8.0,top-0.01),(-6.99,top-0.01),(-6.99,top+1.0)],-W/2+1,W/2-1)
    return m

# ---------------------------------------------------------------- frame proxy (for the checks only)
def frame_proxy():
    """Channel floor, guide walls with the 45 degree lip underside, both palm walls. Not the frame."""
    lower=P['channel_lower_width_mm']/2;upper=P['channel_upper_width_mm']/2;zw=P['guide_lip_bottom_z_mm']
    zt=zw+(lower-upper);pf=P['palm_front_y_mm'];fl=P['floor_thickness_mm'];gt=P['guide_top_z_mm']
    bits=[box(-70,70,-pf-14,pf+14,0,fl)]
    for sx in (-1,1):
        bits.append(prism_y([(sx*upper,zt),(sx*upper,gt),(sx*70,gt),(sx*70,fl),(sx*lower,fl),(sx*lower,zw)],-pf,pf))
    for sy in (-1,1):
        y0,y1=sorted((sy*pf,sy*(pf+14)));bits.append(box(-70,70,y0,y1,fl,45))
    return union_all(bits)

def print_copy(m):
    import numpy as np
    b=np.asarray(m.bounding_box()).reshape(2,3)
    return m.translate([-float(np.round(b[:,0].mean())),-float(np.round(b[:,1].mean())),-float(b[0,2])])

if __name__=='__main__':
    out=HERE.parent/'stl';out.mkdir(exist_ok=True)
    s=sled();c=cartridge();f=frame_proxy()
    for name,m in (('sled',s),('grip',c),('frame_proxy',f)):
        assert m.volume()>0,name
        export_stl(print_copy(m) if name!='frame_proxy' else m,str(out/f'{name}.stl'))
        b=m.bounding_box()
        print(name,'volume %.1f mm3'%m.volume(),'bodies',len(m.decompose()),'bbox',[round(v,3) for v in b])
    print('notches at',notch_positions(),'win travel',[round(win_travel(hp),3) for hp in P['hold_positions_mm']])
