# Arma el MP4 final: sintetiza los sonidos registrados del juego, dibuja los fondos de iPad/teléfono y une los segmentos.
import json, math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = 'D:/1930/_video_tmp'
FINAL = sys.argv[1] if len(sys.argv) > 1 else 'D:/1930/PUZZLEVERSE_1930_VIDEO.mp4'
FF = 'C:/Users/FABLAB/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
SR = 48000

reg = json.load(open(OUT + '/registro.json', encoding='utf-8'))
fps, segs = reg['fps'], reg['segments']
offs, acc = [], 0.0
for s in segs:
    offs.append(acc); acc += s['frames'] / fps
total = acc
print('segmentos:', [(s['name'], round(s['frames'] / fps, 1)) for s in segs], 'total', round(total, 1), 's')

def to_out(wall_s):
    for s, o in zip(segs, offs):
        if s['t0'] <= wall_s < s['t1']:
            return o + wall_s - s['t0']
    return None

# ---------------------------------------------------------------- audio
mix = np.zeros(int((total + 2) * SR))

def automation(evs, t):
    out = np.full_like(t, evs[0][1])
    pv, pt = evs[0][1], evs[0][2]
    for k, v, tt in evs[1:]:
        if k == 'e' and tt > pt and pv > 0 and v > 0:
            m = (t >= pt) & (t < tt)
            out[m] = pv * (v / pv) ** ((t[m] - pt) / (tt - pt))
        out[t >= tt] = v
        pv, pt = v, tt
    return out

def wave_of(kind, phase, fmax):
    if kind == 'sine':
        return np.sin(phase)
    nmax = max(1, int(18000 / max(fmax, 1)))
    w = np.zeros_like(phase)
    for n in range(1, min(nmax, 80) + 1):
        if kind == 'square' and n % 2:
            w += 4 / math.pi * np.sin(n * phase) / n
        elif kind == 'sawtooth':
            w += 2 / math.pi * (-1) ** (n + 1) * np.sin(n * phase) / n
        elif kind == 'triangle' and n % 2:
            w += 8 / math.pi ** 2 * (-1) ** ((n - 1) // 2) * np.sin(n * phase) / n ** 2
    return w

def add(at, sig):
    i = int(at * SR)
    if i < 0 or i >= len(mix): return
    j = min(len(mix), i + len(sig)); mix[i:j] += sig[:j - i]

placed = 0
for n in reg['snd']:
    if not n['f'] or not n['g']: continue
    times = [e[2] for e in n['f'] + n['g']]
    t_start, t_end = min(times), max(e[2] for e in n['g']) + 0.03
    at = to_out(n['wall'] / 1000 + (t_start - n['base']))
    if at is None: continue
    tt = t_start + np.arange(int((t_end - t_start) * SR)) / SR
    f = automation(n['f'], tt); g = automation(n['g'], tt)
    ph = 2 * math.pi * np.cumsum(f) / SR
    add(at, wave_of(n['type'], ph, f.max()) * g); placed += 1

def tick(freq, gain, tau):
    t = np.arange(int(0.08 * SR)) / SR
    return (np.sin(2 * math.pi * freq * t) + 0.35 * np.sin(2 * math.pi * freq * 2.01 * t)) * gain * np.exp(-t / tau) * np.minimum(1, t / 0.0015)

for u in reg['ui']:
    at = to_out(u['wall'] / 1000)
    if at is None: continue
    add(at - 0.01, tick(1500, 0.045, 0.012) if u['kind'] == 'click' else tick(1150, 0.03, 0.010))

peak = np.abs(mix).max() or 1
gain = min(4.0, 0.75 / peak)
pcm = (np.clip(mix * gain, -1, 1) * 32767).astype('<i2')
with wave.open(OUT + '/audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(np.repeat(pcm[:, None], 2, axis=1).tobytes())
print('notas sintetizadas:', placed, 'clics:', len(reg['ui']), 'ganancia', round(gain, 2))

# ---------------------------------------------------------------- fondos de los dispositivos
F = 'C:/Windows/Fonts/'
def font(name, size): return ImageFont.truetype(F + name, size)
INK, MUTED, ACC = (23, 35, 34), (88, 106, 103), (10, 108, 134)

def background(path, eyebrow, title, sub, bullets, screen, pad, radius):
    W, H = 1920, 1080
    img = Image.new('RGB', (W, H))
    top, bot = np.array([233, 238, 235]), np.array([214, 223, 219])
    grad = (top[None, :] * (1 - np.linspace(0, 1, H)[:, None]) + bot[None, :] * np.linspace(0, 1, H)[:, None]).astype('uint8')
    img = Image.fromarray(np.repeat(grad[:, None, :], W, axis=1))
    sx, sy, sw, sh = screen
    bx, by, bw, bh = sx - pad[0], sy - pad[1], sw + 2 * pad[0], sh + 2 * pad[1]
    sh_layer = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sh_layer).rounded_rectangle((bx + 10, by + 24, bx + bw + 10, by + bh + 24), radius, fill=120)
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(28))
    img = Image.composite(Image.new('RGB', (W, H), (40, 55, 52)), img, sh_layer)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius, fill=(28, 36, 35))
    d.rounded_rectangle((bx + 3, by + 3, bx + bw - 3, by + bh - 3), radius - 3, outline=(64, 78, 76), width=2)
    d.rectangle((sx, sy, sx + sw, sy + sh), fill=(0, 0, 0))
    x, y = 150, 330
    d.text((x, y), eyebrow.upper(), font=font('consolab.ttf', 24), fill=ACC); y += 52
    d.text((x, y), title, font=font('seguibl.ttf', 86), fill=INK); y += 118
    d.text((x, y), sub, font=font('segoeui.ttf', 34), fill=MUTED); y += 78
    d.rectangle((x, y, x + 110, y + 5), fill=ACC); y += 40
    for b in bullets:
        d.ellipse((x, y + 15, x + 11, y + 26), fill=ACC)
        d.text((x + 30, y), b, font=font('segoeui.ttf', 30), fill=INK); y += 54
    img.save(path)

