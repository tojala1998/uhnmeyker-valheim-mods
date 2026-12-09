"""Blender: export edited geometry back into the mod's embedded mesh.
Run on the collection created by create_blend.py. Retains existing runtime
textures/material settings; generate_model.py is not required afterward.
"""
import bpy, pathlib, struct, io
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1]
path=ROOT/'Assets'/'bellows.jbm'
collection=bpy.data.collections.get('JotunnsBellows')
if not collection:raise RuntimeError('Open the generated JotunnsBellows.blend first.')
def read(f,fmt):return struct.unpack('<'+fmt,f.read(struct.calcsize('<'+fmt)))
def read_string(f):
    n=0;s=0
    while True:
        b=read(f,'B')[0];n|=(b&127)<<s;s+=7
        if b<128:break
    return f.read(n).decode()
def string(f,s):
    b=s.encode();n=len(b)
    while n>=128:f.write(bytes([(n&127)|128]));n>>=7
    f.write(bytes([n]));f.write(b)
def coord(v):return (v.x,v.z,v.y)
raw=path.read_bytes();src=io.BytesIO(raw)
assert read(src,'i')[0]==0x314d424a
names=[]
for _ in range(read(src,'i')[0]):
    names.append(read_string(src));read(src,'fff');n=read(src,'i')[0];src.read(n*n*4)
header=raw[:src.tell()];parts=[]
for obj in collection.all_objects:
    if obj.type!='MESH':continue
    if len(obj.modifiers):raise RuntimeError('Apply modifiers before export: '+obj.name)
    mesh=obj.data;mesh.calc_loop_triangles();uv=mesh.uv_layers.active
    keys=mesh.shape_keys.key_blocks if mesh.shape_keys else None
    basis=keys.get('Basis') if keys else None;compression=keys.get('Compression') if keys else None
    groups={}
    for tri in mesh.loop_triangles:
        material=mesh.materials[tri.material_index].name.split('.')[0]
        if material not in names:raise RuntimeError('Unknown material '+material)
        data=groups.setdefault(names.index(material),[])
        loops=[tri.loops[0],tri.loops[2],tri.loops[1]]
        pts=[Vector(coord(obj.matrix_world@(basis.data[mesh.loops[l].vertex_index].co if basis else mesh.vertices[mesh.loops[l].vertex_index].co))) for l in loops]
        normal=(pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized()
        for p,l in zip(pts,loops):
            vid=mesh.loops[l].vertex_index;weight=0
            if compression:
                delta=obj.matrix_world.to_3x3()@(basis.data[vid].co-compression.data[vid].co)
                if abs(delta.x)>1e-4 or abs(delta.y)>1e-4:raise RuntimeError('Compression must move vertically only: '+obj.name)
                weight=delta.z/.11
                if weight<-.001 or weight>1.001:raise RuntimeError('Compression must stay between 0 and 0.11 metres: '+obj.name)
            tex=uv.data[l].uv if uv else (0,0)
            data.append((*p,*normal,*tex,max(0,min(1,weight))))
    for mat,data in groups.items():parts.append((obj.name+'_'+names[mat],mat,data))
if not parts:raise RuntimeError('No model meshes found')
out=io.BytesIO();out.write(header);out.write(struct.pack('<i',len(parts)))
for name,mat,data in parts:
    string(out,name);out.write(struct.pack('<iii',mat,len(data),len(data)//3))
    for v in data:out.write(struct.pack('<9f',*v))
    out.write(struct.pack('<%di'%len(data),*range(len(data))))
path.with_suffix('.jbm.backup').write_bytes(raw)
path.write_bytes(out.getvalue())
print('Runtime mesh updated. Rebuild the DLL to embed it. GLB and preview files are not updated by this exporter.')
