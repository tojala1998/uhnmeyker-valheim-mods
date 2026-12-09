"""Extract the upstream mesh in Unity coordinates and construct a concave counterpart.
The original MissingPieces corner supplies the geometry profile. Measured vanilla
straight-stair UV strips supply bounded mappings for the new exposed surfaces.
"""
import sys,pathlib,json,struct,math
import numpy as np
p=pathlib.Path(__file__).resolve().parents[1]/'Reference'
out=p.parent/'Assets'
out.mkdir(parents=True,exist_ok=True)
def read_obj(path):
    v=[];uv=[];n=[];f=[]
    for l in path.read_text().splitlines():
        a=l.split()
        if not a:continue
        if a[0]=='v':v.append(list(map(float,a[1:])))
        if a[0]=='vt':uv.append(list(map(float,a[1:])))
        if a[0]=='vn':n.append(list(map(float,a[1:])))
        if a[0]=='f':f.append([int(t.split('/')[0])-1 for t in a[1:]])
    return np.array(v),np.array(uv),np.array(n),np.array(f)
v,uv,n,f=read_obj(p/'outer.obj')
# OBJ's x was mirrored by UnityPy; rotation -90 degrees from source prefab.
def to_root(a):return np.stack([-a[:,2],a[:,1],-a[:,0]],axis=1)
def write(name,verts,uvs,normals,faces):
    verts=to_root(np.array(verts));normals=to_root(np.array(normals))
    faces=np.array(faces)[:,::-1] # undo OBJ exporter winding
    with (out/(name+'.meshbin')).open('wb') as s:
        s.write(struct.pack('<ii',len(verts),faces.size))
        for a,b,c in zip(verts,normals,uvs):s.write(struct.pack('<8f',*a,*b,*c))
        s.write(faces.astype('<i4').tobytes())
    lines=['# Unity coordinates; OBJ winding reversed for external editors']
    lines += ['v '+' '.join(map(str,a)) for a in verts]
    lines += ['vt '+' '.join(map(str,a)) for a in uvs]
    lines += ['vn '+' '.join(map(str,a)) for a in normals]
    lines += ['f '+' '.join(f'{i+1}/{i+1}/{i+1}' for i in face[::-1]) for face in faces]
    (out/(name+'.obj')).write_text('\n'.join(lines)+'\n')
    return {'vertices':len(verts),'triangles':len(faces),'min':verts.min(0).tolist(),'max':verts.max(0).tolist()}
def fit_outer_joins(verts,uvs,normals,faces):
    # The upstream side edges reach +1.02128 rather than the +1 snap plane.
    # Adjacent rotated corners therefore have coplanar overlapping tread strips.
    # Keep the step profile and UVs; move only the overhanging edge vertices.
    fitted=verts.copy();fitted[:,[0,2]]=np.minimum(fitted[:,[0,2]],1.)
    result_v=[];result_u=[];result_n=[];result_f=[];join_vertices=[]
    for face in faces:
        pts=fitted[face];shading=normals[face].copy()
        if np.linalg.norm(np.cross(pts[1]-pts[0],pts[2]-pts[0]))<1e-8:continue
        joins=np.zeros(3,dtype=bool)
        for axis in (0,2):
            boundary=np.abs(pts[:,axis]-1.)<1e-6
            if boundary.all():continue # retain the closing side wall's normals
            # Surface normals at a join must not lean into its closing wall.
            # Separate face vertices so the side wall stays independently shaded.
            shading[boundary,axis]=0.
            joins|=boundary
        lengths=np.linalg.norm(shading,axis=1)
        assert (lengths>1e-6).all()
        shading/=lengths[:,None]
        start=len(result_v);result_v.extend(pts);result_u.extend(uvs[face]);result_n.extend(shading)
        result_f.append([start,start+1,start+2])
        join_vertices.extend(joins)
    # The imported two arms have tiny normal differences. Average corresponding
    # join normals so a quarter-turned neighbor has the same lighting direction.
    positions=np.array(result_v);original=np.array(result_n);joined=np.array(join_vertices)
    for i in np.flatnonzero(joined):
        candidates=np.flatnonzero(joined & (np.linalg.norm(positions-positions[i,[2,1,0]],axis=1)<2e-5))
        if len(candidates)==0:continue
        j=min(candidates,key=lambda j:np.linalg.norm(original[i]-original[j,[2,1,0]]))
        average=original[i]+original[j,[2,1,0]]
        result_n[i]=average/np.linalg.norm(average)
    return result_v,result_u,result_n,result_f

