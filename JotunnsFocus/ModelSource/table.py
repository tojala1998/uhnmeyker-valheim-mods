"""Original table geometry, metre units, Y up, front -Z. Python + NumPy + Pillow."""
from pathlib import Path
import math,struct,json,random
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent.parent
T=P/'ModelSource/textures';T.mkdir(exist_ok=True)
random.seed(1941)
M=[('Timber',.04,.18,0,(90,69,52)),('Endgrain',.02,.15,0,(96,75,56)),('Bloodgold',.72,.38,0,(169,101,48)),('Nornthread',.05,.16,0,(169,167,148)),('Carving',.03,.12,0,(39,32,27)),('Frost',.18,.55,.85,(91,186,225)),('Inlay',.1,.25,.16,(64,115,124))]
textures=[]
for mi,(name,metal,gloss,emission,col) in enumerate(M):
 size=128 if mi<2 else 64;im=Image.new('RGBA',(size,size));pix=im.load()
 for y in range(size):
  for x in range(size):
   noise=random.uniform(-4,4)
   if mi==0:
    wave=x+2*math.sin(y*.055)+math.sin(y*.14+x*.1);v=7*math.sin(wave*.9)+3*math.sin(wave*2.7)+noise
    if int(wave)%23==0:v-=15
   elif mi==1:v=8*math.sin(math.hypot(x-size*.46,y-size*.54)*.9)+noise
   elif mi==2:v=6*math.sin(x*.7+y*.3)+5*math.cos(y*.8-x*.1)+noise
   elif mi==3:v=8*math.sin((x+y)*.7)+noise
   elif mi==5:v=10*math.sin(x*.14+y*.08)+4*math.cos(y*.5-x*.4)+noise
   else:v=noise
   pix[x,y]=tuple(max(0,min(255,int(c+v))) for c in col)+(255,)
 if mi==0:
  d=ImageDraw.Draw(im)
  for x,y in [(22,38),(82,96)]:
   for r in [8,5,2]:d.ellipse((x-r/2,y-r*1.7,x+r/2,y+r*1.7),outline=(58+r,43+r,31+r,255))
 im.save(T/(name+'.png'));textures.append(im)
parts={}
def face(name,mat,vs):
 a,b,c=np.array(vs[:3]);n=np.cross(b-a,c-a);l=np.linalg.norm(n)
 if l<1e-10:raise ValueError((name,'degenerate'))
 n/=l;u=(b-a)/np.linalg.norm(b-a);v=np.cross(n,u)
 uv=np.array([[np.dot(np.array(q)-a,u),np.dot(np.array(q)-a,v)] for q in vs]);uv=(uv-uv.min(axis=0))/np.maximum(np.ptp(uv,axis=0),.001)
 verts,ix=parts.setdefault((name,mat),([],[]));start=len(verts)
 for q,t in zip(vs,uv):verts.append([*map(float,q),*map(float,n),*map(float,t),0.])
 for j in range(1,len(vs)-1):ix.extend([start,start+j,start+j+1])
def beam(a,b,w,d,mat=0,name=None,taper=1,bevel=.015):
 name=name or M[mat][0];a=np.array(a,float);b=np.array(b,float);axis=b-a;axis/=np.linalg.norm(axis)
 u=np.cross(axis,[0,0,1] if abs(axis[2])<.9 else [1,0,0]);u/=np.linalg.norm(u);v=np.cross(axis,u)
 x=w/2;z=d/2;t=min(bevel,x*.6,z*.6);poly=[(-x+t,-z),(x-t,-z),(x,-z+t),(x,z-t),(x-t,z),(-x+t,z),(-x,z-t),(-x,-z+t)]
 rings=[[p+u*x*s+v*z*s for x,z in poly] for p,s in [(a,1),(b,taper)]];centre=(a+b)/2
 def outward(vs,m):
  if np.dot(np.cross(vs[1]-vs[0],vs[2]-vs[0]),sum(vs)/len(vs)-centre)<0:vs=vs[::-1]
  face(name if m==mat else 'Endgrain',m,vs)
 for i in range(8):outward([rings[0][i],rings[0][(i+1)%8],rings[1][(i+1)%8],rings[1][i]],mat)
 for ring in rings:outward(ring,1 if mat==0 else mat)
