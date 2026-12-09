"""Run in Blender's Scripting workspace, or:
blender --background --python ModelSource/create_blend.py
Creates a native .blend file from the shipped, original runtime mesh.
"""
import bpy, struct, pathlib, math
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1]
f=(ROOT/'Assets'/'bellows.jbm').open('rb')
def read(fmt):return struct.unpack('<'+fmt,f.read(struct.calcsize('<'+fmt)))
def string():
    n=0;s=0
    while True:
        b=read('B')[0];n|=(b&127)<<s;s+=7
        if not b&128:break
    return f.read(n).decode()
def coords(v):return (v[0],v[2],v[1])
scene=bpy.data.scenes.new('JotunnsBellows_Asset')
if bpy.context.window:bpy.context.window.scene=scene
collection=bpy.data.collections.new('JotunnsBellows');scene.collection.children.link(collection)
assert read('i')[0]==0x314d424a
materials=[]
for i in range(read('i')[0]):
    name=string();metal,gloss,glow=read('fff');size=read('i')[0];f.read(size*size*4)
    m=bpy.data.materials.new(name);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=1-gloss
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(ROOT/'Model'/(name+'.png')),check_existing=True);tex.interpolation='Closest';tex.image.pack()
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    if 'Emission Color' in bs.inputs:
        bs.inputs['Emission Color'].default_value=(.15,.6,.85,1);bs.inputs['Emission Strength'].default_value=glow
    materials.append(m)
for i in range(read('i')[0]):
    name=string();mat,nv,nt=read('iii');data=[read('9f') for _ in range(nv)];indices=read('i'*(nt*3))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata([coords(v[:3]) for v in data],[],[(indices[t],indices[t+2],indices[t+1]) for t in range(0,len(indices),3)]);mesh.update()
    obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj);mesh.materials.append(materials[mat])
    uv=mesh.uv_layers.new(name='UVMap')
    for loop in mesh.loops:uv.data[loop.index].uv=data[loop.vertex_index][6:8]
    if max(v[8] for v in data)>0:
        obj.shape_key_add(name='Basis');key=obj.shape_key_add(name='Compression')
        for j,v in enumerate(data):key.data[j].co.z-=.11*v[8]
        for frame,value in [(1,0),(31,1),(61,0)]:key.value=value;key.keyframe_insert(data_path='value',frame=frame)
f.close()
scene.frame_start=1;scene.frame_end=60;scene.render.fps=30;scene.frame_set(1)
scene.unit_settings.system='METRIC'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Model'/'JotunnsBellows.blend'))
print('Saved editable bellows model with Compression shape keys and packed textures.')
