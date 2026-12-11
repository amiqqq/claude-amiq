import json,struct,numpy as np,base64
def qm(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def nmat(nd):
    if 'matrix' in nd:return np.array(nd['matrix'],float).reshape(4,4).T
    M=np.eye(4);M[:3,:3]=qm(nd.get('rotation',[0,0,0,1]))@np.diag(nd.get('scale',[1,1,1]));M[:3,3]=nd.get('translation',[0,0,0]);return M
def worlds(g):
    W={};par={}
    for i,n in enumerate(g['nodes']):
        for c in n.get('children',[]):par[c]=i
    def w(i):
        if i in W:return W[i]
        M=nmat(g['nodes'][i]);W[i]=(w(par[i])@M) if i in par else M;return W[i]
    for i in range(len(g['nodes'])):w(i)
    return W,par
def loadglb(f):
    b=open(f,'rb').read();l=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+l]),b[20+l+8:]
def loadgltfjson(f):
    g=json.load(open(f));return g,base64.b64decode(g['buffers'][0]['uri'].split(',')[1])
CT={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(g,bin0,i):
    a=g['accessors'][i];bv=g['bufferViews'][a['bufferView']];o=(bv.get('byteOffset') or 0)+(a.get('byteOffset') or 0)
    n=NC[a['type']];dt=np.dtype(CT[a['componentType']]);st=bv.get('byteStride')
    if st and st!=n*dt.itemsize:
        raw=np.frombuffer(bin0,np.uint8,st*(a['count']-1)+n*dt.itemsize,o)
        return np.lib.stride_tricks.as_strided(raw,(a['count'],n*dt.itemsize),(st,1)).copy().view(dt).reshape(a['count'],n)
    return np.frombuffer(bin0,dt,a['count']*n,o).reshape(a['count'],n)
