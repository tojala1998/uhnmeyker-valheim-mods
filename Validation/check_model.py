"""Check animated clearances, collision coverage, GLB and known-good texture reader."""
from pathlib import Path
import json,struct,math
import numpy as np
P=Path(__file__).resolve().parent.parent
V=[];crystal=[];name=''
for line in (P/'ModelSource/focus.obj').read_text().splitlines():
 if line.startswith('o '):name=line[2:]
 if line.startswith('v '):
  v=list(map(float,line.split()[1:]));V.append(v)
  if name=='Crystal':crystal.append(v)
V=np.array(V);crystal=np.array(crystal);local=crystal-[0,1.82,0]
assert len(crystal)>0
boxes=[(np.array([0,.68,0]),np.array([1.3,1.36,.88])/2),(np.array([.12,1.82,.08]),np.array([.66,1.06,.44])/2)]
covered=np.logical_or.reduce([np.all(abs(V-c)<=s+.0001,axis=1) for c,s in boxes])
if not covered.all():print('Outside collision bounds:',V[~covered].min(axis=0),V[~covered].max(axis=0))
assert covered.all(),'mesh exceeds colliders'
for angle in np.linspace(0,2*math.pi,73):
 rot=np.array([[math.cos(angle),0,math.sin(angle)],[0,1,0],[-math.sin(angle),0,math.cos(angle)]])
 for offset in [-.015,.015]:
  pose=local@rot.T+[0,1.82+offset,0]
  assert pose[:,1].min()>1.45 and pose[:,1].max()<2.18,'crystal hits end fixtures'
  assert np.max(abs(pose[:,0]))<.172,'crystal hits side fixtures'
  assert pose[:,2].max()<.147,'crystal hits back brace'
b=(P/'ModelSource/JotunnsFocus.glb').read_bytes();magic,version,total=struct.unpack_from('<III',b);assert magic==0x46546c67 and version==2 and total==len(b)
jlen,jtype=struct.unpack_from('<II',b,12);doc=json.loads(b[20:20+jlen]);binlen,bintype=struct.unpack_from('<II',b,20+jlen);assert bintype==0x004e4942
for v in doc['bufferViews']:assert v.get('byteOffset',0)+v['byteLength']<=binlen
for a in doc['accessors']:
 components={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 assert a['count']*components*4<=doc['bufferViews'][a['bufferView']]['byteLength']
assert sum(doc['accessors'][m['primitives'][0]['indices']]['count']//3 for m in doc['meshes'])==2866
source=(P/'Source/ModelAssets.cs').read_text(encoding='utf-8')
method=source[source.index('        private static Texture2D ReadTexture'):source.index('        private static void Load')]
assert 'TextureFormat.RGBA32, false' in method and 'texture.Apply(false, true)' in method
print(json.dumps({'status':'PASS','vertices':len(V),'animatedClearanceSamples':146,'colliderCoverage':'all vertices','glb':'valid structure and buffer ranges','textureMipmaps':False}))