IPAD = (1020, 50, 680, 980)
PHONE = (1134, 50, 452, 980)
background(OUT + '/bg_ipad.png', 'Diseño adaptable', 'iPad vertical', '820 × 1180 · pantalla táctil',
           ['La interfaz se reorganiza en vertical', 'Inventario plegable en la parte inferior', 'Toque y arrastre con un dedo'], IPAD, (24, 24), 46)
background(OUT + '/bg_phone.png', 'Diseño adaptable', 'Teléfono', '390 × 844 · pantalla táctil',
           ['Menú y biblioteca en una sola columna', 'Barra de herramientas compacta', 'Las mismas funciones que en el iPad'], PHONE, (16, 22), 52)

# ---------------------------------------------------------------- video final
by = {s['name']: (s, o) for s, o in zip(segs, offs)}
need = ['s1_main', 's2_ipad', 's3_phone', 's4_outro']
missing = [n for n in need if n not in by]
if missing: sys.exit('Faltan segmentos: ' + ', '.join(missing))
dur = {n: by[n][0]['frames'] / fps for n in need}
FD = 0.4
fc = (
    f"[0:v]setsar=1,fade=t=in:st=0:d=0.6,fade=t=out:st={dur['s1_main'] - FD:.3f}:d={FD},format=yuv420p[v0];"
    f"[1:v]scale={IPAD[2]}:{IPAD[3]}:flags=lanczos,setsar=1[i];[4:v][i]overlay={IPAD[0]}:{IPAD[1]}:shortest=1,"
    f"fade=t=in:st=0:d={FD},fade=t=out:st={dur['s2_ipad'] - FD:.3f}:d={FD},format=yuv420p,setsar=1[v1];"
    f"[2:v]scale={PHONE[2]}:{PHONE[3]}:flags=lanczos,setsar=1[p];[5:v][p]overlay={PHONE[0]}:{PHONE[1]}:shortest=1,"
    f"fade=t=in:st=0:d={FD},fade=t=out:st={dur['s3_phone'] - FD:.3f}:d={FD},format=yuv420p,setsar=1[v2];"
    f"[3:v]setsar=1,fade=t=in:st=0:d={FD},format=yuv420p[v3];"
    f"[v0][v1][v2][v3]concat=n=4:v=1:a=0[v]"
)
cmd = [FF, '-y', '-loglevel', 'error', '-stats',
       '-i', by['s1_main'][0]['file'], '-i', by['s2_ipad'][0]['file'], '-i', by['s3_phone'][0]['file'], '-i', by['s4_outro'][0]['file'],
       '-loop', '1', '-framerate', str(fps), '-i', OUT + '/bg_ipad.png',
       '-loop', '1', '-framerate', str(fps), '-i', OUT + '/bg_phone.png',
       '-i', OUT + '/audio.wav',
       '-filter_complex', fc, '-map', '[v]', '-map', '6:a',
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(fps),
       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', FINAL]
print('codificando…')
r = subprocess.run(cmd)
sys.exit(r.returncode)
