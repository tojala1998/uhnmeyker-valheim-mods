"""Check both inner shading meshes against measured vanilla fields and diagonal joins."""
import pathlib,struct,json,numpy as np
p=pathlib.Path(__file__).resolve().parents[1]
for name,ref in [('inner','straight-stair-uv.json'),('inner-blackmarble','blackmarble-stair-shading.json')]:
 b=(p/'Assets'/(name+'.meshbin')).read_bytes();vc,ic=struct.unpack_from('<ii',b)
 data=np.frombuffer(b,dtype='<f4',offset=8,count=vc*8).reshape(-1,8)
 faces=np.frombuffer(b,dtype='<i4',offset=8+vc*32,count=ic).reshape(-1,3)
 # Undo the generator's prefab-root transform for comparison.
 pos=data[:,[2,1,0]]*[-1,1,-1];norm=data[:,[5,4,3]]*[-1,1,-1]
 assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=2e-6)
 assert np.isfinite(data).all()
 checked=0;seams=0
 for ids in faces:
  q=pos[ids];ns=norm[ids];g=np.cross(q[1]-q[0],q[2]-q[0]);g=-g/np.linalg.norm(g)
  for segment in json.loads((p/'Reference'/ref).read_text())['segments']:
   a,c=np.array(segment['start']),np.array(segment['end']);d=c-a
   expected=np.array([0,d[0],-d[1]]);expected/=np.linalg.norm(expected)
   # Only first wing's upward-facing envelope; its reflected counterpart is checked below.
   if g@expected<.999 or q[:,0].mean()>q[:,2].mean()+1e-6:continue
   if abs((q.mean(0)[[2,1]]-a)@np.array([-d[1],d[0]]))/np.linalg.norm(d)>2e-6:continue
   axis=segment['shading_axis'];coord=q[:,2] if axis==0 else q[:,1]
   if coord.min()<a[axis]-2e-6 or coord.max()>c[axis]+2e-6:continue
   for pt,actual in zip(q,ns):
    point=np.array([pt[2] if axis==0 else pt[1],pt[0],1.]);options=[]
    for field in segment['shading_triangles']:
     tri=np.array(field['domain']);weights=np.linalg.solve(np.vstack([tri.T,np.ones(3)]),point)
     if weights.min() < -2e-4:continue
     wanted=(point@np.array(field['normal_coefficients']))[[2,1,0]]
     if abs(pt[0]-pt[2])<1e-6:
      wanted=(wanted+wanted[[2,1,0]])*.5
      assert abs(actual[0]-actual[2])<2e-5
      seams+=1
     wanted/=np.linalg.norm(wanted);options.append(np.linalg.norm(wanted-actual))
    assert options and min(options)<2e-4,(name,pt,options)
    checked+=1
 assert checked>150 and seams>30,(checked,seams)
 # Every shaded vertex on one wing has a reflected partner and reflected normal.
 for pt,n in zip(pos,norm):
  matches=np.linalg.norm(pos-pt[[2,1,0]],axis=1)<2e-6
  assert np.any(np.linalg.norm(norm[matches]-n[[2,1,0]],axis=1)<2e-5)
 print(f'PASS {name}: {checked} vanilla shading comparisons, {seams} diagonal normal checks, symmetric arms, unit normals.')
