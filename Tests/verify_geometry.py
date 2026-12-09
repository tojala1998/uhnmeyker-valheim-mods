import pathlib,struct,json,sys
import numpy as np
p=pathlib.Path(__file__).resolve().parents[1]
name=sys.argv[1] if len(sys.argv)>1 else 'inner'
b=(p/'Assets'/(name+'.meshbin')).read_bytes();vc,ic=struct.unpack_from('<ii',b)
data=np.frombuffer(b,dtype='<f4',offset=8,count=vc*8).reshape(-1,8)
v=data[:,:3];f=np.frombuffer(b,dtype='<i4',offset=8+vc*32,count=ic).reshape(-1,3)
profile=json.loads((p/'Assets/geometry-report.json').read_text())['profile']
def height_at(x):
    heights=[]
    for (a,y),(b,z) in zip(profile,profile[1:]):
        if b>a and a-1e-7<=x<=b+1e-7:heights.append(y+(z-y)*(x-a)/(b-a))
    return max(heights) if heights else 0
def ray_height(x,z):
    hits=[]
    for tri in v[f]:
        mat=np.column_stack([tri[1,[0,2]]-tri[0,[0,2]],tri[2,[0,2]]-tri[0,[0,2]]])
        if abs(np.linalg.det(mat))<1e-9:continue
        a,b=np.linalg.solve(mat,np.array([x,z])-tri[0,[0,2]])
        if a>=-1e-6 and b>=-1e-6 and a+b<=1+1e-6:hits.append(tri[0,1]+a*(tri[1,1]-tri[0,1])+b*(tri[2,1]-tri[0,1]))
    return max(hits) if hits else -10
errors=[]
for x in np.linspace(-.99,.99,43):
 for z in np.linspace(-.99,.99,43):
    expected=max(height_at(-x),height_at(-z));actual=ray_height(x,z)
    if abs(actual-expected)>1e-5:errors.append((x,z,expected,actual))
assert not errors,errors[:3]
uv=data[:,6:]
assert np.isfinite(uv).all()
# The stone atlas has unused regions outside this painted masonry rectangle.
# A broad magnitude bound would miss the 1.0.0 negative/wrapped UV regression.
assert (uv[:,0]>=.13).all() and (uv[:,0]<=.61).all()
assert (uv[:,1]>=.02).all() and (uv[:,1]<=.36).all()
du=uv[f[:,1]]-uv[f[:,0]];dv=uv[f[:,2]]-uv[f[:,0]]
assert (abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])>1e-9).all(),'Degenerate normal-map tangent basis'
print('PASS: 1,849 surface samples; all inner UVs inside the painted atlas rectangle; nondegenerate tangent bases.')
b=(p/'Assets/outer-collider.meshbin').read_bytes();vc,ic=struct.unpack_from('<ii',b)
data=np.frombuffer(b,dtype='<f4',offset=8,count=vc*8).reshape(-1,8)
v=data[:,:3];f=np.frombuffer(b,dtype='<i4',offset=8+vc*32,count=ic).reshape(-1,3)
assert np.allclose(v.min(0),[-1,0,-1]) and np.allclose(v.max(0),[1,1,1])
for x in np.linspace(-.99,.99,21):
 for z in np.linspace(-.99,.99,21):
    assert abs(ray_height(x,z)-min((1-x)/2,(1-z)/2))<1e-5
print('PASS: outer collider exact nominal bounds and 441 convex-ramp surface samples.')

