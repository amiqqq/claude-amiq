# Mixamo character (FBX->GLB via tools/fbx2glb.html) -> game GLB on Vanguard's bone axes, own joint positions
import sys,os,json,struct,numpy as np,cv2
sys.path.insert(0,os.path.dirname(__file__));from mx_skel import *
src,texdir,van,out,cell,tex_px,name=sys.argv[1:8];cell=float(cell);tex_px=int(tex_px);UVK=float(sys.argv[9]) if len(sys.argv)>9 else 40
g,b=loadglb(src);v,vb=loadgltfjson(van)
Ws,_=worlds(g);Wv,pv=worlds(v)
sname=lambda n:n.get('name','').replace(':','')
sidx={sname(n):i for i,n in enumerate(g['nodes'])};vidx={sname(n):i for i,n in enumerate(v['nodes'])}
vj=[v['nodes'][j] for j in v['skins'][0]['joints']];vjn=[sname(n) for n in vj]
# --- swat geometry (shared attribute accessors) ---
mi=[i for i,n in enumerate(g['nodes']) if 'mesh' in n][0];M=Ws[mi]
pr=g['meshes'][g['nodes'][mi]['mesh']]['primitives'];a0=pr[0]['attributes']
P=acc(g,b,a0['POSITION']).astype(float);N=acc(g,b,a0['NORMAL']).astype(float);U=acc(g,b,a0['TEXCOORD_0']).astype(float)
J=acc(g,b,a0['JOINTS_0']).astype(int);Wt=acc(g,b,a0['WEIGHTS_0']).astype(float)
if g['accessors'][a0['WEIGHTS_0']]['componentType']!=5126:Wt/=255.
pm=np.load(sys.argv[8]);tm=np.repeat(pm['mats'],pm['sizes']-2)  # material id per triangle (FBX polygon order = FBXLoader fan order)
I=np.arange(len(P)).reshape(-1,3);assert len(I)==len(tm),(len(I),len(tm))
I0=I[tm==0];I1=I[tm==1]
P=P@M[:3,:3].T+M[:3,3];N=N@np.linalg.inv(M[:3,:3])
# which vertices belong to material 1 -> atlas right half
m1=np.zeros(len(P),bool);m1[I1.ravel()]=True
both=np.zeros(len(P),bool);both[I0.ravel()]=True;print('verts in both mats',int((both&m1).sum()))
U=U.copy();U[:,0]=U[:,0]*.5+np.where(m1,.5,0)
I=np.vstack([I0,I1])
# --- joints remap to vanguard list (extra end bones -> nearest ancestor in list) ---
sj=[g['nodes'][j] for j in g['skins'][0]['joints']];sjn=[sname(n) for n in sj]
par={}
for i,n in enumerate(g['nodes']):
    for c in n.get('children',[]):par[c]=i
def mapj(k):
    i=g['skins'][0]['joints'][k]
    while sname(g['nodes'][i]) not in vjn:i=par[i]
    return vjn.index(sname(g['nodes'][i]))
jm=np.array([mapj(k) for k in range(len(sj))]);J=jm[J]
# --- placement: turn 180 deg around Y, scale to vanguard's head height (metres) ---
R=np.diag([-1,1,-1]).astype(float)
hs=Ws[sidx['mixamorigHead']][1,3]-0;hv=Wv[vidx['mixamorigHead']][1,3]
k=hv/hs;print('scale',k)
P=(P@R.T)*k;N=N@R.T;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
# --- new skeleton: vanguard world rotation(+scale), swat joint world position ---
Wn={}
for n in vjn:
    Wnew=Wv[vidx[n]].copy();Wnew[:3,3]=(R@Ws[sidx[n]][:3,3])*k;Wn[n]=Wnew
# --- simplify (cluster, keep a real vertex per cluster) ---
def simplify(P,N,U,J,Wt,I,cell,uvk=UVK):
    if cell<=0:return P,N,U,J,Wt,I
    key=np.hstack([np.floor(P/cell),np.floor(U*uvk)]).astype(np.int64)
    _,cid,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True);cid=cid.ravel();kk=len(cnt)
    s=np.zeros((kk,3));np.add.at(s,cid,P);MP=s/cnt[:,None];d=np.linalg.norm(P-MP[cid],axis=1)
    o=np.lexsort((d,cid));first=o[np.r_[0,np.flatnonzero(np.diff(cid[o]))+1]];rep=np.empty(kk,np.int64);rep[cid[first]]=first
    sn=np.zeros((kk,3));np.add.at(sn,cid,N);sn/=np.maximum(np.linalg.norm(sn,axis=1,keepdims=True),1e-9)
    I2=cid[I];I2=I2[(I2[:,0]!=I2[:,1])&(I2[:,1]!=I2[:,2])&(I2[:,0]!=I2[:,2])]
    used=np.unique(I2);rm=-np.ones(kk,np.int64);rm[used]=np.arange(len(used))
    return P[rep][used],sn[used],U[rep][used],J[rep][used],Wt[rep][used],rm[I2]
