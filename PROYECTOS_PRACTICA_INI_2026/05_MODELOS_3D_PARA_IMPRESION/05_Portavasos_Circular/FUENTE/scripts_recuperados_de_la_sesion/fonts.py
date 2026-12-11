import numpy as np, manifold3d as m3, os
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
def tcs(s, font, cap, width, grow):
    fp = FontProperties(fname=os.path.join(r'C:\Windows\Fonts', font)); S=200.
    capH = TextPath((0,0),'H',size=S,prop=fp).get_extents().height
    tp = TextPath((0,0),s,size=S,prop=fp); e=tp.get_extents(); k=cap/capH
    natural = e.width*k; sx = k*(width/natural if width else 1)
    P=[np.column_stack([(np.array(p)[:,0]-e.x0)*sx, np.array(p)[:,1]*k]) for p in tp.to_polygons(closed_only=True) if len(p)>=3]
    cs = m3.CrossSection(P, m3.FillRule.EvenOdd).offset(grow)
    thin = (cs - cs.offset(-0.25).offset(0.25)).area()
    gaps = (cs.offset(0.2).offset(-0.2) - cs).area()
    gaps5 = (cs.offset(0.25).offset(-0.25) - cs).area()
    print(f'{s[:18]:18s} {font:14s} cap {cap} natural {natural:5.1f} sx {sx/k:.3f} grow {grow}: fino<0.5 {thin:5.2f}  hueco<0.4 {gaps:5.2f} hueco<0.5 {gaps5:5.2f}')
for f in ['segoeuib.ttf','seguisb.ttf','seguibl.ttf','arialbd.ttf','verdanab.ttf']:
    if os.path.exists(os.path.join(r'C:\Windows\Fonts', f)):
        for cap,w in [(2.75,55.0),(2.9,None),(3.0,None)]:
            tcs('DÍA DEL PERSONAL DE CAMPO', f, cap, w, 0.05)
for f in ['seguibl.ttf','segoeuib.ttf','ariblk.ttf','arialbd.ttf']:
    tcs('PERSONAL DE CAMPO', f, 6.15, 83.6, 0.04)
for f in ['segoeuib.ttf','seguisb.ttf','seguibl.ttf']:
    tcs('CANAL DE PANAMÁ', f, 3.35, 44.6, 0.04)
tcs('DÍA DEL', 'seguibli.ttf', 5.95, 33.6, 0.04)
tcs('DÍA DEL', 'segoeuiz.ttf', 5.95, 33.6, 0.04)
