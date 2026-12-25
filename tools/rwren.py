"""Rename textures inside a RenderWare DFF (rebuilds chunk sizes)."""
import struct
CONT={0x10,0x0E,0x1A,0x0F,0x08,0x07,0x06,0x14,0x03}
def parse(b,o,end):
    out=[]
    while o+12<=end:
        t,s,v=struct.unpack_from('<III',b,o)
        body=b[o+12:o+12+s]
        if t in CONT and t!=0x03 or (t==0x03):
            kids=parse(b,o+12,o+12+s) if t in CONT else None
        else: kids=None
        out.append([t,v,body,kids]); o+=12+s
    return out
def build(nodes):
    r=b''
    for t,v,body,kids in nodes:
        pay=build(kids) if kids is not None else body
        r+=struct.pack('<III',t,len(pay),v)+pay
    return r
def walk(nodes,fn,parent=None):
    for n in nodes:
        fn(n,parent)
        if n[3] is not None: walk(n[3],fn,n)
def rename(data,mapping,used=None):
    nodes=parse(data,0,len(data))
    def fn(n,parent):
        if n[0]==0x06 and n[3]:          # Texture: Struct, String(name), String(mask), Extension
            strs=[k for k in n[3] if k[0]==0x02]
            for k in strs[:2]:
                nm=k[2].split(b'\0')[0].decode('latin-1')
                if not nm: continue
                if used is not None: used.add(nm.lower())
                new=mapping(nm)
                if new!=nm:
                    raw=new.encode('latin-1')+b'\0'; raw+=b'\0'*((4-len(raw)%4)%4); k[2]=raw
    walk(nodes,fn)
    return build(nodes)
