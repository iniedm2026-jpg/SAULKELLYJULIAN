import numpy as np, stlio, manifold3d as m3, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
exec(open('check.py').read().split('for name,A')[0])
def sl(A,axis,c):
    if axis=='z': return A.slice(c)
    if axis=='x': return A.transform([[0,1,0,0],[0,0,1,0],[1,0,0,0]]).slice(c)
    if axis=='y': return A.transform([[1,0,0,0],[0,0,1,0],[0,1,0,0]]).slice(c)
specs=[('z',3.0),('z',7.0),('y',60.3),('y',62.2),('x',cx),('x',X0+0.3)]
fig,axs=plt.subplots(2,4,figsize=(22,11)); axs=axs.ravel()
for ax,(a,c) in zip(axs,specs):
    for A,col in [(C,'tab:blue'),(Ka,'tab:green'),(ch,'tab:red'),(wt,'tab:orange')]:
        for poly in sl(A,a,c).to_polygons():
            p=np.asarray(poly); p=np.vstack([p,p[:1]]); ax.fill(p[:,0],p[:,1],alpha=0.3,color=col); ax.plot(p[:,0],p[:,1],color=col,lw=0.8)
    ax.set_title(f'{a}={c:.1f}'); ax.set_aspect('equal'); ax.minorticks_on(); ax.grid(True,lw=0.4); ax.grid(True,which='minor',lw=0.1)
plt.tight_layout(); plt.savefig('asm.png',dpi=60)
