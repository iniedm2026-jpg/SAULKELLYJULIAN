# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np
def decode(s):
    """paint string -> nested tree. node: ('leaf',state) or ('split',nsides,special,[children in stream order])"""
    nib=[int(ch,16) for ch in reversed(s)]
    pos=[0]
    def rd():
        v=nib[pos[0]]; pos[0]+=1; return v
    def node():
        c=rd(); split=c&3; special=(c>>2)&3
        if split==0:
            st=(c>>2)&3
            if st==3: st=3+rd()
            return ('leaf',st)
        ch=[node() for _ in range(split+1)]
        return ('split',split,special,ch)
    t=node()
    assert pos[0]==len(nib),(pos[0],len(nib),s)
    return t
def encode(t):
    out=[]
    def emit(n):
        if n[0]=='leaf':
            st=n[1]
            if st<3: out.append(st<<2)
            else: out.append(0b1100); out.append(st-3)
        else:
            _,split,special,ch=n
            out.append(split|(special<<2))
            for c in ch: emit(c)
    emit(t)
    return ''.join('0123456789ABCDEF'[v] for v in reversed(out))
