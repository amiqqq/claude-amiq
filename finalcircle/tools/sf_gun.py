# Sketchfab GLB -> one mesh / one material GLB, long axis = Z, muzzle at -Z, up = +Y, length 1
import sys,os,json,struct,numpy as np,cv2
src,dst=sys.argv[1],sys.argv[2]
OPT=sys.argv[3] if len(sys.argv)>3 else ''  # 'flip' = turn front/back, 'skip=3,5' = leave out these nodes
SKIP={int(x) for x in OPT.split('skip=')[1].split(':')[0].split(',')} if 'skip=' in OPT else set()
b=open(src,'rb').read();jl=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+jl]);bin0=b[20+jl+8:]
CT={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=g['accessors'][i];bv=g['bufferViews'][a['bufferView']];o=(bv.get('byteOffset') or 0)+(a.get('byteOffset') or 0)
    n=NC[a['type']];dt=np.dtype(CT[a['componentType']]);st=bv.get('byteStride')
    if st and st!=n*dt.itemsize:
        raw=np.frombuffer(bin0,np.uint8,st*(a['count']-1)+n*dt.itemsize,o)
        arr=np.lib.stride_tricks.as_strided(raw,(a['count'],n*dt.itemsize),(st,1)).copy().view(dt).reshape(a['count'],n)
    else: arr=np.frombuffer(bin0,dt,a['count']*n,o).reshape(a['count'],n)
    arr=arr.astype(np.float64)
    if a.get('normalized') and dt!=np.float32: arr/=np.iinfo(dt).max
    return arr
def qm(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mat(nd):
    if 'matrix' in nd:return np.array(nd['matrix']).reshape(4,4).T
    M=np.eye(4);M[:3,:3]=qm(nd.get('rotation',[0,0,0,1]))@np.diag(nd.get('scale',[1,1,1]));M[:3,3]=nd.get('translation',[0,0,0]);return M
P=[];N=[];U=[];I=[];off=0
def walk(ni,PM):
    global off
    nd=g['nodes'][ni];M=PM@mat(nd)
    if 'mesh' in nd and ni not in SKIP:
        for p in g['meshes'][nd['mesh']]['primitives']:
            if p.get('mode',4)!=4:continue
            pos=acc(p['attributes']['POSITION'])
            nor=acc(p['attributes']['NORMAL']) if 'NORMAL' in p['attributes'] else np.zeros_like(pos)
            uv=acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else np.zeros((len(pos),2))
            idx=acc(p['indices']).ravel().astype(np.int64) if 'indices' in p else np.arange(len(pos))
            pos=pos@M[:3,:3].T+M[:3,3];nm=np.linalg.inv(M[:3,:3]).T;nor=nor@nm.T
            if np.linalg.det(M[:3,:3])<0: idx=idx.reshape(-1,3)[:,::-1].ravel()
            P.append(pos);N.append(nor);U.append(uv);I.append(idx+off);off+=len(pos)
    for c in nd.get('children',[]):walk(c,M)
for r in g['scenes'][g.get('scene',0)]['nodes']:walk(r,np.eye(4))
P=np.vstack(P);N=np.vstack(N);U=np.vstack(U);I=np.concatenate(I)
N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
# orientation
ext=np.ptp(P,0);order=np.argsort(ext)  # small, mid, long
ez=np.eye(3)[order[2]];ey=np.eye(3)[order[1]]
c=(P.max(0)+P.min(0))/2;Q=P-c
z=Q@ez;L=np.ptp(z);t=(z-z.min())/L
yv=Q@ey
lo,hi=t<.12,t>.88
if np.ptp(yv[lo])>np.ptp(yv[hi]): ez=-ez;z=-z;lo,hi=hi,lo   # muzzle = thin end -> -Z
if 'flip' in OPT: ez=-ez;z=-z;lo,hi=hi,lo
ym=yv[lo].mean()
if ym<(yv.min()+yv.max())/2: ey=-ey               # barrel sits near the top
ex=np.cross(ey,ez);R=np.stack([ex,ey,ez])          # rows: new axes
P2=(Q@R.T)/L;N2=N@R.T
P2-= (P2.max(0)+P2.min(0))/2
# textures
mt=g['materials'][0];pbr=mt.get('pbrMetallicRoughness',{})
def img(texinfo,px,name):
    if not texinfo:return None
    im=g['images'][g['textures'][texinfo['index']]['source']];bv=g['bufferViews'][im['bufferView']]
    a=cv2.imdecode(np.frombuffer(bin0,np.uint8,bv['byteLength'],bv.get('byteOffset',0)),cv2.IMREAD_COLOR)
    if a.shape[0]>px:a=cv2.resize(a,(px,px),interpolation=cv2.INTER_AREA)
    ok,e=cv2.imencode('.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,87]);return e.tobytes()
T={'base':img(pbr.get('baseColorTexture'),1024,'b'),'nor':img(mt.get('normalTexture'),1024,'n'),'mr':img(pbr.get('metallicRoughnessTexture'),512,'m')}
# build glb
chunks=[];bvs=[];accs=[]
def add(data,target=None):
    o=sum(len(x) for x in chunks);pad=(-len(data))%4;chunks.append(data+b'\0'*pad);v={'buffer':0,'byteOffset':o,'byteLength':len(data)}
    if target:v['target']=target
    bvs.append(v);return len(bvs)-1
nv=len(P2)
accs.append({'bufferView':add(P2.astype('<f4').tobytes(),34962),'componentType':5126,'count':nv,'type':'VEC3','min':P2.min(0).tolist(),'max':P2.max(0).tolist()})
accs.append({'bufferView':add(N2.astype('<f4').tobytes(),34962),'componentType':5126,'count':nv,'type':'VEC3'})
accs.append({'bufferView':add(U.astype('<f4').tobytes(),34962),'componentType':5126,'count':nv,'type':'VEC2'})
accs.append({'bufferView':add(I.astype('<u4').tobytes(),34963),'componentType':5125,'count':int(I.size),'type':'SCALAR'})
images=[];textures=[];m2={'name':'gun','pbrMetallicRoughness':{'metallicFactor':pbr.get('metallicFactor',1),'roughnessFactor':pbr.get('roughnessFactor',1)}}
if 'baseColorFactor' in pbr:m2['pbrMetallicRoughness']['baseColorFactor']=pbr['baseColorFactor']
def tex(k):
    images.append({'bufferView':add(T[k]),'mimeType':'image/jpeg'});textures.append({'source':len(images)-1,'sampler':0});return {'index':len(textures)-1}
if T['base']:m2['pbrMetallicRoughness']['baseColorTexture']=tex('base')
if T['nor']:m2['normalTexture']=tex('nor')
if T['mr']:m2['pbrMetallicRoughness']['metallicRoughnessTexture']=tex('mr')
J={'asset':{'version':'2.0','generator':'finalcircle gunconv.py'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':os.path.basename(dst)}],
 'meshes':[{'primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],'materials':[m2],
 'textures':textures,'images':images,'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}],
 'accessors':accs,'bufferViews':bvs,'buffers':[{'byteLength':sum(len(x) for x in chunks)}]}
js=json.dumps(J).encode();js+=b' '*((-len(js))%4);bb=b''.join(chunks)
out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(bb))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bb),0x004E4942)+bb
os.makedirs(os.path.dirname(dst),exist_ok=True);open(dst,'wb').write(out)
print(os.path.basename(src),'tris',len(I)//3,'ext',(np.ptp(P2,0)).round(3),'KB',len(out)//1024,'tex',{k:(len(v)//1024 if v else 0) for k,v in T.items()})
