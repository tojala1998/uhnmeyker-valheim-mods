"""Offline integrity checks of the assets consumed by the runtime loader."""
import struct,math,pathlib,json
p=pathlib.Path(__file__).resolve().parent.parent
f=(p/'Assets/focus.jbm').open('rb')
def read(fmt):
 s=struct.Struct('<'+fmt); b=f.read(s.size); assert len(b)==s.size,'truncated asset';return s.unpack(b)
def string():
 n=0;shift=0
 while True:
  b=read('B')[0]; n|=(b&127)<<shift
  if b<128:break
  shift+=7;assert shift<35
 return f.read(n).decode()
assert read('i')[0]==0x314d424a
nm=read('i')[0];assert nm==7
for _ in range(nm):
 name=string(); assert all(math.isfinite(v) for v in read('fff'))
 size=read('i')[0];assert size in [64,128];assert len(f.read(size*size*4))==size*size*4
np=read('i')[0]; triangles=0;names=set()
for _ in range(np):
 name=string();assert name not in names;names.add(name)
 mat,nv,nt=read('iii');assert 0<=mat<nm and nv>0 and nt>0
 vertices=[read('9f') for _ in range(nv)]
 assert all(math.isfinite(a) for v in vertices for a in v)
 ix=read('i'*(nt*3));assert all(0<=i<nv for i in ix)
 for i in range(0,len(ix),3):
  a,b,c=[vertices[j] for j in ix[i:i+3]]
  u=[b[k]-a[k] for k in range(3)];v=[c[k]-a[k] for k in range(3)]
  cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
  assert sum(x*x for x in cross)>1e-14,('degenerate',name)
  assert sum(cross[k]*a[3+k] for k in range(3))>0,('winding',name)
 for v in vertices:assert abs(sum(a*a for a in v[3:6])-1)<1e-4
 triangles+=nt
assert f.read()==b'';assert 'Crystal' in names
assert (p/'Assets/icon.rgba').stat().st_size==128*128*4
print(json.dumps({'status':'PASS','parts':np,'triangles':triangles,'materials':nm,'iconBytes':65536}))