def cylinder(a,b,r,mat,n=8,name=None):
 name=name or M[mat][0];a=np.array(a,float);b=np.array(b,float);axis=b-a;axis/=np.linalg.norm(axis)
 u=np.cross(axis,[0,0,1] if abs(axis[2])<.9 else [0,1,0]);u/=np.linalg.norm(u);v=np.cross(axis,u)
 rings=[[p+r*(u*math.cos(i*2*math.pi/n)+v*math.sin(i*2*math.pi/n)) for i in range(n)] for p in [a,b]]
 for i in range(n):face(name,mat,[rings[0][i],rings[0][(i+1)%n],rings[1][(i+1)%n],rings[1][i]])
 face(name,mat,rings[0][::-1]);face(name,mat,rings[1])
def strip(a,b,width,mat=4,plane='front'):
 a=np.array(a,float);b=np.array(b,float);normal=np.array([0,0,-1] if plane=='front' else [0,1,0],float)
 side=np.cross(normal,b-a);side=side/np.linalg.norm(side)*width/2;vs=[a-side,b-side,b+side,a+side]
 if np.dot(np.cross(vs[1]-vs[0],vs[2]-vs[0]),normal)<0:vs=vs[::-1]
 face(M[mat][0],mat,vs)
def ring_y(y,r,width,mat,n=48):
 for i in range(n):
  a=i*2*math.pi/n;b=(i+1)*2*math.pi/n
  face(M[mat][0],mat,[(rr*math.cos(t),y,rr*math.sin(t)) for rr,t in [(r,a),(r,b),(r+width,b),(r+width,a)]])
# Splayed carved legs, metal shoes, three rope courses at each upper joint.
for x in [-.51,.51]:
 for z in [-.32,.32]:
  beam((x*1.08,.04,z*1.08),(x,1.19,z),.15,.15,taper=.88)
  beam((x*1.08,.03,z*1.08),(x*1.075,.16,z*1.075),.17,.17,2,taper=.95)
  for yy in [1.,1.025,1.05]:
   for a,b in [((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))]:cylinder((x+a[0]*.077,yy,z+a[1]*.077),(x+b[0]*.077,yy,z+b[1]*.077),.012,3,6)
for z in [-.32,.32]:beam((-.56,1.12,z),(.56,1.12,z),.15,.12)
for x in [-.51,.51]:
 beam((x,1.12,-.36),(x,1.12,.36),.15,.12)
 beam((x,.36,-.32),(x,.36,.32),.065,.065)
 for z in [-.32,.32]:beam((x,.83,z),(x*.58,1.1,z),.065,.065)
# Five individual chamfered tabletop planks.
for i in range(5):beam((-.64,1.235,-.332+i*.166),(.64,1.235,-.332+i*.166),.112,.16,bevel=.01)
for x in [-.56,.56]:
 for z in [-.32,.32]:
  beam((x,1.20,z),(x,1.29,z),.15,.14,2,bevel=.018);cylinder((x,1.29,z),(x,1.32,z),.04,2)
runes=[[(0,0),(0,1),(.55,.64),(0,.43)],[(0,0),(.55,.5),(0,1),(-.55,.5),(0,0)],[(0,0),(0,1),(.5,.75),(0,.5),(-.5,.75)],[(0,0),(0,1),(.5,.55),(-.5,.55)]]
def rune(x,y,z,size,variant,leg=False):
 pts=runes[variant%4]
 def point(q):
  yy=y+q[1]*size
  if leg:
   t=(yy-.04)/1.15
   return (x*(1.08-.08*t)+q[0]*size,yy,-.32*(1.08-.08*t)-.075*(1-.12*t)-.0015)
  return (x+q[0]*size,yy,z)
 for a,b in zip(pts,pts[1:]):strip(point(a),point(b),.007)
for i in range(9):rune(-.42+i*.105,1.069,-.382,.085,i)
for x in [-.51,.51]:
 for i in range(5):rune(x,.25+i*.135,-.40,.085,i,True)
ring_y(1.292,.205,.007,4);ring_y(1.293,.244,.005,2)
for i in range(16):
 a=i*math.pi/8;strip((.218*math.cos(a),1.294,.218*math.sin(a)),(.238*math.cos(a),1.294,.238*math.sin(a)),.004,2,'top')
