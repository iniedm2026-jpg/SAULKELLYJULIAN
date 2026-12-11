"""Mismo ajuste cuadratico, con ventanas indexadas y sumas locales en bloques.

Las referencias de tiempo y posicion se acercan a cada bloque para evitar
restar potencias grandes. No se usan las horas epoch ni las coordenadas
Mercator absolutas en los momentos del polinomio.
"""
import numpy as np


def ajuste_local(segundos,valores,ventana_s):
    n=len(valores)
    if n<3 or ventana_s<=0:
        return list(valores)
    t=np.asarray(segundos,dtype=np.float64)
    v=np.asarray(valores,dtype=np.float64)
    half=ventana_s/2
    left=np.searchsorted(t,t-half,side='left')
    right=np.searchsorted(t,t+half,side='right')
    a=np.empty(n,dtype=np.int64)
    b=np.empty(n,dtype=np.int64)
    previous_a=0
    # Conserva exactamente la ventana simetrica y el estado del algoritmo
    # anterior. searchsorted evita volver a recorrer timestamps repetidos.
    for i in range(n):
        first=max(previous_a,int(left[i]))
        sides=min(i-first,int(right[i])-1-i)
        previous_a=i-sides
        a[i],b[i]=previous_a,i+sides+1
    out=v.copy()
    start=0
    max_span=max(10.,ventana_s*4)
    while start<n:
        end=min(n,start+512,int(np.searchsorted(t,t[start]+max_span,side='right')))
        end=max(end,start+1)
        query=np.arange(start,end)
        m=b[query]-a[query]
        active=m>=3
        if not active.any():
            start=end
            continue
        q=query[active]
        aa,bb=a[q],b[q]
        lo,hi=int(aa.min()),int(bb.max())
        origin=(t[lo]+t[hi-1])/2
        ref=v[(lo+hi-1)//2]
        x=t[lo:hi]-origin
        y=v[lo:hi]-ref
        d=t[q]-origin
        ia,ib=aa-lo,bb-lo
        def sums(z):
            p=np.empty(len(z)+1)
            p[0]=0
            np.cumsum(z,out=p[1:])
            return p[ib]-p[ia]
        s0=(bb-aa).astype(np.float64)
        u1=sums(x)
        x2=x*x
        u2=sums(x2)
        u3=sums(x2*x)
        u4=sums(x2*x2)
        s1=u1-d*s0
        s2=u2-2*d*u1+d*d*s0
        s3=u3-3*d*u2+3*d*d*u1-d**3*s0
        s4=u4-4*d*u3+6*d*d*u2-4*d**3*u1+d**4*s0
        y0=sums(y)
        z1=sums(y*x)
        z2=sums(y*x2)
        y1=z1-d*y0
        y2=z2-2*d*z1+d*d*y0
        det=s0*(s2*s4-s3*s3)-s1*(s1*s4-s3*s2)+s2*(s1*s3-s2*s2)
        num=y0*(s2*s4-s3*s3)-s1*(y1*s4-s3*y2)+s2*(y1*s3-s2*y2)
        det2=s0*s2-s1*s1
        result=y0/s0
        linear=np.abs(det2)>1e-12
        result[linear]=(y0[linear]*s2[linear]-s1[linear]*y1[linear])/det2[linear]
        quadratic=(s0>=6)&(np.abs(det)>1e-12)
        result[quadratic]=num[quadratic]/det[quadratic]
        out[q]=ref+result
        start=end
    return out.tolist()
