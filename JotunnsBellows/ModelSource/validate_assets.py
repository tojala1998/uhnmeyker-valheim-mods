"""Independent structural checks for exported assets. Run with Python + numpy."""
from pathlib import Path
import struct, json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def read(f,fmt):
    n=struct.calcsize('<'+fmt);b=f.read(n);assert len(b)==n,'truncated asset';return struct.unpack('<'+fmt,b)
def string(f):
    n=0;s=0
    while True:
        b=read(f,'B')[0];n|=(b&127)<<s;s+=7
        if b<128:break
    return f.read(n).decode()
triangle_count=0;moving=0
with (ROOT/'Assets'/'bellows.jbm').open('rb') as f:
    assert read(f,'i')[0]==0x314d424a
    nm=read(f,'i')[0];assert nm==5
    for _ in range(nm):
        string(f);read(f,'fff');n=read(f,'i')[0];assert len(f.read(n*n*4))==n*n*4
    names=set()
    for _ in range(read(f,'i')[0]):
        name=string(f);assert name not in names;names.add(name)
        mat,nv,nt=read(f,'iii');assert 0<=mat<nm
        data=np.array([read(f,'9f') for _ in range(nv)]);assert np.isfinite(data).all()
        assert ((data[:,8]>=0)&(data[:,8]<=1)).all();moving+=int(data[:,8].max()>0)
        idx=np.array(read(f,'i'*(nt*3))).reshape(-1,3);assert idx.min()>=0 and idx.max()<nv
        for compression in (0,1):
            pos=data[:,:3].copy();pos[:,1]-=.11*compression*data[:,8]
            tris=pos[idx];normal=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
            assert (np.linalg.norm(normal,axis=1)>1e-8).all(),name+' contains collapsed faces'
            if compression==0:assert ((normal*data[idx[:,0],3:6]).sum(1)>0).all(),name+' winding/normal mismatch'
        triangle_count+=nt
    assert f.read()==b'', 'unexpected trailing bytes'
assert moving>0
assert (ROOT/'Assets'/'icon.rgba').stat().st_size==128*128*4
b=(ROOT/'Model'/'JotunnsBellows.glb').read_bytes();magic,version,total=struct.unpack_from('<III',b)
assert magic==0x46546c67 and version==2 and total==len(b)
n,typ=struct.unpack_from('<II',b,12);assert typ==0x4e4f534a
g=json.loads(b[20:20+n]);blen,btype=struct.unpack_from('<II',b,20+n);assert btype==0x004e4942
assert blen>=g['buffers'][0]['byteLength']
for v in g['bufferViews']:assert v.get('byteOffset',0)+v['byteLength']<=blen
triangles_glb=sum(g['accessors'][p['indices']]['count']//3 for m in g['meshes'] for p in m['primitives'])
assert triangles_glb==triangle_count
assert len(g['animations'][0]['channels'])==moving
print(f'PASS: {triangle_count} triangles, {len(names)} unique parts, {moving} deforming parts, matching GLB, valid bounds/indexing/normals and both animation poses, complete textures and icon.')
