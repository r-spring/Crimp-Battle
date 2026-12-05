"""Closed, actual right-hand helical solids for coarse printed screw pairs.

These are custom printed threads, not ISO-certified metal thread dimensions.
The female cutter has independent radial and axial clearance.
"""
import math
import numpy as np
from manifold3d import Manifold, Mesh
from cadlib import cyl, union_all, box


def thread(z0, z1, major=8.0, root=6.2, pitch=2.0, radial_clearance=0.0,
           axial_clearance=0.0, phase=0.0, segments=64, slices_per_pitch=20):
    nz=max(2,int(math.ceil((z1-z0)/pitch*slices_per_pitch)))
    verts=[]
    # Symmetrical trapezoid: flat crest, 45ish degree flanks and a flat root.
    for z in np.linspace(z0,z1,nz+1):
        for j in range(segments):
            a=2*math.pi*j/segments
            q=((z-phase-pitch*a/(2*math.pi)+pitch/2)%pitch)-pitch/2
            d=max(0.0,abs(q)-axial_clearance)
            tooth=max(0.,min(1.,(0.40*pitch-d)/(0.28*pitch)))
            r=root/2+radial_clearance+(major-root)/2*tooth
            verts.append([r*math.cos(a),r*math.sin(a),z])
    faces=[]
    for k in range(nz):
        for j in range(segments):
            a=k*segments+j;b=k*segments+(j+1)%segments;c=b+segments;d=a+segments
            faces.extend([[a,b,c],[a,c,d]])
    low=len(verts);verts.append([0,0,z0]);high=len(verts);verts.append([0,0,z1])
    for j in range(segments):
        faces.append([low,(j+1)%segments,j])
        faces.append([high,nz*segments+j,nz*segments+(j+1)%segments])
    return Manifold(Mesh(np.asarray(verts,dtype=np.float32),np.asarray(faces,dtype=np.uint32)))


def grip_bolt():
    # Tip is 0.3 mm above the blind-hole floor. Broad head seats at Z18.8.
    # The short core is inset 0.01 mm radially so it does not coincide with
    # the thread-root facets at the transition. The 6.2 mm thread root is unchanged.
    # One continuous flat through the shaft AND head supports horizontal printing.
    # Flat is 2.1 mm from the axis; the other side of the original thread remains.
    return (union_all([thread(6.7,13.7),cyl(6.18,1.0,13.0),
        cyl(8,5.0,13.8),cyl(17,3.6,18.8,seg=12),cyl(15.8,0.6,22.4,d_top=14.6,seg=12)]) ^ box(-2.1,20,-20,20,6,24))


def grip_socket():
    return thread(6.4,14.15,radial_clearance=.28,axial_clearance=.14)+cyl(8.6,1.3,13.8)


def key_bolt_local():
    # Local +Z is inward-to-outward X after placement.
    return (union_all([thread(49.0,54.6,major=5,root=3.8,pitch=1.6),
        cyl(5.05,2.5,54.5),cyl(8,2.4,57,seg=12),cyl(8,.6,59.4,d_top=6.8,seg=12)]) ^ box(-20,1.3,-20,20,48,61)).translate([0,0,3.6])


def key_socket_local():
    return thread(48.7,55.0,major=5,root=3.8,pitch=1.6,radial_clearance=.25,axial_clearance=.12)+cyl(5.7,2.0,54.4)


def key_place(m, sign):
    m=m.rotate([0,90,0]).translate([0,8,9.8])
    # Rotate instead of mirror so both retainers use the same right-hand thread.
    return m if sign>0 else m.rotate([0,0,180]).translate([0,16,0])
