# Writes the four preview meshes as one JSON for the local viewer (positions as base64 float32, three per vertex).
import sys,json,base64
from pathlib import Path
import numpy as np,trimesh
HERE=Path(__file__).resolve().parent;STL=HERE.parent/'stl';out=Path(sys.argv[1])
parts=[]
for n in ('frame_a','frame_b','sled','grip'):
    m=trimesh.load(str(STL/f'{n}.stl'),process=False)
    tri=np.asarray(m.triangles,dtype='<f4')
    parts.append(dict(name=n,tris=int(len(tri)),min=[round(float(v),3) for v in tri.reshape(-1,3).min(0)],
                      max=[round(float(v),3) for v in tri.reshape(-1,3).max(0)],pos=base64.b64encode(tri.tobytes()).decode()))
    print(n,len(tri),'triangles')
info=json.loads((STL/'preview_info.json').read_text())
out.write_text(json.dumps(dict(parts=parts,win_travel_mm=info['win_travel_mm'])))
print(out,out.stat().st_size,'bytes')
