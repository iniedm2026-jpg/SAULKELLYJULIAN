import struct, sys
def box(x0,y0,z0,x1,y1,z1):
    v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
    return [(v[a],v[b],v[c]) for a,b,c in f]
def write(path, tris):
    with open(path,'wb') as fh:
        fh.write(b'Soporte de prueba - manual S5'.ljust(80,b' '))
        fh.write(struct.pack('<I',len(tris)))
        for t in tris:
            fh.write(struct.pack('<3f',0,0,0))
            for p in t: fh.write(struct.pack('<3f',*p))
            fh.write(b'\0\0')
# Bracket: base 60x30x4, back wall 60x6x34, top shelf 60x24x4 projecting forward (overhang)
tris = box(0,0,0,60,30,4) + box(0,24,4,60,30,34) + box(0,0,30,60,24,34)
# small rib in the middle for visual interest
tris += box(28,10,4,32,24,8)
write(sys.argv[1], tris)
print('ok', len(tris))
