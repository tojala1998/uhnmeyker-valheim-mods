"""Offline textured mesh renderer. Reads the exported OBJ; does not invent geometry."""
from pathlib import Path
import numpy as np,math,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=Path(__file__).resolve().parent.parent;OUT=P/'Previews';OUT.mkdir(exist_ok=True)
vs=[];uv=[];ns=[];fs=[];mats=[];mat=None
for line in (P/'ModelSource/focus.obj').read_text().splitlines():
 q=line.split()
 if not q:continue
 if q[0]=='v':vs.append(list(map(float,q[1:])))
 elif q[0]=='vt':uv.append(list(map(float,q[1:])))
 elif q[0]=='vn':ns.append(list(map(float,q[1:])))
 elif q[0]=='usemtl':
  if q[1] not in mats:mats.append(q[1])
  mat=mats.index(q[1])
 elif q[0]=='f':fs.append(([int(x.split('/')[0])-1 for x in q[1:]],mat))
V=np.array(vs);UV=np.array(uv);N=np.array(ns);tex=[np.array(Image.open(P/'ModelSource/textures'/ (m+'.png')))[:,:,:3]/255 for m in mats]
def basis(direction):
 d=np.array(direction,float);d/=np.linalg.norm(d);r=np.cross(d,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,d);return np.array([r,u,d])
def raster(points,ids,W,H):
 a,b,c=points[ids];xmin=max(0,int(np.floor(min(a[0],b[0],c[0]))));xmax=min(W-1,int(np.ceil(max(a[0],b[0],c[0]))));ymin=max(0,int(np.floor(min(a[1],b[1],c[1]))));ymax=min(H-1,int(np.ceil(max(a[1],b[1],c[1]))))
 if xmin>xmax or ymin>ymax:return None
 yy,xx=np.mgrid[ymin:ymax+1,xmin:xmax+1];xx=xx+.5;yy=yy+.5
 den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
 if abs(den)<1e-9:return None
 w0=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den;w1=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;w2=1-w0-w1
 return (slice(ymin,ymax+1),slice(xmin,xmax+1)),np.stack([w0,w1,w2],axis=-1),(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
# Directional shadow depth from the actual model.
light=basis([-3,5,-4]);lp=V@light.T;lp[:,:2]*=330;lp[:,0]+=620;lp[:,1]=680-lp[:,1];shadow=np.full((1200,1200),-1e9)
for ids,mat in fs:
 rr=raster(lp,ids,1200,1200)
 if rr is None:continue
 sl,w,inside=rr;z=w@lp[ids,2];mask=inside&(z>shadow[sl]);shadow[sl][mask]=z[mask]
def render(direction,filename,W=1200,H=1400,icon=False):
 B=basis(direction);proj=V@B.T;lo=proj[:,:2].min(axis=0);hi=proj[:,:2].max(axis=0)
 scale=min((W*(.88 if icon else .80))/(hi[0]-lo[0]),(H*(.88 if icon else .77))/(hi[1]-lo[1]));cx=(lo[0]+hi[0])/2;cy=(lo[1]+hi[1])/2
 points=proj.copy();points[:,0]=(proj[:,0]-cx)*scale+W/2;points[:,1]=H*(.5 if icon else .53)-(proj[:,1]-cy)*scale
 yy,xx=np.mgrid[0:H,0:W];rad=((xx-W/2)/(W*.9))**2+((yy-H/2)/(H*.9))**2
 rgb=np.empty((H,W,3));rgb[:]=[.105,.135,.155];rgb*=np.maximum(.45,1-rad*.5)[:,:,None];depth=np.full((H,W),-1e9);alpha=np.zeros((H,W))
 for ids,mi in fs:
  rr=raster(points,ids,W,H)
  if rr is None:continue
  sl,w,inside=rr;z=w@points[ids,2];mask=inside&(z>depth[sl]+1e-7)
  if not mask.any():continue
  weights=w[mask];pos=weights@V[ids];t=weights@UV[ids];texture=tex[mi];sz=texture.shape[0]
  tx=np.clip((t[:,0]*(sz-1)).astype(int),0,sz-1);ty=np.clip(((1-t[:,1])*(sz-1)).astype(int),0,sz-1);color=texture[ty,tx]
  normal=N[ids[0]];diff=max(0,np.dot(normal,light[2]));fill=max(0,np.dot(normal,np.array([.7,.35,.62])))
  sp=pos@light.T;px=np.clip((sp[:,0]*330+620).astype(int),0,1199);py=np.clip((680-sp[:,1]*330).astype(int),0,1199);lit=(sp[:,2]>=shadow[py,px]-.015)
  shade=.38+.63*diff*lit+.22*fill
  color=color*shade[:,None]
  # A subtle local light contribution from the crystal onto nearby surfaces.
  delta=np.array([0,1.82,0])-pos;dist=np.linalg.norm(delta,axis=1);inc=np.maximum(0,(delta@normal)/np.maximum(dist,.01));intensity=.055*inc/np.maximum(dist*dist,.08)
  color+=intensity[:,None]*np.array([.12,.48,.65])
  if mats[mi]=='Bloodgold':
   halfvec=light[2]+B[2];halfvec/=np.linalg.norm(halfvec);spec=max(0,np.dot(normal,halfvec))**18;color+=.28*spec*lit[:,None]*np.array([1,.74,.42])
  if mats[mi]=='Frost':color=texture[ty,tx]*(.65+.35*max(0,np.dot(normal,B[2])))+np.array([.02,.12,.17])
  rgb[sl][mask]=np.clip(color,0,1);depth[sl][mask]=z[mask];alpha[sl][mask]=1
 if icon:
  rgba=np.dstack([(np.clip(rgb,0,1)*255).astype('uint8'),(alpha*255).astype('uint8')]);im=Image.fromarray(rgba,'RGBA');im.save(filename);return im
 im=Image.fromarray((np.clip(rgb,0,1)*255).astype('uint8'))
 d=ImageDraw.Draw(im);font='C:/Windows/Fonts/segoeui.ttf'
 d.text((45,28),'JÖTUNN’S FOCUS',font=ImageFont.truetype(font,34),fill=(218,231,235))
 d.text((45,76),'TABLE MODEL • ACTUAL TEXTURED MESH',font=ImageFont.truetype(font,18),fill=(142,174,184))
 d.text((45,H-46),'Offline model preview • Valheim shader appearance requires in-game review',font=ImageFont.truetype(font,17),fill=(142,174,184))
 im.save(filename);return im
if __name__=='__main__':
 render([2.8,2.0,-4.5],OUT/'table-front.png')
 render([-3.3,2.1,4.5],OUT/'table-rear.png')
 render([.9,4.1,-3.7],OUT/'table-worktop.png')
 im=render([2.8,2.,-4.5],P/'ModelSource/icon.png',256,256,True).resize((128,128),Image.Resampling.LANCZOS)
 im.save(P/'ModelSource/icon.png');(P/'Assets/icon.rgba').write_bytes(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
 print('Rendered front, rear, worktop and runtime icon')
