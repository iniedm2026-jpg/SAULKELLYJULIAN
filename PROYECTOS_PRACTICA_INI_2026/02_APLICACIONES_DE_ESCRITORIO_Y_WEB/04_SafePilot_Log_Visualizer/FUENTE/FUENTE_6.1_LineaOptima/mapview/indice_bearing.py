"""Buscar la muestra distante mas cercana sin recorrer todo un fondeo."""
import math
from .proyeccion import de_mercator


class IndiceBearing:
    def __init__(self,pista):
        self.points=[de_mercator(x,y) for x,y in zip(pista.mx,pista.my)]
        self.root=self._build(0,len(self.points))

    def _build(self,a,b):
        if b-a<=64:
            points=self.points[a:b]
            return (a,b,(min(p[0] for p in points),min(p[1] for p in points),
                         max(p[0] for p in points),max(p[1] for p in points)),None,None)
        mid=(a+b)//2
        left,right=self._build(a,mid),self._build(mid,b)
        u,v=left[2],right[2]
        bounds=(min(u[0],v[0]),min(u[1],v[1]),max(u[2],v[2]),max(u[3],v[3]))
        return a,b,bounds,left,right

    def cercano_fuera(self,index,start,stop,distance,reverse=False):
        lat,lon=self.points[index]
        def visit(node):
            a,b,bounds,left,right=node
            if a>=stop or b<=start:
                return None
            minlat,minlon,maxlat,maxlon=bounds
            cosine=1. if minlat<=0<=maxlat else max(math.cos(math.radians(minlat)),math.cos(math.radians(maxlat)))
            maxdy=max(abs(minlat-lat),abs(maxlat-lat))*111320
            maxdx=max(abs(minlon-lon),abs(maxlon-lon))*111320*cosine
            # Cota superior: solo saltar un nodo si TODOS sus puntos estan cerca.
            if math.hypot(maxdx,maxdy)<distance:
                return None
            if left is None:
                lo,hi=max(a,start),min(b,stop)
                indices=range(hi-1,lo-1,-1) if reverse else range(lo,hi)
                for i in indices:
                    x,y=self.points[i]
                    d=math.hypot((lat-x)*111320,(lon-y)*111320*math.cos(math.radians(x)))
                    if d>=distance:
                        return i
                return None
            first,second=(right,left) if reverse else (left,right)
            found=visit(first)
            return visit(second) if found is None else found
        return visit(self.root)
