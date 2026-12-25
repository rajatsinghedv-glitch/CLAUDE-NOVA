import numpy as np, struct, sys, cv2, colorsys
from dff import parse
import tex
W,H=1280,760
def wheel_geo(path):
    names,frames,Wm,geos,atoms=parse(path)
    for fi,gi,fl in atoms:
        if names[fi].lower()=='wheel': return geos[gi]
def build(path,paint,paint2,wheel_from=None):
    names,frames,Wm,geos,atoms=parse(path)
    import copy
    if wheel_from:
        own=None
        for fi,gi,fl in atoms:
            if names[fi].lower()=='wheel': own=gi
        nw=dict(wheel_geo(wheel_from)); ov=geos[own]['v']; nv=nw['v']
        sc=(ov[:,2].max()-ov[:,2].min())/(nv[:,2].max()-nv[:,2].min())
        c=(nv.max(0)+nv.min(0))/2; oc=(ov.max(0)+ov.min(0))/2
        nw['v']=((nv-c)*sc+oc).astype(np.float32); geos[own]=nw
    tris=[]
    idx={n:i for i,n in enumerate(names)}
    def add(G,M,mirror=False):
        v=G['v'].astype(np.float64)
        if mirror: v=v*np.array([-1,1,1])
        vw=(M[:3,:3]@v.T).T+M[:3,3]
        for k,t in enumerate(G['tri']):
            mi=int(G['tmat'][k]); col,tn=G['mats'][mi] if mi<len(G['mats']) else ((255,255,255,255),None)
            c=np.array(col[:3],float)
            if tuple(col[:3])==(60,255,0): c=np.array(paint,float)
            elif tuple(col[:3])==(255,0,175): c=np.array(paint2,float)
            elif tuple(col[:3]) in ((255,175,0),(0,255,200)): c=np.array((255,250,235),float)
            elif tuple(col[:3]) in ((185,255,0),(255,60,0)): c=np.array((230,20,20),float)
            if tn and tn.lower().startswith('remap'): tn=None
            uv=G['uv'][list(t)] if t[0]!=t[1] else None
            tris.append((vw[list(t)],G['uv'][list(t)],c,tn,col[3]))
    for fi,gi,fl in atoms:
        n=names[fi].lower()
        if '_dam' in n or '_vlo' in n or n.endswith('vlo'): continue
        G=geos[gi]
        if n=='wheel':
            for wd,mir in (('wheel_rf_dummy',False),('wheel_rb_dummy',False),('wheel_lf_dummy',True),('wheel_lb_dummy',True)):
                if wd in idx:
                    M=Wm[idx[wd]].copy()
                    add(G,M,mir)
        else: add(G,Wm[fi])
    return tris
def look(eye,at):
    f=np.array(at,float)-eye; f/=np.linalg.norm(f); up=np.array([0,0,1.0])
    r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f)
    return np.stack([r,u,-f]),np.array(eye,float)
