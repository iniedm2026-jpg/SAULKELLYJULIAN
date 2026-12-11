import sys, numpy as np, stlio, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
import manifold3d as m3
def sl(M,axis,c):
    if axis=='z': return M.slice(c),('x','y')
    if axis=='x': T=[[0,1,0,0],[0,0,1,0],[1,0,0,0]]; return M.transform(T).slice(c),('y','z')
    if axis=='y': T=[[1,0,0,0],[0,0,1,0],[0,1,0,0]]; return M.transform(T).slice(c),('x','z')
def draw(M,specs,out,cols=4):
    n=len(specs); r=(n+cols-1)//cols
    fig,axs=plt.subplots(r,cols,figsize=(5*cols,4.5*r)); axs=np.atleast_1d(axs).ravel()
    for ax,(a,c) in zip(axs,specs):
        cs,lab=sl(M,a,c)
        for poly in cs.to_polygons():
            p=np.asarray(poly); p=np.vstack([p,p[:1]])
            ax.fill(p[:,0],p[:,1],alpha=0.35,color='b'); ax.plot(p[:,0],p[:,1],'k',lw=0.7)
        ax.set_title(f'{a}={c}  ({lab[0]} horiz, {lab[1]} vert)'); ax.set_aspect('equal')
        ax.minorticks_on(); ax.grid(True,lw=0.4); ax.grid(True,which='minor',lw=0.1)
    plt.tight_layout(); plt.savefig(out,dpi=65)
if __name__=='__main__':
    M=stlio.to_manifold(stlio.load(sys.argv[1]))
    specs=[(s[0],float(s[1:])) for s in sys.argv[3].split(',')]
    draw(M,specs,sys.argv[2])
