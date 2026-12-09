"""Original bellows geometry. Standard library + Pillow + numpy. Y up, metres.
Regenerates the runtime mesh, editable GLB/OBJ, textures, icon and previews.
No downloaded meshes or game assets are included.
"""
from pathlib import Path
import math, struct, json, random, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'Assets'; MODEL=ROOT/'Model'; PREVIEW=ROOT/'Previews'
for p in (ASSETS,MODEL,PREVIEW): p.mkdir(parents=True,exist_ok=True)
PALETTE=[('Bloodgold',(125,85,40),.65,.28,0),('DarkMetal',(44,42,39),.6,.18,0),
         ('MooseHide',(83,61,46),0,.12,0),('Nornathread',(156,184,165),.05,.15,.12),
         ('Frostcore',(58,151,174),.15,.35,.5)]
textures=[]
for k,(name,color,metal,rough,glow) in enumerate(PALETTE):
    rng=random.Random(108+k); a=np.zeros((64,64,4),np.uint8)
    for y in range(64):
        for x in range(64):
            grain=rng.randint(-7,7)+3*math.sin(y*.7)+2*math.sin((x//4)*2)
            if k==2: grain+=4*math.sin(x*.23+y*.12)
            a[y,x,:3]=np.clip(np.array(color)+grain,0,255); a[y,x,3]=255
    im=Image.fromarray(a); im.save(MODEL/(name+'.png')); textures.append(im)

parts=[]
def part(name,mat):
    p={'name':name,'mat':mat,'v':[],'n':[],'uv':[],'w':[],'idx':[]}; parts.append(p); return p
def weight(v):
    rear=max(0,min(1,(.58-v[2])/1.25))
    top=.68+.16*rear
    return rear*max(0,min(1,(v[1]-.44)/(top-.44)))
def face(p,pts,flex=False):
    a,b,c=np.array(pts[:3],float); n=np.cross(b-a,c-a); length=np.linalg.norm(n)
    if length<1e-8:return
    n/=length; start=len(p['v']); axis=int(np.argmax(abs(n)))
    for v in pts:
        p['v'].append(tuple(v)); p['n'].append(tuple(n))
        p['uv'].append((v[(axis+1)%3]*1.5,v[(axis+2)%3]*1.5))
        p['w'].append(weight(v) if flex else 0)
    for i in range(1,len(pts)-1):p['idx'] += [start,start+i,start+i+1]
def box(p,center,size,flex=False):
    x,y,z=center; a,b,c=[s/2 for s in size]
    v=[(x+sx*a,y+sy*b,z+sz*c) for sx,sy,sz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    for f in [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2)]:face(p,[v[i] for i in f],flex)
def tube(p,a,b,r1,r2=None,sides=8,flex=False,caps=True):
    a=np.array(a,float); b=np.array(b,float); direction=b-a; direction/=np.linalg.norm(direction)
    u=np.cross(direction,[0,1,0] if abs(direction[1])<.9 else [1,0,0]);u/=np.linalg.norm(u);v=np.cross(direction,u)
    r2=r1 if r2 is None else r2
    ring=lambda c,r:[c+r*(u*math.cos(i*2*math.pi/sides)+v*math.sin(i*2*math.pi/sides)) for i in range(sides)]
    ra,rb=ring(a,r1),ring(b,r2)
    for i in range(sides):j=(i+1)%sides;face(p,[ra[i],ra[j],rb[j],rb[i]],flex)
    if caps:face(p,list(reversed(ra)),flex);face(p,rb,flex)

# Leaf-shaped body; the nozzle points along +Z.
outline=[(0,.62),(.18,.48),(.33,.24),(.43,-.08),(.46,-.40),(.39,-.66),(.23,-.80),(0,-.85),(-.23,-.80),(-.39,-.66),(-.46,-.40),(-.43,-.08),(-.33,.24),(-.18,.48)]
# Reverse so the top surface normal points upward.
# The listed progression already gives +Y in X/Z space.
def top_y(z):return .68+.16*max(0,min(1,(.58-z)/1.25))
def plate(p,upper):
    ring=[(x*.975,top_y(z) if upper else .44,(z+.10)*.975-.10) for x,z in outline]
    thickness=.035; bottom=[(x,y-thickness,z) for x,y,z in ring]
    face(p,ring,upper);face(p,list(reversed(bottom)),upper)
    for i in range(len(ring)):j=(i+1)%len(ring);face(p,[ring[i],bottom[i],bottom[j],ring[j]],upper)
lower=part('Lower_Plate',1);plate(lower,False)
lid=part('Upper_Hide_Plate',2);plate(lid,True)
frame=part('Bloodgold_Frame',0)
for upper in (False,True):
    outer=[(x,(top_y(z)+.012 if upper else .45),z) for x,z in outline]
    inner=[(x*.87,y,z*.91-.025) for x,y,z in outer]
    for i in range(len(outer)):
        j=(i+1)%len(outer); face(frame,[outer[i],outer[j],inner[j],inner[i]],upper)
        face(frame,[(outer[i][0],outer[i][1]-.045,outer[i][2]),(outer[j][0],outer[j][1]-.045,outer[j][2]),outer[j],outer[i]],upper)
    # Broad cross braces, visibly cast instead of fine engraving.
    for z,width in [(-.54,.73),(-.12,.78)]:
        box(frame,(0,top_y(z)+.024 if upper else .425,z),(width,.028,.065),upper)
hide=part('Pleated_Hide',2)
rings=[]
for r in range(9):
    t=r/8;scale=1.0 if r%2 else .91
    rings.append([(x*scale,.445+(top_y(z)-.475)*t,z*scale) for x,z in outline])
for r in range(8):
    for i in range(len(outline)):
        j=(i+1)%len(outline);face(hide,[rings[r][i],rings[r][j],rings[r+1][j],rings[r+1][i]],True)
stand=part('Stand_and_Hinges',0)
for x in [-.32,.32]:
    for z in [-.58,.22]:
        tube(stand,(x*1.12,.06,z),(x,.43,z),.045,sides=6)
        box(stand,(x*1.12,.045,z),(.22,.07,.18))
for z in [-.58,.22]:box(stand,(0,.18,z),(.70,.06,.07))
tube(stand,(-.24,.57,.47),(.24,.57,.47),.055,sides=10)
for x in [-.24,.24]:tube(stand,(x,.57,.47),(x*1.12,.57,.47),.082,sides=8)
lever=part('Pressure_Handle',0)
for x in [-.18,.18]:tube(lever,(x,.84,-.60),(x,.91,-.96),.027,sides=6,flex=True)
tube(lever,(-.23,.91,-.96),(.23,.91,-.96),.039,sides=8,flex=True)
nozzle=part('Nozzle',0)
tube(nozzle,(0,.57,.48),(0,.60,.78),.115,.075,sides=8)
tube(nozzle,(0,.60,.78),(0,.62,.98),.075,.057,sides=8,caps=False)
mouth=part('Nozzle_Mouth',1);tube(mouth,(0,.618,.965),(0,.62,.984),.048,sides=8)
thread=part('Thread_Bindings',3)
for side in [-1,1]:
    for z,x in [(-.65,.36),(-.47,.425),(-.28,.428),(-.09,.407),(.09,.355),(.27,.293)]:
        y=top_y(z)+.024
        tube(thread,(side*(x-.035),y-.004,z-.035),(side*(x+.013),y+.006,z+.035),.008,sides=4,flex=True)
core=part('Frostcore',4)
# Small octahedral core seated above the nozzle, no oversized ornament.
c=np.array([0,.745,.40]); v=[c+[0,.12,0],c+[0,-.06,0],c+[.065,0,0],c+[0,0,.065],c+[-.065,0,0],c+[0,0,-.065]]
for i,j in [(2,3),(3,4),(4,5),(5,2)]:face(core,[v[0],v[j],v[i]]);face(core,[v[1],v[i],v[j]])
cage=part('Core_Socket',0);tube(cage,(0,.66,.40),(0,.71,.40),.09,sides=8)
for x,z in [(.076,.4),(-.076,.4),(0,.476),(0,.324)]:tube(cage,(x,.69,z),(x*.72,.78,.4+(z-.4)*.72),.012,sides=5)
studs=part('Frame_Studs',1)
for x,z in [(.34,-.57),(-.34,-.57),(.37,-.12),(-.37,-.12),(.15,.41),(-.15,.41)]:
    tube(studs,(x,top_y(z)+.03,z),(x,top_y(z)+.045,z),.018,sides=6,flex=True)

def string(f,s):
    b=s.encode('utf8');n=len(b)
    while n>=128:f.write(bytes([(n&127)|128]));n>>=7
    f.write(bytes([n]));f.write(b)
with (ASSETS/'bellows.jbm').open('wb') as f:
    f.write(struct.pack('<ii',0x314d424a,len(PALETTE)))
    for i,(name,col,metal,gloss,glow) in enumerate(PALETTE):
        string(f,name);f.write(struct.pack('<fffi',metal,gloss,glow,64));f.write(textures[i].transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
    f.write(struct.pack('<i',len(parts)))
    for p in parts:
        string(f,p['name']);f.write(struct.pack('<iii',p['mat'],len(p['v']),len(p['idx'])//3))
        for v,n,uv,w in zip(p['v'],p['n'],p['uv'],p['w']):f.write(struct.pack('<9f',*v,*n,*uv,w))
        f.write(struct.pack('<%di'%len(p['idx']),*p['idx']))

# Portable source mesh plus materials.
with (MODEL/'JotunnsBellows.obj').open('w') as f:
    f.write('mtllib JotunnsBellows.mtl\n');offset=1
    for p in parts:
        f.write('o '+p['name']+'\nusemtl '+PALETTE[p['mat']][0]+'\n')
        for v in p['v']:f.write('v %f %f %f\n'%v)
        for uv in p['uv']:f.write('vt %f %f\n'%uv)
        for n in p['n']:f.write('vn %f %f %f\n'%n)
        for i in range(0,len(p['idx']),3):f.write('f '+' '.join('%d/%d/%d'%((j+offset,)*3) for j in p['idx'][i:i+3])+'\n')
        offset+=len(p['v'])
(MODEL/'JotunnsBellows.mtl').write_text(''.join('newmtl %s\nKd 1 1 1\nmap_Kd %s.png\n\n'%(a[0],a[0]) for a in PALETTE))

# glTF binary with a compression morph and looping sample animation.
blob=bytearray();views=[];accessors=[]
def chunk(data):
    while len(blob)%4:blob.append(0)
    off=len(blob);blob.extend(data);views.append({'buffer':0,'byteOffset':off,'byteLength':len(data)});return len(views)-1
def accessor(a,kind,component=5126,bounds=False):
    a=np.asarray(a,dtype='<f4' if component==5126 else '<u4');v=chunk(a.tobytes())
    d={'bufferView':v,'componentType':component,'count':len(a),'type':kind}
    if bounds:d.update(min=np.min(a,axis=0).reshape(-1).tolist(),max=np.max(a,axis=0).reshape(-1).tolist())
    accessors.append(d);return len(accessors)-1
images=[]
for t in textures:
    b=io.BytesIO();t.save(b,format='PNG');images.append({'bufferView':chunk(b.getvalue()),'mimeType':'image/png'})
materials=[]
for i,(name,col,metal,gloss,glow) in enumerate(PALETTE):
    materials.append({'name':name,'pbrMetallicRoughness':{'baseColorTexture':{'index':i},'metallicFactor':metal,'roughnessFactor':1-gloss},'emissiveFactor':[.15*glow,.6*glow,.85*glow]})
meshes=[];nodes=[];channels=[];samplers=[]
times=accessor([[i*.125] for i in range(33)],'SCALAR',bounds=True)
values=accessor([[.5-.5*math.cos(i*2*math.pi/32)] for i in range(33)],'SCALAR')
for p in parts:
    v=np.array(p['v']);n=np.array(p['n']);v[:,2]*=-1;n[:,2]*=-1
    uv=np.array(p['uv']);uv[:,1]=1-uv[:,1]
    idx=np.array(p['idx']).reshape(-1,3)[:,[0,2,1]].reshape(-1)
    prim={'attributes':{'POSITION':accessor(v,'VEC3',bounds=True),'NORMAL':accessor(n,'VEC3'),'TEXCOORD_0':accessor(uv,'VEC2')},'indices':accessor(idx,'SCALAR',5125),'material':p['mat']}
    moving=max(p['w'])>0
    if moving:
        delta=np.zeros_like(v);delta[:,1]=-.11*np.array(p['w']);prim['targets']=[{'POSITION':accessor(delta,'VEC3',bounds=True)}]
    mesh={'name':p['name'],'primitives':[prim]}
    if moving:
        mesh.update(weights=[0],extras={'targetNames':['Compression']})
        channels.append({'sampler':len(samplers),'target':{'node':len(nodes),'path':'weights'}});samplers.append({'input':times,'output':values,'interpolation':'LINEAR'})
    nodes.append({'name':p['name'],'mesh':len(meshes)});meshes.append(mesh)
gltf={'asset':{'version':'2.0','generator':'JotunnsBellows original procedural model'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'materials':materials,'textures':[{'source':i,'sampler':0} for i in range(len(images))],'samplers':[{'magFilter':9728,'minFilter':9984,'wrapS':10497,'wrapT':10497}],'images':images,'animations':[{'name':'Bellows_Pump_Preview','samplers':samplers,'channels':channels}],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':accessors}
j=json.dumps(gltf,separators=(',',':')).encode();j+=b' '*((-len(j))%4);blob+=b'\0'*((-len(blob))%4)
(MODEL/'JotunnsBellows.glb').write_bytes(struct.pack('<III',0x46546c67,2,12+8+len(j)+8+len(blob))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(blob),0x004e4942)+blob)

# Render the actual mesh with a z-buffer and its texture coordinates.
def render(size=1000,angle=38,compressed=0,transparent=False):
    w=size;h=int(size*.8);bg=(23,29,32,255)
    canvas=np.zeros((h,w,4),np.uint8);canvas[:]=[0,0,0,0] if transparent else bg
    depth=np.full((h,w),-1e9)
    a=math.radians(angle);eye=np.array([math.sin(a),.62,math.cos(a)]);eye/=np.linalg.norm(eye)
    right=np.cross([0,1,0],eye);right/=np.linalg.norm(right);up=np.cross(eye,right)
    light=np.array([-.4,.9,.6]);light/=np.linalg.norm(light);scale=size*.49
    for p in parts:
        verts=np.array(p['v']);verts[:,1]-=compressed*.11*np.array(p['w']);verts-=np.array([0,.47,-.02])
        screen=np.array([verts@right*scale+w/2,-verts@up*scale+h/2,verts@eye]).T
        tex=np.array(textures[p['mat']]);uvs=np.array(p['uv']);norms=np.array(p['n'])
        for tri in np.array(p['idx']).reshape(-1,3):
            pts=screen[tri];normal=norms[tri[0]]
            if normal@eye<=0:continue
            x0=max(0,int(pts[:,0].min()));x1=min(w-1,int(math.ceil(pts[:,0].max())))
            y0=max(0,int(pts[:,1].min()));y1=min(h-1,int(math.ceil(pts[:,1].max())))
            if x1<x0 or y1<y0:continue
            xx,yy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            ax,ay=pts[0,:2];bx,by=pts[1,:2];cx,cy=pts[2,:2]
            den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
            if abs(den)<1e-6:continue
            u=((by-cy)*(xx-cx)+(cx-bx)*(yy-cy))/den;v=((cy-ay)*(xx-cx)+(ax-cx)*(yy-cy))/den;t=1-u-v
            z=u*pts[0,2]+v*pts[1,2]+t*pts[2,2]
            mask=(u>=0)&(v>=0)&(t>=0)&(z>depth[y0:y1+1,x0:x1+1])
            if not mask.any():continue
            tx=(u*uvs[tri[0],0]+v*uvs[tri[1],0]+t*uvs[tri[2],0])*64
            ty=(u*uvs[tri[0],1]+v*uvs[tri[1],1]+t*uvs[tri[2],1])*64
            color=tex[(63-np.floor(ty).astype(int))%64,np.floor(tx).astype(int)%64,:3].astype(float)
            shade=.48+.65*max(0,float(normal@light))+.13*max(0,float(normal@eye))
            half=light+eye;half/=np.linalg.norm(half)
            spec=PALETTE[p['mat']][2]*max(0,float(normal@half))**18*50
            color=np.clip(color*shade+spec+np.array([8,15,19])*PALETTE[p['mat']][4],0,255).astype(np.uint8)
            region=canvas[y0:y1+1,x0:x1+1];region[mask,:3]=color[mask];region[mask,3]=255
            depth[y0:y1+1,x0:x1+1][mask]=z[mask]
    return Image.fromarray(canvas)
front=render();front.save(PREVIEW/'bellows-three-quarter.png')
side=render(angle=100);side.save(PREVIEW/'bellows-side.png')
closed=render(compressed=1);closed.save(PREVIEW/'bellows-compressed.png')
icon=render(384,transparent=True);bbox=icon.getbbox();icon=icon.crop(bbox);icon.thumbnail((116,116),Image.Resampling.LANCZOS)
square=Image.new('RGBA',(128,128));square.alpha_composite(icon,((128-icon.width)//2,(128-icon.height)//2));square.save(ASSETS/'icon.png')
(ASSETS/'icon.rgba').write_bytes(square.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
try: font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
except:font=small=ImageFont.load_default()
sheet=Image.new('RGB',(1500,880),(23,29,32));d=ImageDraw.Draw(sheet)
d.text((40,24),"JÖTUNN'S BELLOWS  /  MODEL STUDY",font=font,fill=(224,204,166))
sheet.paste(front.resize((900,720)),(0,100));sheet.paste(side.resize((580,464)),(900,80));sheet.paste(closed.resize((500,400)),(950,435))
d.text((45,790),'Bloodgold frame  ·  Moose hide chamber  ·  Nornathread seams  ·  Frostcore',font=small,fill=(183,193,192))
d.text((45,823),'Actual mesh preview. Final materials and lighting must be checked in Valheim.',font=small,fill=(136,154,158))
d.text((990,510),'Compressed pose',font=small,fill=(183,193,192))
sheet.save(PREVIEW/'model-sheet.png')
thumb=front.resize((256,205));package=Image.new('RGB',(256,256),(23,29,32));package.paste(thumb,(0,20));dd=ImageDraw.Draw(package);dd.text((12,224),'JOTUNN\'S BELLOWS',font=small,fill=(224,204,166));package.save(ROOT/'Thunderstore'/'icon.png')
allv=np.concatenate([np.array(p['v']) for p in parts]);stats={'vertices':sum(len(p['v']) for p in parts),'triangles':sum(len(p['idx'])//3 for p in parts),'parts':len(parts),'materials':len(PALETTE),'textures':'5 × 64 × 64 RGBA, point filtered','bounds_min':allv.min(0).tolist(),'bounds_max':allv.max(0).tolist(),'dimensions_metres':(allv.max(0)-allv.min(0)).tolist()}
(MODEL/'model-stats.json').write_text(json.dumps(stats,indent=2));print(json.dumps(stats,indent=2))
