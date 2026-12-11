import numpy as np, sys
def scan(d, dt, stride_sz):
    out=[]
    for al in range(stride_sz):
        n=(len(d)-al)//stride_sz
        if n<16: continue
        a=np.frombuffer(d[al:al+n*stride_sz],dtype=dt).astype(np.float64)
        W=np.lib.stride_tricks.sliding_window_view(a,16)
        with np.errstate(all='ignore'):
            # row-major 4x4 with last row 0001  (translation in column 3) or column-major (translation in 12..14)
            for layout in ('cm','rm'):
                if layout=='cm':
                    R=W[:,[0,1,2,4,5,6,8,9,10]]; tail=W[:,[3,7,11,15]]
                else:
                    R=W[:,[0,1,2,4,5,6,8,9,10]]; tail=W[:,[12,13,14,15]]
                ok=np.all(np.abs(tail-np.array([0,0,0,1]))<1e-9,axis=1)&np.all(np.isfinite(R),axis=1)
                idx=np.where(ok)[0]
                if len(idx)==0: continue
                R2=R[idx].reshape(-1,3,3)
                err=np.abs(np.einsum('nij,nkj->nik',R2,R2)-np.eye(3)).max(axis=(1,2))
                good=idx[err<1e-4]
                for g in good: out.append((al+g*stride_sz, layout, W[g]))
    return out
for fn in sys.argv[1:]:
    d=open(fn,'rb').read()
    for dt,s in (('<f8',8),('<f4',4)):
        h=scan(d,dt,s)
        nonid=[x for x in h if not np.allclose(x[2],np.eye(4).flatten())]
        print(fn, dt, 'total',len(h),'non-identity',len(nonid))
        for off,l,w in nonid[:4]: print('   ',off,l,np.round(w,3).tolist())
