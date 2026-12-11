import sys, numpy as np, stlio, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
import manifold3d as m3
def slices(M, zs, out, axis='z'):
    n=len(zs); fig,axs=plt.subplots(2,(n+1)//2,figsize=(5*((n+1)//2),10))
    axs=axs.ravel()
    bb=M.bounding_box()
    for ax,z in zip(axs,zs):
        if axis=='z': cs=M.slice(z)
        elif axis=='x': cs=M.rotate((0,90,0)).slice(-z) if False else M.rotate((0,-90,0)).slice(z)
        elif axis=='y': cs=M.rotate((90,0,0)).slice(-z)
        for poly in cs.to_polygons():
            p=np.asarray(poly); p=np.vstack([p,p[:1]])
            ax.fill(p[:,0],p[:,1],alpha=0.4,color='b'); ax.plot(p[:,0],p[:,1],'k',lw=0.7)
        ax.set_title(f'{axis}={z}'); ax.set_aspect('equal'); ax.grid(True,lw=0.3)
        ax.minorticks_on(); ax.grid(True,which='minor',lw=0.1)
    plt.tight_layout(); plt.savefig(out,dpi=70)
if __name__=='__main__':
    t=stlio.load(sys.argv[1]); M=stlio.to_manifold(t)
    zs=[float(x) for x in sys.argv[3].split(',')]
    slices(M,zs,sys.argv[2],sys.argv[4] if len(sys.argv)>4 else 'z')
