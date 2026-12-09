"""Usage: python Tools/extract_upstream.py path/to/Valheim-MissingPieces-main.zip
Requires UnityPy==1.25.4. Extracts only the two upstream stair meshes.
"""
import pathlib,sys,zipfile
import UnityPy
root=pathlib.Path(__file__).resolve().parents[1]
with zipfile.ZipFile(sys.argv[1]) as archive:
    name=next(n for n in archive.namelist() if n.endswith('/MissingPieces/missing_pieces'))
    env=UnityPy.load(archive.read(name))
go=next(v for k,v in env.container.items() if k.endswith('/stone_stair_corner.prefab')).deref()
found={}
def walk(obj):
    d=obj.read_typetree(); children=[]
    for c in d['m_Component']:
        o=obj.assets_file.objects[c['component']['m_PathID']];t=o.read_typetree()
        if o.type.name=='Transform':children=t['m_Children']
        if o.type.name in ('MeshFilter','MeshCollider'):
            key='outer-collider' if o.type.name=='MeshCollider' else 'outer'
            found.setdefault(key,obj.assets_file.objects[t['m_Mesh']['m_PathID']])
    for c in children:
        tr=obj.assets_file.objects[c['m_PathID']].read_typetree()
        walk(obj.assets_file.objects[tr['m_GameObject']['m_PathID']])
walk(go)
for name in ('outer','outer-collider'):
    dest=root/'Reference'/(name+'.obj');dest.parent.mkdir(exist_ok=True)
    dest.write_text(found[name].read().export(),encoding='utf-8')
    print(dest)
