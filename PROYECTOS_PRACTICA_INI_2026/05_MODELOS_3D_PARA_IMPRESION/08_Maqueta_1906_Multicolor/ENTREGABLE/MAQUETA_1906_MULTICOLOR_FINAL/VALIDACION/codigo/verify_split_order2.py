# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import sys,re,zipfile,numpy as np, collections
sys.path.insert(0,'scripts'); from paint_codec import *
z=zipfile.ZipFile(r'C:/Users/FABLAB/Downloads/OPPS/maqueta/piece_c3_r9_bandas.3mf')
x=z.read('3D/3dmodel.model').decode()
V=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',x),float)
T=re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"(?: paint_color="([0-9A-F]+)")?',x)
print('verts',len(V),'tris',len(T))
bad=[t[3] for t in T if t[3] and encode(decode(t[3]))!=t[3]]
print('roundtrip failures',len(bad))
cnt=collections.Counter()
def walk(n):
    if n[0]=='split':
        cnt[(n[1],n[2])]+=1
        for c in n[3]: walk(c)
for t in T:
    if t[3]: walk(decode(t[3]))
print('split (sides,special) counts',cnt)
# z-range of whole painted leaf triangles (no split) per state
st=collections.defaultdict(list)
for t in T:
    if t[3] and len(t[3])<=2:
        s=decode(t[3])[1]; zz=V[[int(t[0]),int(t[1]),int(t[2])],2]; st[s].append((zz.min(),zz.max()))
for s,v in st.items():
    v=np.array(v); print('state',s,'n',len(v),'zmin range',v[:,0].min(),v[:,0].max(),'zmax range',v[:,1].min(),v[:,1].max())
import itertools
def kids(v0,v1,v2):
    m01,m12,m20=(v0+v1)/2,(v1+v2)/2,(v2+v0)/2
    return [(v0,m01,m20),(m01,v1,m12),(m12,v2,m20),(m01,m12,m20)]
def leaves(n,tri,order,out):
    if n[0]=='leaf': out.append((n[1],tri)); return
    k=kids(*tri)
    for c,idx in zip(n[3],order): leaves(c,k[idx],order,out)

for order in itertools.permutations(range(4)):
    zs=[];ss=[]
    for t in T:
        if t[3] and len(t[3])>2:
            out=[]; leaves(decode(t[3]),tuple(V[[int(t[0]),int(t[1]),int(t[2])]]),order,out)
            for s_,tri in out:
                zs.append(np.mean([p[2] for p in tri])); ss.append(s_)
    zs=np.array(zs); ss=np.array(ss)
    b=np.floor(zs/0.05).astype(int); b-=b.min()
    c3=np.bincount(b,weights=(ss==3)); ct=np.bincount(b)
    purity=np.maximum(c3,ct-c3).sum()/ct.sum()
    print(order,'purity %.4f'%purity)
    if order==(0,1,2,3):
        m=ct>0; zz=(np.arange(len(ct))*0.05+zs.min())
        frac=c3/np.maximum(ct,1)
        for i in range(0,len(ct),4):
            if ct[i]>50: print('   z %.2f n %d frac3 %.2f'%(zz[i],ct[i],frac[i]))