report={'outer':write('outer',*fit_outer_joins(v,uv,n,f))}
cv,cu,cn,cf=read_obj(p/'outer-collider.obj')
# The source collider tip is 1.05628848 m high. Fit its existing convex hull
# topology to the exact nominal snap footprint/rise so the upper join is flush.
cv[:,0]=2*(cv[:,0]-cv[:,0].min())/(cv[:,0].max()-cv[:,0].min())-1
cv[:,2]=2*(cv[:,2]-cv[:,2].min())/(cv[:,2].max()-cv[:,2].min())-1
cv[:,1]=(cv[:,1]-cv[:,1].min())/(cv[:,1].max()-cv[:,1].min())
report['outer-collider']=write('outer-collider',cv,cu,cn,cf)
# Eight measured tread noses (run coordinate, bevel bottom, bevel end, tread height).
profile=[(-1.,0.),(-1.,.119411),(-.98734,.129411)]
steps=[(-.749410,.243444,-.737316,.253443),(-.499383,.367476,-.487288,.377475),(-.249351,.491508,-.237257,.501507),(.000678,.615540,.012772,.625540),(.250706,.739573,.262800,.749572),(.500734,.863605,.512829,.873604),(.750763,.987637,.762857,1.)]
for run,low,end,high in steps:profile.extend([(run,profile[-1][1]),(run,low),(end,high)])
profile.append((1.,1.))
nv=[];nu=[];nn=[];nf=[]
uv_reference=json.loads((p/'straight-stair-uv.json').read_text())['segments']
def polygon(points,tex=None,expected=None,shading=None):
    pts=np.array(points,float)
    normal=np.cross(pts[1]-pts[0],pts[2]-pts[0]); size=np.linalg.norm(normal)
    if size<1e-9:return
    normal/=size
    if expected is not None and np.dot(normal,expected)<0:
        pts=pts[::-1];normal=-normal
    if tex is None:
        axes=[i for i in range(3) if i!=np.argmax(abs(normal))]
        # Side/bottom islands remain wholly in the painted masonry rectangle.
        # The old x/2,y/2 fallback wrapped negative coordinates into empty atlas space.
        tex=np.array([[.15+(a[axes[0]]+1)*.19,.025+(a[axes[1]]+(1 if axes[1]!=1 else 0))*.15] for a in pts])
    else: tex=np.array([tex(a) for a in pts])
    base=len(nv);nv.extend(pts);nu.extend(tex)
    nn.extend([shading(a) for a in pts] if shading else [normal]*len(pts))
    for j in range(1,len(pts)-1):nf.append([base,base+j,base+j+1])
def uv_strip(index,a,b):
    # Each corner arm is a clipped straight stair. Using its full-width UV strip
    # keeps texel density and tread/riser/bevel registration without extrapolating
    # an outer-corner island or accidentally sampling a downward-facing triangle.
    reference=uv_reference[index]
    assert np.allclose(reference['start'],a) and np.allclose(reference['end'],b)
    matrix=np.array(reference['matrix']);offset=np.array(reference['offset'])
    return lambda pos: matrix@pos[[2,1,0]]+offset

def shaded_band(points,index,tex,expected):
    # Preserve the vanilla triangle division: its smoothed normals are not a
    # single affine field over a whole quad. Clip in (run or height, width).
    reference=uv_reference[index];axis=reference['shading_axis']
    def domain(q):return np.array([q[2] if axis==0 else q[1],q[0]])
    def cross2(a,b):return a[0]*b[1]-a[1]*b[0]
    for field in reference['shading_triangles']:
        tri=np.array(field['domain']);pts=[np.array(q,float) for q in points]
        sign=np.sign(cross2(tri[1]-tri[0],tri[2]-tri[0]))
        for a,b in zip(tri,np.roll(tri,-1,axis=0)):
            clipped=[]
            for start,end in zip(pts,pts[1:]+pts[:1]):
                ds=sign*cross2(b-a,domain(start)-a);de=sign*cross2(b-a,domain(end)-a)
                if ds>=-1e-10:clipped.append(start)
                if (ds>1e-10 and de < -1e-10) or (ds < -1e-10 and de>1e-10):
                    clipped.append(start+(end-start)*(ds/(ds-de)))
            pts=clipped
            if len(pts)<3:break
        if len(pts)<3:continue
        coeff=np.array(field['normal_coefficients'])
        def shade(q):
            result=(np.r_[domain(q),1.]@coeff)[[2,1,0]]
            # A shared normal on the diagonal prevents a lighting seam between
            # the mirrored arms. The outside joins retain vanilla interpolation.
            if abs(q[0]-q[2])<1e-7:result=(result+result[[2,1,0]])*.5
            return result / np.linalg.norm(result)
        polygon(pts,tex,expected,shade)
        polygon([q[[2,1,0]] for q in pts],lambda q:tex(q[[2,1,0]]),
                np.array(expected)[[2,1,0]],lambda q:shade(q[[2,1,0]])[[2,1,0]])
for name,reference_file in [('inner','straight-stair-uv.json'),('inner-blackmarble','blackmarble-stair-shading.json')]:
    nv=[];nu=[];nn=[];nf=[]
    uv_reference=json.loads((p/reference_file).read_text())['segments']
    for index,(a,b) in enumerate(zip(profile,profile[1:])):
        s0,y0=a;s1,y1=b
        # One half of max(height(x),height(z)), joined on x=z.
        points=[(-1,y0,s0),(s0,y0,s0),(s1,y1,s1),(-1,y1,s1)]
        # Remove a degenerate endpoint at the bottom nose.
        unique=[]
        for pt in points:
            if pt not in unique:unique.append(pt)
        if len(unique)>=3:
            tex=uv_strip(index,a,b)
            shaded_band(unique,index,tex,expected=[0,s1-s0,-(y1-y0)])
        # Vertical side skirts on the low edges, split per segment.
        if s1>s0:
            polygon([(-1,0,s0),(-1,0,s1),(-1,y1,s1),(-1,y0,s0)],expected=[-1,0,0])
            polygon([(s0,0,-1),(s1,0,-1),(s1,y1,-1),(s0,y0,-1)],expected=[0,0,-1])
    polygon([(-1,0,1),(1,0,1),(1,1,1),(-1,1,1)],expected=[0,0,1])
    polygon([(1,0,-1),(1,1,-1),(1,1,1),(1,0,1)],expected=[1,0,0])
    polygon([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],expected=[0,-1,0])
    report[name]=write(name,nv,nu,nn,nf)
report['profile']=profile
(out/'geometry-report.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:v for k,v in report.items() if k!='profile'},indent=2))

