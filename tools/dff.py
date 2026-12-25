import struct, numpy as np
def chunks(d,o,end):
    while o+12<=end:
        t,s,v=struct.unpack('<III',d[o:o+12]); yield t,o+12,s; o+=12+s
def find(d,o,end,t):
    for tt,oo,ss in chunks(d,o,end):
        if tt==t: return oo,ss
    return None
def parse(path):
    d=open(path,'rb').read()
    _,co,cs=next(chunks(d,0,len(d)))
    frames=[];names=[];geos=[];atoms=[]
    for t,o,s in chunks(d,co,co+cs):
        if t==0x0e:  # frame list
            so,ss=find(d,o,o+s,1); n=struct.unpack('<I',d[so:so+4])[0]; p=so+4
            for i in range(n):
                f=struct.unpack('<9f3fiI',d[p:p+56]); p+=56
                R=np.array(f[0:9]).reshape(3,3); T=np.array(f[9:12]); frames.append((R,T,f[12]))
            # names from extensions
            k=0
            for tt,oo,sz in chunks(d,so+ss,o+s):
                if tt==3:
                    nm=''
                    for t2,o2,s2 in chunks(d,oo,oo+sz):
                        if t2==0x253f2fe: nm=d[o2:o2+s2].decode('latin1')
                    names.append(nm)
        elif t==0x1a:
            for tt,oo,sz in chunks(d,o,o+s):
                if tt==0x0f: geos.append(geom(d,oo,sz))
        elif t==0x14:
            so,ss=find(d,o,o+s,1); fi,gi,fl,_=struct.unpack('<4I',d[so:so+16]); atoms.append((fi,gi,fl))
    # world matrices
    W=[]
    for i,(R,T,par) in enumerate(frames):
        M=np.eye(4); M[:3,:3]=R.T; M[:3,3]=T   # rows of RW matrix are right/up/at -> columns
        if par>=0: M=W[par]@M
        W.append(M)
    return names,frames,W,geos,atoms
def geom(d,o,s):
    so,ss=find(d,o,o+s,1)
    fmt,nt,nv,nm=struct.unpack('<4I',d[so:so+16]); p=so+16
    nuv=(fmt>>16)&0xff or (2 if fmt&0x80 else 1 if fmt&4 else 0)
    native=bool(fmt&0x01000000)
    G={'fmt':fmt}
    if fmt&8: G['pre']=np.frombuffer(d,np.uint8,4*nv,p).reshape(nv,4); p+=4*nv
    uv=[]
    for k in range(nuv): uv.append(np.frombuffer(d,np.float32,2*nv,p).reshape(nv,2)); p+=8*nv
    G['uv']=uv[0] if uv else np.zeros((nv,2),np.float32)
    tri=np.frombuffer(d,np.uint16,4*nt,p).reshape(nt,4); p+=8*nt
    G['tri']=np.stack([tri[:,1],tri[:,0],tri[:,3]],1); G['tmat']=tri[:,2]
    p+=24
    G['v']=np.frombuffer(d,np.float32,3*nv,p).reshape(nv,3); p+=12*nv
    G['n']=np.frombuffer(d,np.float32,3*nv,p).reshape(nv,3) if fmt&16 else None
    # materials
    mo,ms=find(d,so+ss,o+s,8)
    mats=[]
    for t,oo,sz in chunks(d,mo,mo+ms):
        if t==7:
            mso,mss=find(d,oo,oo+sz,1)
            col=struct.unpack('<4B',d[mso+4:mso+8]); textured=struct.unpack('<I',d[mso+12:mso+16])[0]
            tex=None
            if textured:
                to,ts=find(d,mso+mss,oo+sz,6)
                so2,ss2=find(d,to,to+ts,1); no,ns=find(d,so2+ss2,to+ts,2)
                tex=d[no:no+ns].split(b'\0')[0].decode('latin1')
            mats.append((col,tex))
    # material index list maps per-material
    G['mats']=mats
    # BinMesh PLG (0x50E): the real per-material triangle lists (mobile models leave tri material ids at 0)
    try:
        eo,es=find(d,mo+ms,o+s,3)
        bo,bs=find(d,eo,eo+es,0x50E)
        flags,nmesh,tot=struct.unpack('<3I',d[bo:bo+12]); q=bo+12; T=[]; M=[]
        for _ in range(nmesh):
            ni,mi=struct.unpack('<2I',d[q:q+8]); q+=8; idx=np.frombuffer(d,np.uint32,ni,q); q+=4*ni
            if flags&1:
                for k in range(ni-2):
                    a_,b_,c_=int(idx[k]),int(idx[k+1]),int(idx[k+2])
                    if a_==b_ or b_==c_ or a_==c_: continue
                    T.append((a_,b_,c_) if k%2==0 else (b_,a_,c_)); M.append(mi)
            else:
                for k in range(0,ni-2,3): T.append((int(idx[k]),int(idx[k+1]),int(idx[k+2]))); M.append(mi)
        if T and len(set(M))>1 or (T and len(G['tri'])==0):
            G['tri']=np.array(T,np.int64); G['tmat']=np.array(M,np.int64)
    except Exception:
        pass
    return G
if __name__=='__main__':
    import sys
    names,frames,W,geos,atoms=parse(sys.argv[1])
    for i,n in enumerate(names): print(i,n,frames[i][2],np.round(W[i][:3,3],2))
    for a in atoms: print('atom frame',a[0],names[a[0]],'geo',a[1],len(geos[a[1]]['v']),len(geos[a[1]]['tri']))
