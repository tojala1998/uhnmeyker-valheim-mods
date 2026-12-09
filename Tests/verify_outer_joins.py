"""Outer joins must not overlap and must have compatible surface normals."""
import pathlib,struct,json,numpy as np
p=pathlib.Path(__file__).resolve().parents[1]
b=(p/'Assets/outer.meshbin').read_bytes();vc,ic=struct.unpack_from('<ii',b)
a=np.frombuffer(b,dtype='<f4',offset=8,count=vc*8).reshape(-1,8)
f=np.frombuffer(b,dtype='<i4',offset=8+vc*32,count=ic).reshape(-1,3)
v=a[:,:3];n=a[:,3:6]
assert np.isfinite(a).all() and np.allclose(np.linalg.norm(n,axis=1),1,atol=2e-6)
assert (v[:,[0,2]]>=-1).all() and (v[:,[0,2]]<=1.000001).all()
cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
assert (np.linalg.norm(cross,axis=1)>1e-10).all()
# Rotate the neighbor -90 degrees and translate 2m along the snap grid.
rotate=np.array([[0,0,-1],[0,1,0],[1,0,0]])
other=v@rotate.T+[-2,0,0];other_n=n@rotate.T
assert v[:,0].min()>=-1 and other[:,0].max()<=-1
left=[];right=[]
for face in f:
 if any(np.all(abs(v[face,axis]+1)<1e-6) for axis in (0,2)):continue
 if not np.all(abs(v[face,0]+1)<1e-6):left.extend(i for i in face if abs(v[i,0]+1)<1e-6)
 if not np.all(abs(other[face,0]+1)<1e-6):right.extend(i for i in face if abs(other[i,0]+1)<1e-6)
profile=np.array(json.loads((p/'Assets/geometry-report.json').read_text())['profile'])
def on_profile(vertex):
 point=np.array([-vertex[2],vertex[1]])
 for start,end in zip(profile,profile[1:]):
  delta=end-start;t=np.clip((point-start)@delta/(delta@delta),0,1)
  if np.linalg.norm(point-start-t*delta)<2e-5:return True
 return False
checked=0;worst=0
for i in left:
 # Compare visible tread/riser/bevel edges, excluding bottom.
 if v[i,1]<.01 or not on_profile(v[i]):continue
 matches=[j for j in right if np.linalg.norm(other[j]-v[i])<2e-5]
 assert matches,('missing join vertex',v[i])
 error=min(np.linalg.norm(n[i]-other_n[j]) for j in matches)
 worst=max(worst,error);assert error<.002,(v[i],error)
 assert abs(n[i,0])<1e-6
 checked+=1
assert checked>30
print(f'PASS outer: no footprint overlap at snapped join; {checked} matching surface normals; maximum vector difference {worst:.6g}; no degenerate triangles.')