def render(tris,eye,at,fov=30,bg_top=(28,30,40),bg_bot=(10,10,14)):
    R,E=look(eye,at); fl=0.5*H/np.tan(np.radians(fov)/2)
    img=np.zeros((H,W,3),np.float32)
    for y in range(H): img[y]=(np.array(bg_top)+(np.array(bg_bot)-np.array(bg_top))*y/H)/255.0
    zb=np.full((H,W),np.inf,np.float32)
    L=np.array([-0.4,0.5,0.75]); L/=np.linalg.norm(L)
    order=[]
    for (P,UV,c,tn,a) in tris:
        cam=(R@(P-E).T).T; z=-cam[:,2]
        if (z<0.1).any(): continue
        sx=W/2+fl*cam[:,0]/z; sy=H/2-fl*cam[:,1]/z
        n=np.cross(P[1]-P[0],P[2]-P[0]); ln=np.linalg.norm(n)
        if ln<1e-9: continue
        n/=ln
        if np.dot(n,E-P.mean(0))<0: n=-n
        x0,x1=int(max(0,np.floor(sx.min()))),int(min(W-1,np.ceil(sx.max())))
        y0,y1=int(max(0,np.floor(sy.min()))),int(min(H-1,np.ceil(sy.max())))
        if x1<x0 or y1<y0: continue
        xs,ys=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5)
        d=(sy[1]-sy[2])*(sx[0]-sx[2])+(sx[2]-sx[1])*(sy[0]-sy[2])
        if abs(d)<1e-9: continue
        w0=((sy[1]-sy[2])*(xs-sx[2])+(sx[2]-sx[1])*(ys-sy[2]))/d
        w1=((sy[2]-sy[0])*(xs-sx[2])+(sx[0]-sx[2])*(ys-sy[2]))/d
        w2=1-w0-w1
        m=(w0>=-1e-4)&(w1>=-1e-4)&(w2>=-1e-4)
        if not m.any(): continue
        iz=w0/z[0]+w1/z[1]+w2/z[2]; zz=1/iz
        sub=zb[y0:y1+1,x0:x1+1]; m&=zz<sub
        if not m.any(): continue
        T=tex.get(tn); col=c/255.0; alpha=a/255.0
        if T is not None:
            u=(w0*UV[0,0]/z[0]+w1*UV[1,0]/z[1]+w2*UV[2,0]/z[2])*zz
            v=(w0*UV[0,1]/z[0]+w1*UV[1,1]/z[1]+w2*UV[2,1]/z[2])*zz
            th,tw=T.shape[:2]
            tx=(np.mod(u,1)*tw).astype(int)%tw; ty=(np.mod(v,1)*th).astype(int)%th
            s=T[ty,tx].astype(np.float32)/255
            rgb=s[...,:3]*col; alpha=s[...,3]*alpha
        else:
            rgb=np.broadcast_to(col,xs.shape+(3,)).copy(); alpha=np.full(xs.shape,alpha)
        lam=max(0.0,float(np.dot(n,L)))
        vdir=E-P.mean(0); vdir/=np.linalg.norm(vdir); h=L+vdir; h/=np.linalg.norm(h)
        spec=max(0.0,float(np.dot(n,h)))**40*0.55
        sky=0.5+0.5*n[2]
        sh=rgb*(0.30+0.25*sky+0.70*lam)+spec
        al=np.clip(alpha,0,1)[...,None]
        glass=al[...,0]<0.95
        cur=img[y0:y1+1,x0:x1+1]
        gl=np.array([0.05,0.07,0.09])+spec
        out=np.where(glass[...,None], cur*0.25+gl*0.75, sh)
        cur[m]=out[m]
        sub[m]=zz[m]
    return np.clip(img,0,1),zb,(R,E,fl)
def rgb_edges(binpath,img,zb,cam,phase=0.0):
    R,E,fl=cam
    d=open(binpath,'rb').read(); n=struct.unpack('<I',d[4:8])[0]
    e=np.frombuffer(d,np.float32,n*9,8).reshape(n,9)
    glow=np.zeros_like(img)
    for row in e:
        p1,p2=row[0:3].astype(float),row[3:6].astype(float)
        pts=[]
        for p in (p1,p2):
            c=R@(p-E); z=-c[2]
            if z<0.1: break
            pts.append((W/2+fl*c[0]/z,H/2-fl*c[1]/z,z))
        if len(pts)<2: continue
        hue=(phase+ (p1[1]+3)/6.0)%1.0
        col=colorsys.hsv_to_rgb(hue,1,1)
        steps=int(max(abs(pts[1][0]-pts[0][0]),abs(pts[1][1]-pts[0][1])))+1
        for k in range(steps+1):
            t=k/steps; x=pts[0][0]+(pts[1][0]-pts[0][0])*t; y=pts[0][1]+(pts[1][1]-pts[0][1])*t; z=pts[0][2]+(pts[1][2]-pts[0][2])*t
            xi,yi=int(x),int(y)
            if 0<=xi<W and 0<=yi<H and z<=zb[yi,xi]+0.06: glow[yi,xi]=col
    g1=cv2.GaussianBlur(glow,(0,0),2.0); g2=cv2.GaussianBlur(glow,(0,0),7.0)
    return np.clip(img+glow*0.9+g1*1.4+g2*1.6,0,1)