P2,N2,U2,J2,W2,I2=simplify(P,N,U,J,Wt,I,cell)
print(name,'tris',len(I),'->',len(I2),'verts',len(P2))
W2=W2/np.maximum(W2.sum(1,keepdims=True),1e-9)
# --- textures: atlas 2:1 ---
def atlas(kind,px,lin=False):
    A_,B_=('1002','1001') if os.environ.get('SWAP') else ('1001','1002');L=cv2.imread(f'{texdir}/Ch15_{A_}_{kind}.png',cv2.IMREAD_COLOR);Rr=cv2.imread(f'{texdir}/Ch15_{B_}_{kind}.png',cv2.IMREAD_COLOR)
    L=cv2.resize(L,(px,px),interpolation=cv2.INTER_AREA);Rr=cv2.resize(Rr,(px,px),interpolation=cv2.INTER_AREA);return np.hstack([L,Rr])
texs={}
if tex_px>0:
    texs['base']=cv2.imencode('.jpg',atlas('Diffuse',tex_px),[cv2.IMWRITE_JPEG_QUALITY,88])[1].tobytes()
    texs['nor']=cv2.imencode('.jpg',atlas('Normal',tex_px),[cv2.IMWRITE_JPEG_QUALITY,90])[1].tobytes()
    gl=atlas('Glossiness',tex_px)[:,:,0];mr=np.zeros(gl.shape+(3,),np.uint8);mr[:,:,1]=255-gl  # roughness in G, metal 0
    texs['mr']=cv2.imencode('.jpg',mr,[cv2.IMWRITE_JPEG_QUALITY,88])[1].tobytes()
# --- write glb: node0 scene root group, node1 Character (vanguard TRS), bones, mesh node ---
nodes=[{'name':'Root','children':[1,2]}]
vc=vidx['Character'];cn=v['nodes'][vc];nodes.append({'name':'Character',**{kk:cn[kk] for kk in ('rotation','scale','translation') if kk in cn},'children':[]})
nodes.append({'name':name,'mesh':0,'skin':0})
bi={}
for n in vjn:bi[n]=len(nodes);nodes.append({'name':n})
def vparent(n):
    i=vidx[n];p=pv.get(i);return sname(v['nodes'][p]) if p is not None else None
for n in vjn:
    p=vparent(n);PW=Wn[p] if p in Wn else Wv[vc]
    L=np.linalg.inv(PW)@Wn[n];nd=nodes[bi[n]]
    nd['matrix']=L.T.ravel().tolist()
    (nodes[bi[p]] if p in Wn else nodes[1]).setdefault('children',[]).append(bi[n])
IBM=np.stack([np.linalg.inv(Wn[n]).T.ravel() for n in vjn]).astype('<f4')
chunks=[];bvs=[];accs=[]
def add(data,target=None):
    o=sum(len(x) for x in chunks);pad=(-len(data))%4;chunks.append(data+b'\0'*pad);d={'buffer':0,'byteOffset':o,'byteLength':len(data)}
    if target:d['target']=target
    bvs.append(d);return len(bvs)-1
nv=len(P2)
accs+=[{'bufferView':add(P2.astype('<f4').tobytes(),34962),'componentType':5126,'count':nv,'type':'VEC3','min':P2.min(0).tolist(),'max':P2.max(0).tolist()},
 {'bufferView':add(N2.astype('<f4').tobytes(),34962),'componentType':5126,'count':nv,'type':'VEC3'},
 {'bufferView':add(U2.astype('<f4').tobytes(),34962),'componentType':5126,'count':nv,'type':'VEC2'},
 {'bufferView':add(J2.astype('<u2').tobytes(),34962),'componentType':5123,'count':nv,'type':'VEC4'},
 {'bufferView':add(W2.astype('<f4').tobytes(),34962),'componentType':5126,'count':nv,'type':'VEC4'},
 {'bufferView':add(I2.astype('<u4').tobytes(),34963),'componentType':5125,'count':int(I2.size),'type':'SCALAR'},
 {'bufferView':add(IBM.tobytes()),'componentType':5126,'count':len(vjn),'type':'MAT4'}]
images=[];textures=[];mat={'name':name+'_mat','pbrMetallicRoughness':{'metallicFactor':0 if not texs else 1,'roughnessFactor':.85 if not texs else 1}}
def tex(kk):
    images.append({'bufferView':add(texs[kk]),'mimeType':'image/jpeg'});textures.append({'source':len(images)-1,'sampler':0});return {'index':len(textures)-1}
if texs:
    mat['pbrMetallicRoughness']['baseColorTexture']=tex('base');mat['normalTexture']=tex('nor');mat['pbrMetallicRoughness']['metallicRoughnessTexture']=tex('mr')
Jd={'asset':{'version':'2.0','generator':'finalcircle rebind.py'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':nodes,
 'meshes':[{'name':name,'primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2,'JOINTS_0':3,'WEIGHTS_0':4},'indices':5,'material':0}]}],
 'skins':[{'joints':[bi[n] for n in vjn],'inverseBindMatrices':6,'skeleton':1}],'materials':[mat],'accessors':accs,'bufferViews':bvs,'buffers':[{'byteLength':sum(len(x) for x in chunks)}]}
if texs:Jd.update(textures=textures,images=images,samplers=[{'magFilter':9729,'minFilter':9987}])
js=json.dumps(Jd).encode();js+=b' '*((-len(js))%4);bb=b''.join(chunks)
open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(bb))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bb),0x004E4942)+bb)
print(out,os.path.getsize(out)//1024,'KB')