for a,b in [((-.06,0),(0,.06)),((0,.06),(.06,0)),((.06,0),(0,-.06)),((0,-.06),(-.06,0))]:strip((a[0],1.294,a[1]),(b[0],1.294,b[1]),.006,6,'top')
# Bloodgold mounting base and faceted arch over the crystal.
beam((.30,1.292,.22),(.30,1.345,.22),.22,.19,2,bevel=.015)
arch=[(.30,1.34,.22),(.35,1.51,.22),(.39,1.76,.19),(.35,1.98,.14),(.25,2.17,.09),(.10,2.28,.03),(0,2.29,0)]
for a,b in zip(arch,arch[1:]):beam(a,b,.052,.062,2,bevel=.009)
for a,b in zip(arch[1:5],arch[2:6]):strip((a[0],a[1],a[2]-.033),(b[0],b[1],b[2]-.033),.006,4)
cylinder((0,2.29,0),(0,2.19,0),.013,2);beam((0,2.18,0),(0,2.21,0),.065,.065,2,bevel=.009)
for a,b in zip([(.30,1.35,.22),(.25,1.40,.12),(.10,1.435,.03)],[(.25,1.40,.12),(.10,1.435,.03),(0,1.435,0)]):beam(a,b,.035,.04,2,bevel=.007)
cylinder((0,1.42,0),(0,1.45,0),.035,2)
for x in [-.19,.19]:
 cylinder((.36,1.81,.20),(x,1.81,.16),.013,2);cylinder((x,1.81,.16),(x,1.81,.04),.013,2);beam((x,1.77,.04),(x,1.85,.04),.036,.055,2,bevel=.006)
# Crystal mesh is centered at local origin for gentle independent rotation.
v=[(0,.335,0),(0,-.335,0)]
for yy,r in [(.19,.116),(-.17,.10)]:
 for i in range(6):
  a=math.pi/6+i*math.pi/3;v.append((r*math.cos(a),yy,r*math.sin(a)))
for i in range(6):
 j=(i+1)%6
 for ids in [(0,2+j,2+i),(2+i,2+j,8+j,8+i),(1,8+i,8+j)]:face('Crystal',5,[v[k] for k in ids])
# Small engraving implements on left rear of the table.
cylinder((-.43,1.31,-.14),(-.40,1.31,.02),.014,0)
cylinder((-.40,1.31,.02),(-.38,1.31,.12),.006,2)
cylinder((-.33,1.31,-.20),(-.30,1.31,-.03),.012,0)
beam((-.30,1.31,-.03),(-.28,1.31,.055),.02,.008,2,bevel=.002)
def st(f,s):
 b=s.encode();n=len(b)
 while n>=128:f.write(bytes([(n&127)|128]));n>>=7
 f.write(bytes([n]));f.write(b)
with (P/'Assets/focus.jbm').open('wb') as f:
 f.write(struct.pack('<ii',0x314d424a,len(M)))
 for i,(name,met,glo,emi,_) in enumerate(M):
  st(f,name);im=textures[i];f.write(struct.pack('<fffi',met,glo,emi,im.width));f.write(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
 f.write(struct.pack('<i',len(parts)))
 for (name,mat),(verts,ix) in parts.items():
  st(f,name);f.write(struct.pack('<iii',mat,len(verts),len(ix)//3))
  for vertex in verts:f.write(struct.pack('<9f',*vertex))
  f.write(struct.pack('<'+'i'*len(ix),*ix))
obj=['mtllib focus.mtl'];offset=1
for (name,mat),(verts,ix) in parts.items():
 obj+=['o '+name,'usemtl '+M[mat][0]]
 for a in verts:obj.append('v %.7f %.7f %.7f'%(a[0],a[1]+(1.82 if name=='Crystal' else 0),a[2]))
 for a in verts:obj.append('vt %.7f %.7f'%(a[6],a[7]))
 for a in verts:obj.append('vn %.7f %.7f %.7f'%tuple(a[3:6]))
 for i in range(0,len(ix),3):obj.append('f '+' '.join('%d/%d/%d'%((offset+j,)*3) for j in ix[i:i+3]))
 offset+=len(verts)
(P/'ModelSource/focus.obj').write_text('\n'.join(obj))
(P/'ModelSource/focus.mtl').write_text('\n'.join('newmtl '+m[0]+'\nKd 1 1 1\nmap_Kd textures/'+m[0]+'.png\n' for m in M))
geometry={'parts':len(parts),'triangles':sum(len(ix)//3 for _,ix in parts.values()),'materials':[m[0] for m in M], 'crystalPivot':[0,1.82,0],'tabletopHeight':1.291,'dimensions':[1.28,2.32,.87]}
(P/'ModelSource/geometry.json').write_text(json.dumps(geometry,indent=2));print(json.dumps(geometry))
