# Preview build of v19: the frame from build.py (frame judge + hands_table, merged per DESIGN_PLAN section 7),
# the sled and grip from jbuild.py (sled_grips judge). Exports assembly-pose STLs and prints one overlap table.
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import numpy as np
import build,jbuild
from cadlib import export_stl
OUT=HERE.parent/'stl';OUT.mkdir(exist_ok=True)
for k in ('palm_front_y_mm','channel_lower_width_mm','channel_upper_width_mm','guide_lip_bottom_z_mm','guide_top_z_mm','floor_thickness_mm','stop_nose_local_y_mm','crimp_width_mm'):
    assert abs(build.P[k]-jbuild.P[k])<1e-3,(k,build.P[k],jbuild.P[k])
jbuild.P['palm_front_y_mm']=build.P['palm_front_y_mm']
a,b_plain,b=build.frame_halves()
sled=jbuild.sled();grip=jbuild.cartridge()
parts=dict(frame_a=a,frame_b=b,sled=sled,grip=grip)
info={}
for n,m in parts.items():
    export_stl(m,str(OUT/f'{n}.stl'))
    bb=[round(float(v),3) for v in m.bounding_box()]
    info[n]=dict(volume_mm3=round(m.volume(),1),bodies=len(m.decompose()),bbox=bb)
    print(n,info[n])
def ov(x,y):return round(float((x^y).volume()),3)
rows=[]
rows.append(('half A with half B',ov(a,b)))
frame=a+b
for d,label in ((0.0,'sled centred'),(jbuild.win_travel(50),'sled at the win stop of a grip at 90')):
    s=sled.translate([0,d,0])
    rows.append((f'sled with frame, {label}',ov(s,frame)))
    for hp in (50,65):
        for sign in (1,-1):
            g=jbuild.at_hold(grip,sign,hp).translate([0,d,0])
            rows.append((f'grip {"B" if sign>0 else "A"} at hold {hp} with sled, {label}',ov(g,s)))
            rows.append((f'grip {"B" if sign>0 else "A"} at hold {hp} with frame, {label}',ov(g,frame)))
for r in rows:print('%-62s %10.3f mm3'%r)
info['overlaps_mm3']=dict(rows)
info['win_travel_mm']={str(hp):round(jbuild.win_travel(hp),3) for hp in (50,55,60,65)}
(OUT/'preview_info.json').write_text(json.dumps(info,indent=1))
