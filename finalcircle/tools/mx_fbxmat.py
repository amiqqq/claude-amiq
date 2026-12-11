# read per-polygon material ids + polygon sizes from a binary FBX (no external libs)
import struct,zlib,numpy as np,sys
def parse(path):
    b=open(path,'rb').read();ver=struct.unpack('<I',b[23:27])[0];big=ver>=7500
    def node(o):
        if big:end,np_,pl=struct.unpack('<QQQ',b[o:o+24]);o+=24
        else:end,np_,pl=struct.unpack('<III',b[o:o+12]);o+=12
        nl=b[o];name=b[o+1:o+1+nl].decode('ascii','replace');o+=1+nl
        if end==0:return None,o
        props=[];p=o
        for _ in range(np_):
            t=chr(b[p]);p+=1
            if t in 'fdlib':
                n,enc,cl=struct.unpack('<III',b[p:p+12]);p+=12;raw=b[p:p+cl];p+=cl
                if enc:raw=zlib.decompress(raw)
                props.append(np.frombuffer(raw,{'f':'<f4','d':'<f8','l':'<i8','i':'<i4','b':'u1'}[t]))
            elif t in 'SR':l=struct.unpack('<I',b[p:p+4])[0];props.append(b[p+4:p+4+l]);p+=4+l
            else:
                sz={'Y':2,'C':1,'I':4,'F':4,'D':8,'L':8}[t];props.append(struct.unpack('<'+{'Y':'h','C':'B','I':'i','F':'f','D':'d','L':'q'}[t],b[p:p+sz])[0]);p+=sz
        kids=[];o=o+pl
        while o<end-(25 if big else 13)+1 and o<end:
            k,o2=node(o)
            if k is None:o=o2;break
            kids.append(k);o=o2
        return (name,props,kids),end
    o=27;top=[]
    while o<len(b)-200:
        n,o=node(o)
        if n is None:break
        top.append(n)
    return top
def find(n,name):
    out=[]
    for k in n[2]:
        if k[0]==name:out.append(k)
        out+=find(k,name)
    return out
if __name__=='__main__':
    top=parse(sys.argv[1]);root=('root',[],top)
    for gnode in find(root,'Geometry'):
        pvi=[k for k in gnode[2] if k[0]=='PolygonVertexIndex'][0][1][0]
        mats=[k for k in find(gnode,'Materials')]
        m=mats[0][1][0] if mats else None
        sizes=np.diff(np.r_[-1,np.flatnonzero(pvi<0)])
        print('polys',len(sizes),'tris',int((sizes-2).sum()),'mat ids',None if m is None else (len(m),np.bincount(m)))
        np.savez(sys.argv[2],sizes=sizes,mats=m)
