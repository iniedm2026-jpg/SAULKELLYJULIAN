import runpy, numpy as np, cv2
g = runpy.run_path('build.py', run_name='x')
for name in ['blue_all','red_all']:
    cs = g[name]; A = cs.area()
    for w in (0.5, 0.6):
        lost = A - cs.offset(-w/2).offset(w/2).area()
        print(f'{name}: area {A:7.1f} mm2 | zonas < {w} mm de ancho: {lost:5.2f} mm2')
    for gap in (0.4,):
        gained = cs.offset(gap/2).offset(-gap/2).area() - A
        print(f'{name}: huecos < {gap} mm: {gained:5.2f} mm2')
# render con sombras proyectadas
H, P, M = g['H'], g['P'], g['M']; outer = g['outer']
az, el = np.deg2rad(135), np.deg2rad(30)
dx, dy = np.cos(az), -np.sin(az)      # hacia la luz (arriba-izq) en px
sh = np.zeros_like(H)
step_h = np.tan(el)/P
for k in range(1, int(1.6*P/np.tan(el))+2):
    sx, sy = int(round(-dx*k)), int(round(-dy*k))
    Hs = np.roll(np.roll(H, sy, 0), sx, 1)
    sh = np.maximum(sh, (Hs - H - k*step_h) > 0.02)
gy, gx = np.gradient(H*P)
L = np.array([np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)])
nz = 1/np.sqrt(gx**2+gy**2+1)
lam = np.clip(-gx*nz*L[0] + gy*nz*L[1] + nz*L[2], 0, 1)
v = 0.42 + 0.58*lam*(1-0.55*sh)
img = np.dstack([v*0.96, v*0.975, v])*255
img[outer == 0] = (45, 45, 48)
cv2.imwrite('render.png', np.clip(img,0,255).astype(np.uint8))
