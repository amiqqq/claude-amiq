# Poly Haven glTF -> one merged, simplified glTF (vertex clustering that keeps UV islands apart)
import sys,os,json,struct,numpy as np,cv2
src,dst,cell,texpx=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]);UVK=float(sys.argv[5]) if len(sys.argv)>5 else 6
g=json.load(open(src));base=os.path.dirname(src);buf=open(os.path.join(base,g['buffers'][0]['uri']),'rb').read()
CT={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=g['accessors'][i];bv=g['bufferViews'][a['bufferView']];o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    n=NC[a['type']];dt=CT[a['componentType']];return np.frombuffer(buf,dt,a['count']*n,o).reshape(a['count'],n).astype(np.float64 if dt==np.float32 else np.int64)
def qm(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mat(nd):
    M=np.eye(4)
    if 'matrix' in nd:return np.array(nd['matrix']).reshape(4,4).T
    S=np.diag(nd.get('scale',[1,1,1]));R=qm(nd.get('rotation',[0,0,0,1]));M[:3,:3]=R@S;M[:3,3]=nd.get('translation',[0,0,0]);return M
P=[];N=[];U=[];I=[];off=0
def walk(ni,PM):
    global off
    nd=g['nodes'][ni];M=PM@mat(nd)
    if 'mesh' in nd:
        for p in g['meshes'][nd['mesh']]['primitives']:
            pos=acc(p['attributes']['POSITION']);nor=acc(p['attributes']['NORMAL']);uv=acc(p['attributes']['TEXCOORD_0']);idx=acc(p['indices']).ravel()
            pos=pos@M[:3,:3].T+M[:3,3];nor=nor@np.linalg.inv(M[:3,:3]);nor/=np.linalg.norm(nor,axis=1,keepdims=True)
            P.append(pos);N.append(nor);U.append(uv);I.append(idx+off);off+=len(pos)
    for c in nd.get('children',[]):walk(c,M)
for r in g['scenes'][g.get('scene',0)]['nodes']:walk(r,np.eye(4))
P=np.vstack(P);N=np.vstack(N);U=np.vstack(U);I=np.concatenate(I).reshape(-1,3)
t0=len(I)
if cell>0:
    key=np.hstack([np.floor(P/cell),np.floor(U*UVK)]).astype(np.int64)
    _,cid,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True);cid=cid.ravel();k=len(cnt)
    def avg(A):
        s=np.zeros((k,A.shape[1]));np.add.at(s,cid,A);return s/cnt[:,None]
    MP=avg(P);d=np.linalg.norm(P-MP[cid],axis=1);o=np.lexsort((d,cid));first=o[np.r_[0,np.flatnonzero(np.diff(cid[o]))+1]]
    rep=np.empty(k,np.int64);rep[cid[first]]=first  # the original vertex nearest the cluster's centre keeps its own position and UV
    N=avg(N);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);P,U=P[rep],U[rep]
    I=cid[I];I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
    I=np.unique(np.sort(I,axis=1)*0+I,axis=0) if False else I
    used=np.unique(I);rm=-np.ones(k,np.int64);rm[used]=np.arange(len(used));P,U,N,I=P[used],U[used],N[used],rm[I]
print(os.path.basename(src),'tris',t0,'->',len(I),'verts',len(P))
os.makedirs(os.path.dirname(dst),exist_ok=True);name=os.path.splitext(os.path.basename(dst))[0]
B=b''.join([P.astype('<f4').tobytes(),N.astype('<f4').tobytes(),U.astype('<f4').tobytes(),I.astype('<u4').tobytes()])
nv=len(P);ls=[nv*12,nv*12,nv*8,I.size*4];offs=np.cumsum([0]+ls[:-1])
open(os.path.join(os.path.dirname(dst),name+'.bin'),'wb').write(B)
# textures: downscale and keep
imgs=[]
for im in g['images']:
    fn=os.path.basename(im['uri']).replace('_1k','');a=cv2.imread(os.path.join(base,im['uri']),cv2.IMREAD_UNCHANGED)
    if a.shape[0]>texpx:a=cv2.resize(a,(texpx,texpx),interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(os.path.dirname(dst),fn),a,[cv2.IMWRITE_JPEG_QUALITY,85]);imgs.append({'uri':fn})
out={'asset':{'version':'2.0','generator':'finalcircle decim.py (from Poly Haven, CC0)'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':name}],
 'meshes':[{'primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],
 'materials':g['materials'][:1],'textures':g['textures'],'images':imgs,'samplers':g.get('samplers',[{}]),
 'buffers':[{'uri':name+'.bin','byteLength':len(B)}],
 'bufferViews':[{'buffer':0,'byteOffset':int(offs[i]),'byteLength':ls[i],**({'target':34962} if i<3 else {'target':34963})} for i in range(4)],
 'accessors':[{'bufferView':0,'componentType':5126,'count':nv,'type':'VEC3','min':P.min(0).tolist(),'max':P.max(0).tolist()},
  {'bufferView':1,'componentType':5126,'count':nv,'type':'VEC3'},{'bufferView':2,'componentType':5126,'count':nv,'type':'VEC2'},
  {'bufferView':3,'componentType':5125,'count':int(I.size),'type':'SCALAR'}]}
for k in ('extensionsUsed','extensionsRequired'):
    if k in g:out[k]=g[k]
json.dump(out,open(dst,'w'))
