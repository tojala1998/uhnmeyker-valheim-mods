"""Portable textured GLB of the same runtime mesh, with a floating-crystal preview animation."""
import table as model
import json,struct,math,io
import numpy as np
blob=bytearray();views=[];accessors=[]
def data(b):
 while len(blob)%4:blob.append(0)
 i=len(views);views.append({'buffer':0,'byteOffset':len(blob),'byteLength':len(b)});blob.extend(b);return i
def accessor(a,typ,component=5126):
 a=np.array(a,dtype='<u4' if component==5125 else '<f4');i=len(accessors)
 d={'bufferView':data(a.tobytes()),'componentType':component,'count':len(a),'type':typ}
 if typ!='SCALAR' or component==5126:d.update(min=a.min(axis=0).reshape(-1).tolist(),max=a.max(axis=0).reshape(-1).tolist())
 accessors.append(d);return i
images=[];materials=[]
for i,(name,metal,gloss,emission,col) in enumerate(model.M):
 b=io.BytesIO();model.textures[i].save(b,format='PNG');images.append({'bufferView':data(b.getvalue()),'mimeType':'image/png'})
 mat={'name':name,'pbrMetallicRoughness':{'baseColorTexture':{'index':i},'metallicFactor':metal,'roughnessFactor':1-gloss}}
 if emission:mat['emissiveFactor']=[.15*emission,.6*emission,.85*emission]
 materials.append(mat)
meshes=[];nodes=[];crystal=None
for (name,mat),(v,ix) in model.parts.items():
 a=np.array(v);texcoord=a[:,6:8].copy();texcoord[:,1]=1-texcoord[:,1]
 primitive={'attributes':{'POSITION':accessor(a[:,:3],'VEC3'),'NORMAL':accessor(a[:,3:6],'VEC3'),'TEXCOORD_0':accessor(texcoord,'VEC2')},'indices':accessor(ix,'SCALAR',5125),'material':mat}
 meshes.append({'name':name,'primitives':[primitive]});node={'name':name,'mesh':len(meshes)-1}
 if name=='Crystal':node['translation']=[0,1.82,0];crystal=len(nodes)
 nodes.append(node)
times=np.linspace(0,45,181);translations=[[0,1.82+math.sin(t*.8)*.015,0] for t in times];rotations=[[0,math.sin(math.radians(t*8)/2),0,math.cos(math.radians(t*8)/2)] for t in times]
ti=accessor(times,'SCALAR');tr=accessor(translations,'VEC3');rot=accessor(rotations,'VEC4')
doc={'asset':{'version':'2.0','generator':'JotunnsFocus original model authoring'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'materials':materials,'images':images,'textures':[{'source':i,'sampler':0} for i in range(len(images))],'samplers':[{'magFilter':9728,'minFilter':9728,'wrapS':10497,'wrapT':10497}],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':accessors,'animations':[{'name':'Crystal idle preview','samplers':[{'input':ti,'output':tr,'interpolation':'LINEAR'},{'input':ti,'output':rot,'interpolation':'LINEAR'}],'channels':[{'sampler':0,'target':{'node':crystal,'path':'translation'}},{'sampler':1,'target':{'node':crystal,'path':'rotation'}}]}]}
js=json.dumps(doc,separators=(',',':')).encode()
while len(js)%4:js+=b' '
while len(blob)%4:blob.append(0)
out=struct.pack('<III',0x46546c67,2,12+8+len(js)+8+len(blob))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(blob),0x004e4942)+blob
(model.P/'ModelSource/JotunnsFocus.glb').write_bytes(out);print('Exported GLB',len(out))
