# Parametric wrench organizer rail, inspired by generic organizer, original design
# Units mm. Generates STL via simple box geometry (no external libs)
import struct

def box_tris(x,y,z,dx,dy,dz):
    # 8 corners, 12 tris
    c=[(x,y,z),(x+dx,y,z),(x+dx,y+dy,z),(x,y+dy,z),(x,y,z+dz),(x+dx,y,z+dz),(x+dx,y+dy,z+dz),(x,y+dy,z+dz)]
    faces=[(0,1,2),(0,2,3),(4,6,5),(4,7,6),(0,4,5),(0,5,1),(1,5,6),(1,6,2),(2,6,7),(2,7,3),(3,7,4),(3,4,0)]
    return [(c[a],c[b],c[d]) for a,b,d in faces]

def write_stl(path,tris,name="wrench_organizer"):
    with open(path,'wb') as f:
        f.write(name.encode().ljust(80,b' ')[:80])
        f.write(struct.pack('<I',len(tris)))
        for a,b,c in tris:
            # normal approx 0
            f.write(struct.pack('<fff',0,0,0))
            for v in (a,b,c): f.write(struct.pack('<fff',*v))
            f.write(struct.pack('<H',0))

# One rail: holds 21 wrenches, print 2 for 42
slots=21
slot_pitch=14  # mm between dividers, adjust for wrench thickness
rail_length=slots*slot_pitch+10
rail_width=55
base_h=6
divider_h=28
divider_t=4
tris=[]
# base
tris+=box_tris(0,0,0,rail_length,rail_width,base_h)
# side rails
tris+=box_tris(0,0,base_h,rail_length,4,10)
tris+=box_tris(0,rail_width-4,base_h,rail_length,4,10)
# dividers, increasing height toward front like photo
for i in range(slots+1):
    x=5+i*slot_pitch
    h=divider_h - (slots-i)*0.4
    tris+=box_tris(x,4,base_h,divider_t,rail_width-8,h)
# end caps
tris+=box_tris(0,0,base_h,5,rail_width,divider_h)
tris+=box_tris(rail_length-5,0,base_h,5,rail_width,divider_h-8)
write_stl('/home/hatch/workspace/your_files/wrench-organizer/wrench-organizer-21.stl',tris)
print(f"rail {rail_length} x {rail_width} x {base_h+divider_h} mm, slots {slots}, tris {len(tris)}")
