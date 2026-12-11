import runpy, numpy as np, manifold3d as m3
g = runpy.run_path('build.py', run_name='x')
for name in ['blue_all','red_all']:
    cs = g[name]
    thin = cs - cs.offset(-0.25).offset(0.25)
    gaps = cs.offset(0.2).offset(-0.2) - cs
    for lab, d in (('fino<0.5', thin), ('hueco<0.4', gaps)):
        parts = [p for p in d.decompose() if p.area() > 0.08]
        print(name, lab, 'piezas >0.08mm2:', len(parts))
        for p in sorted(parts, key=lambda p: -p.area())[:8]:
            b = p.bounds(); print('   area %.2f  centro (%.1f, %.1f)' % (p.area(), (b[0]+b[2])/2, (b[1]+b[3])/2))
