"""Modix Big Meter - Monitor 3D de GCODE + cámara (API HTTP de Duet / RepRapFirmware 3).

Funciones:
  * Visor 3D del GCODE con color distinto por capa, modo EN VIVO (solo lo ya impreso),
    MODELO COMPLETO o MANUAL por capa, con el resto del modelo en gris opcional.
  * Cama real a partir del heightmap de la Duet: superficie coloreada y deformación del modelo
    (con factor de exageración) para ver las diferencias de altura de la cama.
  * Posición de la boquilla en tiempo real (X/Y/Z), herramienta activa y temperaturas.
  * Registro de eventos (pausa, error, cancelación, corte/pérdida de conexión, fin) con la línea
    y el byte exactos del GCODE; copia de resurrect.g; generación de GCODE de reanudación.
  * Servidor web para ver cámara, estado y vista 3D desde el celular o por Internet (túnel).

Instalar: pip install PyQt5 pyqtgraph PyOpenGL numpy requests opencv-python pygrabber
Acceso por Internet (opcional): instalar cloudflared  ->  winget install Cloudflare.cloudflared
"""
import hashlib
import sys, re, os, tempfile, json, time, math, socket, threading, shutil, base64, hmac, csv, html
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
import numpy as np, requests, cv2
from PyQt5 import QtWidgets as W, QtCore as C, QtGui as G
import pyqtgraph.opengl as gl
from pyqtgraph import Vector

APP_DIR = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, 'frozen', False) else __file__))
LOG_DIR = os.environ.get('MODIX_LOG_DIR') or os.path.join(os.environ.get('LOCALAPPDATA',APP_DIR),'MODIX_6','registros')
EVENTS_JSONL = os.path.join(LOG_DIR, 'eventos.jsonl')
EVENTS_CSV = os.path.join(LOG_DIR, 'eventos.csv')
CHECKPOINT = os.path.join(LOG_DIR, 'ultimo_estado.json')

MAX_DRAW = 180000    # segmentos máximos dibujados para la parte impresa (rendimiento)
MAX_GHOST = 90000   # segmentos máximos dibujados para la parte pendiente (gris)
POLL_S = 1.0         # intervalo de consulta a la Modix (s)

CMD = re.compile(r'^([GMT])(-?\d+)')
PARAM = re.compile(r'([A-Z])\s*(-?\d*\.?\d+)')
LAYER_RE = re.compile(r';\s*(LAYER:\s*-?\d+|LAYER_CHANGE\b|layer\s+\d+)', re.I)

# Estados de RepRapFirmware
PRINTING = {'processing', 'simulating', 'resuming'}
ACTIVE = PRINTING | {'pausing', 'paused', 'cancelling', 'changingTool'}
ST_ES = {'idle': 'Inactiva', 'busy': 'Ocupada', 'processing': 'Imprimiendo', 'simulating': 'Simulando',
         'paused': 'PAUSADA', 'pausing': 'Pausando', 'resuming': 'Reanudando', 'cancelling': 'Cancelando',
         'halted': 'DETENIDA (error)', 'off': 'Apagada', 'changingTool': 'Cambiando herramienta',
         'updating': 'Actualizando', 'starting': 'Iniciando', 'disconnected': 'Desconectada'}
EV_COLOR = {'PAUSA': '#f5a623', 'ERROR': '#ff5d5d', 'CANCELADA': '#ff5d5d', 'INTERRUMPIDA': '#ff5d5d',
            'CONEXIÓN PERDIDA': '#ff8c42', 'REANUDADA': '#3ecf8e', 'INICIO': '#4aa3ff', 'FINALIZADA': '#3ecf8e'}
EV_COLOR.update({'FALTA DE FILAMENTO': '#f5a623', 'REANUDACIÓN AUTOMÁTICA': '#3ecf8e', 'CANCELADA POR FILAMENTO': '#ff5d5d',
                 'DETENIDA POR FILAMENTO': '#ff5d5d'})
FIL_FILE = os.path.join(LOG_DIR, 'filamento.json')
# Estados de los sensores de filamento de RRF (M591) que indican falta / atasco de filamento
FIL_BAD = {'noFilament': 'sin filamento', 'tooLittleMovement': 'muy poco movimiento (falta o atasco)'}
FIL_MSG = re.compile(r'filament\s*(error|out|runout)|no filament|too little movement|sin filamento', re.I)
EXT_MSG = re.compile(r'extru(?:der|sor)\s*(\d+)', re.I)
CSV_COLS = ['fecha', 'evento', 'detalle', 'archivo', 'linea', 'byte', 'resurrect_linea', 'resurrect_byte',
            'capa', 'z_capa', 'herramienta', 'x', 'y', 'z', 'temperaturas', 'progreso', 'texto']


def now_iso():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def list_cams():
    """Cámaras de Windows con su nombre (mismo orden que usa OpenCV/DirectShow)."""
    try:
        from pygrabber.dshow_graph import FilterGraph
        return list(enumerate(FilterGraph().get_input_devices()))
    except Exception:
        return [(i, f'Cámara {i}') for i in range(4)]


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('10.255.255.255', 1))  # no envía datos, solo elige la interfaz
        ip = s.getsockname()[0]; s.close(); return ip
    except Exception:
        return '127.0.0.1'


def write_atomic(path, text):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(text)
    os.replace(tmp, path)


# =============================================================== GCODE
def arc_pts(p, q, i, j, cw):
    """Linealiza un arco G2/G3 (plano XY, centro relativo I/J)."""
    cx, cy = p[0] + i, p[1] + j
    r = math.hypot(p[0] - cx, p[1] - cy)
    a0 = math.atan2(p[1] - cy, p[0] - cx); a1 = math.atan2(q[1] - cy, q[0] - cx)
    if cw:
        if a1 >= a0 - 1e-9: a1 -= 2 * math.pi
    elif a1 <= a0 + 1e-9:
        a1 += 2 * math.pi
    sw = a1 - a0
    n = max(2, min(72, int(abs(sw) * r / 0.8) + 1))
    pts = [(cx + r * math.cos(a0 + sw * t / n), cy + r * math.sin(a0 + sw * t / n), p[2] + (q[2] - p[2]) * t / n)
           for t in range(1, n)]
    return pts + [tuple(q[:3])]


class GModel:
    """GCODE parseado: segmentos extruidos, capas, herramientas, offsets de bytes por línea."""

    def line_at(self, pos):
        """Índice (0-based) de la línea que contiene el byte `pos`."""
        i = int(np.searchsorted(self.starts, pos, 'right')) - 1
        return min(max(i, 0), len(self.text) - 1)

    def k_at_line(self, idx):
        """Segmentos completados antes de la línea idx."""
        return int(np.searchsorted(self.seg_line, idx, 'left'))

    def layer_at_k(self, k):
        if not self.N: return 0
        return int(self.layer_of[min(max(k, 0), self.N - 1)])

    def layer_at_line(self, idx):
        return self.layer_at_k(self.k_at_line(idx))

    def pos_at_line(self, idx):
        """Posición XYZ objetivo del último movimiento hasta la línea idx (incluida)."""
        j = int(np.searchsorted(self.mv_line, idx, 'right')) - 1
        return self.mv_pos[j] if j >= 0 else None


def parse_gcode(path):
    text, starts = [], []
    segs, s_line, s_tool, s_lay = [], [], [], []
    mv_line, mv_pos = [], []
    p = [0.0, 0.0, 0.0, 0.0]
    abs_xyz = abs_e = True
    off, tool, lay, has_cmt = 0, 0, 0, False
    digest=hashlib.sha256()
    with open(path, 'rb') as f:
        for n, raw in enumerate(f):
            digest.update(raw)
            starts.append(off); off += len(raw)
            s = raw.decode('utf8', 'ignore').rstrip('\r\n')
            text.append(s)
            st = s.lstrip()
            if not st:
                continue
            if st[0] == ';':
                if LAYER_RE.match(st):
                    lay += 1; has_cmt = True
                continue
            l = st.split(';', 1)[0].strip().upper()
            m = CMD.match(l)
            if not m:
                continue
            c = m.group(1) + str(int(m.group(2)))
            if c == 'G20': raise ValueError('Convierte el G-code a milímetros G21 antes de visualizarlo')
            if c == 'G90': abs_xyz = True
            elif c == 'G91': abs_xyz = False
            elif c == 'M82': abs_e = True
            elif c == 'M83': abs_e = False
            elif m.group(1) == 'T':
                if int(m.group(2)) >= 0: tool = int(m.group(2))
            elif c in ('G0', 'G1', 'G2', 'G3', 'G92'):
                w = {k: float(v) for k, v in PARAM.findall(l, m.end())}
                if c == 'G92':
                    for i, k in enumerate('XYZE'):
                        if k in w: p[i] = w[k]
                    continue
                q = p[:]
                for i, k in enumerate('XYZ'):
                    if k in w: q[i] = w[k] if abs_xyz else p[i] + w[k]
                if 'E' in w: q[3] = w['E'] if abs_e else p[3] + w['E']
                if q[:3] != p[:3] or c in ('G2','G3'):
                    mv_line.append(n); mv_pos.append(q[:3])
                    if q[3] > p[3] + 1e-9:
                        if c in ('G2', 'G3') and ('I' in w or 'J' in w or 'R' in w):
                            from modix_advanced import arc_points
                            pts = arc_points(p, q, w, c == 'G2')
                        else:
                            pts = [q[:3]]
                        a = p[:3]
                        for b in pts:
                            segs.append((*a, *b)); s_line.append(n); s_tool.append(tool); s_lay.append(lay); a = b
                p = q
    g = GModel()
    g.path, g.size, g.text = path, off, text
    g.sha256=digest.hexdigest()
    g.starts = np.array(starts + [off], np.int64)
    g.segs = np.array(segs, np.float32).reshape(-1, 2, 3)
    g.seg_line = np.array(s_line, np.int64)
    g.seg_tool = np.array(s_tool, np.int16)
    g.mv_line = np.array(mv_line, np.int64)
    g.mv_pos = np.array(mv_pos, np.float32).reshape(-1, 3)
    g.N = len(g.segs)
    g.tools_used = sorted(set(s_tool)) or [0]
    if g.N:
        raw = np.array(s_lay, np.int64)
        if has_cmt and (raw > 0).any():          # capas según comentarios del slicer (Cura/Prusa/S3D/Orca)
            key = np.maximum(raw, raw[raw > 0].min())
            g.layer_src = 'comentarios del slicer'
        else:                                     # capas por altura Z
            z = np.round(g.segs[:, 1, 2], 2)
            key = np.maximum.accumulate(np.searchsorted(np.unique(z), z))
            g.layer_src = 'altura Z'
        _, inv = np.unique(key, return_inverse=True)
        g.layer_of = inv.astype(np.int32)
        g.nl = int(g.layer_of[-1]) + 1
        g.layer_end = np.searchsorted(g.layer_of, np.arange(g.nl), 'right')
        g.layer_start = np.r_[0, g.layer_end[:-1]].astype(np.int64)
        g.layer_z = np.minimum.reduceat(g.segs[:, 1, 2], g.layer_start)
    else:
        g.layer_of = np.zeros(0, np.int32); g.nl = 0
        g.layer_end = g.layer_start = np.zeros(0, np.int64); g.layer_z = np.zeros(0, np.float32)
        g.layer_src = '-'
    return g


# =============================================================== Colores
def hsv(h, s, v):
    h = np.asarray(h, float)
    s = np.broadcast_to(np.asarray(s, float), h.shape); v = np.broadcast_to(np.asarray(v, float), h.shape)
    i = np.floor(h * 6).astype(int) % 6; f = h * 6 - np.floor(h * 6)
    p_, q_, t_ = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    r = np.choose(i, [v, q_, p_, p_, t_, v]); g = np.choose(i, [t_, v, v, q_, p_, p_]); b = np.choose(i, [p_, p_, t_, v, v, q_])
    return np.stack([r, g, b], -1)


def layer_rgb(nl):
    """Un color distinto por capa (ángulo áureo) y brillo alterno para distinguir capas vecinas."""
    L = np.arange(nl)
    return hsv((L * 0.618033988749895 + 0.08) % 1.0, 0.78, np.where(L % 2, 0.80, 1.0))


TOOL_RGB = np.array([[1.0, 0.55, 0.1], [0.1, 0.8, 1.0], [0.5, 1.0, 0.2], [1.0, 0.3, 0.8], [1.0, 1.0, 0.3], [0.7, 0.5, 1.0]])


def hexcol(rgb):
    return '#%02x%02x%02x' % tuple(int(max(0, min(1, c)) * 255) for c in rgb[:3])


# =============================================================== Heightmap
class HeightMap:
    """heightmap.csv de RepRapFirmware (formatos v1/v2 'xmin,...' y v3 'axis0,...')."""

    def __init__(self, text, name='', fade=0.0):
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        hi = next(i for i, l in enumerate(lines) if l.lower().startswith(('xmin', 'axis0')))
        keys = [k.strip().lower() for k in lines[hi].split(',')]
        d = dict(zip(keys, [v.strip() for v in lines[hi + 1].split(',')]))
        g = lambda *ks: float(next(d[k] for k in ks if k in d))
        self.x0, self.x1 = g('xmin', 'min0'), g('xmax', 'max0')
        self.y0, self.y1 = g('ymin', 'min1'), g('ymax', 'max1')
        self.dx, self.dy = g('xspacing', 'spacing0'), g('yspacing', 'spacing1')
        self.nx, self.ny = int(g('xnum', 'num0')), int(g('ynum', 'num1'))
        Z = np.full((self.ny, self.nx), np.nan)
        for j, l in enumerate(lines[hi + 2: hi + 2 + self.ny]):
            for i, v in enumerate(l.split(',')[:self.nx]):
                try: Z[j, i] = float(v)
                except ValueError: pass
        self.Z = Z; self.Zf = np.nan_to_num(Z)
        self.xs = (self.x0 + self.dx * np.arange(self.nx)).astype(np.float32)
        self.ys = (self.y0 + self.dy * np.arange(self.ny)).astype(np.float32)
        self.name, self.fade, self.header = name, fade, lines[0]
        fin = Z[np.isfinite(Z)]
        self.zmin, self.zmax = (float(fin.min()), float(fin.max())) if fin.size else (0.0, 0.0)
        self.mean, self.std = (float(fin.mean()), float(fin.std())) if fin.size else (0.0, 0.0)

    def at(self, x, y):
        """Interpolación bilineal (vectorizada) de la desviación de la cama en x, y."""
        fx = np.clip((np.asarray(x, float) - self.x0) / self.dx, 0, self.nx - 1)
        fy = np.clip((np.asarray(y, float) - self.y0) / self.dy, 0, self.ny - 1)
        i0 = np.minimum(np.floor(fx).astype(int), max(self.nx - 2, 0)); j0 = np.minimum(np.floor(fy).astype(int), max(self.ny - 2, 0))
        i1 = np.minimum(i0 + 1, self.nx - 1); j1 = np.minimum(j0 + 1, self.ny - 1)
        tx, ty = fx - i0, fy - j0
        Z = self.Zf
        return (1 - ty) * ((1 - tx) * Z[j0, i0] + tx * Z[j0, i1]) + ty * ((1 - tx) * Z[j1, i0] + tx * Z[j1, i1])

    def fade_factor(self, z):
        if self.fade and self.fade > 0:
            return np.clip(1 - np.asarray(z, float) / self.fade, 0, 1)
        return 1.0


# =============================================================== Reanudación
REPLAY = {'M572', 'M221', 'M220', 'M207', 'M204', 'M201', 'M203', 'M566', 'M593', 'M200'}


def scan_state(lines, upto):
    """Estado de la máquina justo antes de la línea `upto` (posición, E, modos, temperaturas...)."""
    st = dict(abs_xyz=True, abs_e=True, pos=[0.0, 0.0, 0.0, 0.0], f=None, tool=None, temps={}, bed=0.0,
              chamber=0.0, fans={}, mesh=False, replay={})
    for s in lines[:upto]:
        l = s.split(';', 1)[0].strip().upper()
        m = CMD.match(l) if l else None
        if not m:
            continue
        c = m.group(1) + str(int(m.group(2)))
        w = {k: float(v) for k, v in PARAM.findall(l, m.end())}
        p = st['pos']
        if c in ('G0', 'G1', 'G2', 'G3'):
            for i, k in enumerate('XYZ'):
                if k in w: p[i] = w[k] if st['abs_xyz'] else p[i] + w[k]
            if 'E' in w: p[3] = w['E'] if st['abs_e'] else p[3] + w['E']
            if 'F' in w: st['f'] = w['F']
        elif c == 'G92':
            for i, k in enumerate('XYZE'):
                if k in w: p[i] = w[k]
        elif c == 'G90': st['abs_xyz'] = True
        elif c == 'G91': st['abs_xyz'] = False
        elif c == 'M82': st['abs_e'] = True
        elif c == 'M83': st['abs_e'] = False
        elif m.group(1) == 'T':
            if int(m.group(2)) >= 0: st['tool'] = int(m.group(2))
        elif c in ('M104', 'M109'):
            t = int(w.get('T', st['tool'] if st['tool'] is not None else 0))
            v = w.get('S', w.get('R'))
            if v is not None: st['temps'][t] = v
        elif c == 'G10' and 'P' in w and 'S' in w:
            st['temps'][int(w['P'])] = w['S']
        elif c in ('M140', 'M190'):
            v = w.get('S', w.get('R'))
            if v is not None: st['bed'] = v
        elif c in ('M141', 'M191'):
            v = w.get('S', w.get('R'))
            if v is not None: st['chamber'] = v
        elif c == 'M106':
            st['fans'][int(w.get('P', 0))] = w.get('S', 1.0)
        elif c == 'M107':
            st['fans'][int(w.get('P', 0))] = 0
        elif c == 'G29':
            st['mesh'] = w.get('S', 0) != 2
        elif c == 'M375': st['mesh'] = True
        elif c == 'M561': st['mesh'] = False
        elif c in REPLAY:
            key = (c, w.get('D', w.get('P', w.get('T'))))
            st['replay'][key] = s.split(';', 1)[0].strip()
    return st


def build_resume(lines, start, st, opt, src_name, info=''):
    x, y, z, e = st['pos']
    o = []; a = o.append
    a('; ===== GCODE DE REANUDACIÓN generado por Modix Monitor =====')
    a(f'; Archivo original: {src_name}')
    a(f'; Reanuda desde la línea {start + 1}: {lines[start].strip() if start < len(lines) else ""}')
    if info: a(f'; {info}')
    a(f'; Generado: {now_iso()}')
    a(f'; Punto de inicio: X{x:.3f} Y{y:.3f} Z{z:.3f} E{e:.5f}')
    a('; REVISE ESTE ARCHIVO ANTES DE IMPRIMIR.')
    a('G21')
    if opt['bed'] > 0: a(f'M140 S{opt["bed"]:.0f}')
    if st['chamber'] > 0: a(f'M141 S{st["chamber"]:.0f}')
    for t, temp in sorted(opt['temps'].items()):
        if temp > 0: a(f'M104 T{t} S{temp:.0f}')
    if opt['tool'] is not None: a(f'T{opt["tool"]}')
    a('M116 ; esperar a que todas las temperaturas se estabilicen')
    a('G90')
    if opt['home_xy']: a('G28 X Y ; home de X e Y')
    if opt['home_z']:
        a('G28 Z ; home de Z (verifique que es seguro con la pieza en la cama)')
    else:
        a(f'G92 Z{opt["z_now"]:.3f} ; altura real actual de la boquilla')
    if opt['mesh']: a('G29 S1 ; cargar heightmap / compensación de cama')
    for line in st['replay'].values():
        a(line)
    zsafe = max(z + opt['lift'], 0 if opt['home_z'] else opt['z_now'])
    a(f'G1 Z{zsafe:.3f} F600 ; subir para no chocar con la pieza')
    a(f'G1 X{x:.3f} Y{y:.3f} F6000 ; ir al punto de reanudación')
    if opt['purge'] > 0:
        a('M83'); a(f'G1 E{opt["purge"]:.2f} F150 ; purga')
    a(f'G1 Z{z:.3f} F600 ; bajar a la altura de la capa')
    if st['abs_e']:
        a('M82'); a(f'G92 E{e:.5f}')
    else:
        a('M83')
    a('G90' if st['abs_xyz'] else 'G91')
    for fan, sp in sorted(st['fans'].items()):
        a(f'M106 P{fan} S{sp:g}')
    if st['f']: a(f'G1 F{st["f"]:.0f}')
    a(f'; ----- Continúa el archivo original desde la línea {start + 1} -----')
    return '\n'.join(o + lines[start:]) + '\n'


# =============================================================== Duet HTTP
class Duet:
    def __init__(self, host, password=''):
        host = host.strip().rstrip('/')
        self.base = host if host.startswith('http') else 'http://' + host
        self.pw, self.key, self._tl = password, None, threading.local()
        self.command_lock=threading.RLock();self.auth_lock=threading.RLock();self._authenticated=False;self._saved_replies=[];self.interrupt_epoch=0;self.filament_options={'enabled':False,'interval':15}

    def _s(self):
        s = getattr(self._tl, 's', None)
        if s is None:
            s = self._tl.s = requests.Session();s.trust_env=False
            adapter=requests.adapters.HTTPAdapter(pool_connections=4,pool_maxsize=6,max_retries=0);s.mount('http://',adapter);s.mount('https://',adapter)
        return s

    def connect(self,force=False):
        with self.auth_lock:
            if self._authenticated and not force:return {'err':0,'sessionKey':self.key}
            j=self._s().get(self.base+'/rr_connect',params={'password':self.pw,'sessionKey':'yes'},timeout=(2,4)).json()
            if j.get('err',1) not in (0,1,2):j=self._s().get(self.base+'/rr_connect',params={'password':self.pw},timeout=(2,4)).json()
            if j.get('err',1)!=0:raise RuntimeError({1:'Contraseña Duet incorrecta',2:'Duet no tiene sesiones libres'}.get(j.get('err'),'Autenticación Duet rechazada'))
            self.key=j.get('sessionKey');self._authenticated=True;return j

    def get(self, path, params=None, timeout=5, retry=True):
        if path=='rr_gcode' and str((params or {}).get('gcode','')).strip().upper() in ('M112','M25','M0'):
            self.interrupt_epoch+=1
            return self._get(path,params,timeout,retry)
        if path in ('rr_reply','rr_gcode'):
            with self.command_lock:return self._get(path,params,timeout,retry)
        return self._get(path,params,timeout,retry)

    def _get(self, path, params=None, timeout=5, retry=True):
        h = {'X-Session-Key': str(self.key)} if self.key is not None else {}
        r = self._s().get(f'{self.base}/{path}', params=params, headers=h, timeout=timeout)
        if r.status_code == 401 and retry:
            self.connect(force=True); return self.get(path, params, timeout, False)
        r.raise_for_status()
        return r

    def model(self, key='', flags='d99vn', timeout=4):
        return self.get('rr_model', {'key': key, 'flags': flags}, timeout).json().get('result')

    def gcode(self, code):
        return self.get('rr_gcode', {'gcode': code})

    def query_filament(self,drive,matches,running=lambda:True):
        """Una consulta y su respuesta; consola y poller no pueden robar esa respuesta."""
        if isinstance(drive,bool) or drive not in (0,1):raise ValueError('Extrusor M591 inválido')
        with self.command_lock:
            if not running():return ''
            old=self.get('rr_reply',timeout=2).text.strip()
            if old:self._saved_replies.append(old)
            result=self.gcode(f'M591 D{drive}').json()
            if isinstance(result,dict) and result.get('err',0):raise RuntimeError('Duet rechazó la consulta M591')
            deadline=time.monotonic()+4;texts=[]
            while running() and time.monotonic()<deadline:
                text=self.get('rr_reply',timeout=2).text.strip()
                if text:
                    self._saved_replies.append(text);texts.append(text)
                    if matches(text):return text
                    if re.search(r'(^|\n)\s*Error\b',text,re.I):raise RuntimeError(text[:180])
                time.sleep(.08)
            return '\n'.join(texts)

    def take_saved_replies(self,blocking=True):
        if not self.command_lock.acquire(blocking):return ''
        try:
            result='\n'.join(self._saved_replies);self._saved_replies.clear();return result
        finally:self.command_lock.release()

    def download(self, name, timeout=300):
        return self.get('rr_download', {'name': name}, timeout).content

    def upload(self, name, path, timeout=900):
        h = {'X-Session-Key': str(self.key)} if self.key is not None else {}
        with open(path, 'rb') as f:
            r = self._s().post(f'{self.base}/rr_upload', params={'name': name}, data=f, headers=h, timeout=timeout)
        r.raise_for_status()
        if r.json().get('err', 0) != 0: raise RuntimeError(f'rr_upload: {r.text}')


class Poller(C.QThread):
    """Consulta la Modix en segundo plano para no congelar la interfaz."""
    data = C.pyqtSignal(dict)
    failed = C.pyqtSignal(str)

    def __init__(self, duet):
        super().__init__(); self.duet = duet; self.running = True

    def stop(self):
        self.running = False
        # Keep the QThread alive until any in-flight HTTP request has finished.
        self.wait()

    def run(self):
        d = self.duet; connected = False; seqs = {}; tools = job = comp = None; last_st = None; n = 0
        from dynamic_filament import DynamicFilament
        dynamic_filament=DynamicFilament()
        while self.running:
            t0 = time.time()
            try:
                if not connected:
                    d.connect(); connected = True; seqs = {}; tools = job = comp = None
                live = d.model('', 'd99fn') or {}
                if 'state' not in live:  # firmware sin consulta completa: pedir por partes
                    live = {k: d.model(k, 'd99fn') for k in ('state', 'job', 'move', 'heat')}
                st = (live.get('state') or {}).get('status')
                sq = live.get('seqs') or {}
                if tools is None or sq.get('tools') != seqs.get('tools'):
                    tools = d.model('tools', 'd99vn') or []
                if job is None or st != last_st or n % 5 == 0 or sq.get('job') != seqs.get('job'):
                    job = d.model('job', 'd99vn') or {}
                if comp is None or sq.get('move') != seqs.get('move'):
                    try: comp = d.model('move.compensation', 'd99vn') or {}
                    except Exception: comp = {}
                fil = None
                if st in ('pausing', 'paused'):
                    try: fil = d.model('sensors.filamentMonitors', 'd99vn') or []
                    except Exception: fil = None
                reply = None
                if 'reply' in seqs and sq.get('reply') != seqs.get('reply'):
                    try: reply = d.get('rr_reply', timeout=3).text.strip()
                    except Exception: pass
                sensor_report=dynamic_filament.step(d,live,tools,job,lambda:self.running)
                saved=d.take_saved_replies() if hasattr(d,'take_saved_replies') else ''
                reply='\n'.join(text for text in (reply,saved) if text) or None
                seqs, last_st, n = sq, st, n + 1
                self.data.emit({'live': live, 'job': job, 'tools': tools, 'comp': comp, 'reply': reply, 'fil': fil,'dynamic_filament':sensor_report})
            except Exception as e:
                connected = False
                self.failed.emit(str(e)[:200])
            while self.running and time.time() - t0 < POLL_S:
                time.sleep(0.05)


from resilient_poll import ResilientPoller as Poller

class Bg(C.QObject):
    done = C.pyqtSignal(object, object, object)
    want_view = C.pyqtSignal()   # el servidor web pide una captura nueva de la vista 3D


# =============================================================== Servidor remoto
class Shared:
    def __init__(self):
        self.cond = threading.Condition()
        self.cam = None; self.cam_id = 0; self.view = None
        self.status = {}; self.cam_seen = 0.0; self.view_seen = 0.0; self.running = True
        self.view_t = 0.0; self.view_evt = threading.Event(); self.request_view = None

    def put_cam(self, jpg):
        with self.cond:
            self.cam = jpg; self.cam_id += 1; self.cond.notify_all()


PAGE = r"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Modix Monitor</title>
<style>
:root{--bg:#0f1216;--card:#1a1f26;--tx:#e6e9ee;--mut:#8a94a3;--ac:#4aa3ff;--line:#2a313b}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:14px system-ui,"Segoe UI",Roboto,sans-serif}
header{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;padding:10px 16px;background:var(--card);position:sticky;top:0;z-index:2;border-bottom:1px solid var(--line)}
.st{font-weight:600;padding:2px 10px;border-radius:12px;background:#333}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px;padding:12px 16px}
.card{background:var(--card);border-radius:10px;padding:10px;min-width:0}
.card h2{font-size:12px;margin:0 0 8px;color:var(--mut);text-transform:uppercase;letter-spacing:.06em}
img{width:100%;border-radius:6px;background:#000;display:block;min-height:120px}
.mono{font-family:Consolas,"Courier New",monospace}.big{font-size:22px;margin:6px 0}
.bar{height:8px;background:#333;border-radius:4px;overflow:hidden;margin:8px 0}.bar>div{height:100%;width:0;background:var(--ac)}
pre{white-space:pre;overflow:auto;margin:0;font-size:12px;line-height:1.45}.cur{background:#3a4a1e;display:block}
table{width:100%;border-collapse:collapse;font-size:12px}td,th{padding:4px 6px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.wide{grid-column:1/-1}.scroll{overflow:auto}small,a{color:var(--mut)}.sw{display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:-1px}
</style></head><body>
<header><b>Modix Big Meter</b><span id="st" class="st">—</span><span id="file" class="mono"></span><span id="pct"></span><small id="age"></small></header>
<main>
<div class="card"><h2>Cámara</h2><img id="cam" alt="Cámara"><small><a href="#" id="camMode">Si el video no carga, usar modo imagen</a></small></div>
<div class="card"><h2>Vista 3D (igual que en el equipo)</h2><img id="view" alt="Vista 3D"></div>
<div class="card"><h2>Boquilla</h2><div id="tool"></div><div class="mono big" id="xyz"></div><div class="mono" id="temps"></div>
<div class="bar"><div id="bar"></div></div><div id="layer"></div></div>
<div class="card"><h2>Código en ejecución</h2><pre id="code" class="mono"></pre></div>
<div class="card wide"><h2>Eventos (pausas, errores, cancelaciones)</h2><div class="scroll"><table>
<thead><tr><th>Fecha</th><th>Evento</th><th>Línea</th><th>Capa</th><th>Herr.</th><th>X / Y / Z</th><th>Detalle</th></tr></thead>
<tbody id="ev"></tbody></table></div></div>
</main>
<script>
const $=id=>document.getElementById(id);let snap=false;
function camLoop(){if(!snap)return;const i=new Image();i.onload=()=>{$('cam').src=i.src;setTimeout(camLoop,350)};i.onerror=()=>setTimeout(camLoop,2000);i.src='cam.jpg?'+Date.now()}
function useSnap(){if(snap)return;snap=true;$('camMode').textContent='Modo imagen activo';camLoop()}
$('cam').onerror=()=>{if(!snap)setTimeout(()=>{if(!snap)$('cam').src='stream.mjpg?'+Date.now()},3000)};
$('camMode').onclick=e=>{e.preventDefault();useSnap()};$('cam').src='stream.mjpg';
setInterval(()=>{const i=new Image();i.onload=()=>{$('view').src=i.src};i.src='view.jpg?'+Date.now()},2500);
function td(t){const c=document.createElement('td');c.textContent=t==null?'':t;return c}
function render(s){
 $('st').textContent=s.estado||'—';$('st').style.background=s.color||'#333';$('file').textContent=s.archivo||'';
 $('pct').textContent=s.progreso!=null?s.progreso.toFixed(1)+' %':'';$('bar').style.width=(s.progreso||0)+'%';
 $('tool').textContent=s.herramienta||'';$('xyz').textContent=s.xyz||'';$('temps').textContent=s.temps||'';
 $('layer').innerHTML='';if(s.capa){const sw=document.createElement('span');sw.className='sw';sw.style.background=s.capa_color||'#888';
 $('layer').append(sw,' Capa '+s.capa+' / '+s.capas+'   Z='+s.z_capa+'   Línea '+s.linea+' / '+s.lineas)}
 const pre=$('code');pre.innerHTML='';(s.codigo||[]).forEach(r=>{const sp=document.createElement('span');sp.textContent=r[0]+'  '+r[1]+'\n';if(r[2])sp.className='cur';pre.append(sp)});
 const tb=$('ev');tb.innerHTML='';(s.eventos||[]).forEach(e=>{const tr=document.createElement('tr');const c=td(e.evento);c.style.color=e.color||'';c.style.fontWeight='600';
 tr.append(td(e.fecha),c,td(e.linea),td(e.capa),td(e.herramienta),td([e.x,e.y,e.z].map(v=>v==null?'-':v).join(' / ')),td(e.detalle));tb.append(tr)});
 $('age').textContent=s.hora?('actualizado '+s.hora):'';}
async function poll(){try{const r=await fetch('api/status',{cache:'no-store'});if(r.ok)render(await r.json())}catch(e){$('age').textContent='sin conexión con el equipo'}setTimeout(poll,1000)}
poll();
</script></body></html>"""


def make_handler(sh, user, pw):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def _auth(self):
            if not pw:
                return True
            h = self.headers.get('Authorization', '')
            if h.startswith('Basic '):
                try:
                    u, _, p = base64.b64decode(h[6:]).decode('utf8').partition(':')
                    if hmac.compare_digest(u.encode(), user.encode()) and hmac.compare_digest(p.encode(), pw.encode()):
                        return True
                except Exception:
                    pass
            self.send_response(401); self.send_header('WWW-Authenticate', 'Basic realm="Modix Monitor", charset="UTF-8"')
            self.send_header('Content-Length', '0'); self.end_headers(); return False

        def _send(self, code, ctype, body):
            self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)

        def do_GET(self):
            try:
                if not self._auth(): return
                p = urlparse(self.path).path
                if p in ('/', '/index.html'):
                    self._send(200, 'text/html; charset=utf-8', PAGE.encode('utf-8'))
                elif p == '/api/status':
                    self._send(200, 'application/json; charset=utf-8', json.dumps(sh.status, ensure_ascii=False, default=str).encode('utf-8'))
                elif p == '/cam.jpg':
                    sh.cam_seen = time.time(); jpg = sh.cam
                    self._send(200, 'image/jpeg', jpg) if jpg else self._send(404, 'text/plain', b'sin camara')
                elif p == '/view.jpg':
                    sh.view_seen = time.time()
                    if (sh.view is None or time.time() - sh.view_t > 3) and sh.request_view:
                        sh.view_evt.clear(); sh.request_view(); sh.view_evt.wait(2.0)   # captura inmediata
                    jpg = sh.view
                    self._send(200, 'image/jpeg', jpg) if jpg else self._send(404, 'text/plain', b'sin vista')
                elif p == '/stream.mjpg':
                    self._stream()
                else:
                    self._send(404, 'text/plain', b'404')
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                pass

        def _stream(self):
            self.send_response(200); self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=frame')
            self.send_header('Cache-Control', 'no-store'); self.end_headers()
            last = -1
            while sh.running:
                sh.cam_seen = time.time()
                with sh.cond:
                    sh.cond.wait_for(lambda: sh.cam_id != last or not sh.running, timeout=2)
                    jpg, cid = sh.cam, sh.cam_id
                if cid == last or not jpg:
                    continue
                last = cid
                self.wfile.write(b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n' % len(jpg) + jpg + b'\r\n')
    return H


# =============================================================== Diálogo de reanudación
class ResumeDialog(W.QDialog):
    def __init__(self, parent, g, line_idx, st, ev):
        super().__init__(parent)
        self.setWindowTitle('Generar GCODE de reanudación'); self.setMinimumWidth(520)
        f = W.QFormLayout(self)
        info = W.QLabel(f'Archivo: <b>{html.escape(os.path.basename(g.path))}</b><br>'
                        f'Evento: <b>{html.escape(str(ev.get("evento", "-")))}</b> {ev.get("fecha", "")}<br>'
                        f'Línea sugerida: <b>{line_idx + 1}</b> — <span style="font-family:monospace">'
                        f'{html.escape(g.text[line_idx][:70])}</span><br>'
                        '<span style="color:#888">Se reanuda desde el inicio de esa línea (el movimiento interrumpido se repite completo).</span>')
        info.setWordWrap(True); f.addRow(info)
        self.line = W.QSpinBox(); self.line.setRange(1, len(g.text)); self.line.setValue(line_idx + 1)
        f.addRow('Reanudar desde la línea:', self.line)
        self.bed = W.QDoubleSpinBox(); self.bed.setRange(0, 200); self.bed.setValue(st['bed']); self.bed.setSuffix(' °C')
        f.addRow('Temperatura de cama:', self.bed)
        self.temps = {}
        tools = sorted(set(st['temps']) | set(g.tools_used))
        for t in tools:
            sp = W.QDoubleSpinBox(); sp.setRange(0, 500); sp.setValue(st['temps'].get(t, 0)); sp.setSuffix(' °C')
            self.temps[t] = sp; f.addRow(f'Temperatura herramienta T{t}:', sp)
        self.tool = W.QSpinBox(); self.tool.setRange(0, 9)
        evt = str(ev.get('herramienta', ''))
        self.tool.setValue(st['tool'] if st['tool'] is not None else (int(evt) if evt.isdigit() else 0))
        f.addRow('Herramienta activa:', self.tool)
        self.home_xy = W.QCheckBox('Hacer home de X e Y (G28 X Y)'); self.home_xy.setChecked(True); f.addRow(self.home_xy)
        self.g92 = W.QRadioButton('Mantener Z: la boquilla está a esta altura (G92 Z)'); self.g92.setChecked(True)
        self.homez = W.QRadioButton('Hacer home de Z (G28 Z) — solo si es seguro con la pieza en la cama')
        f.addRow(self.g92); f.addRow(self.homez)
        self.z_now = W.QDoubleSpinBox(); self.z_now.setRange(0, 2000); self.z_now.setDecimals(3); self.z_now.setSuffix(' mm')
        zv = ev.get('z')
        try: zv = float(zv)
        except (TypeError, ValueError): zv = float(st['pos'][2])
        self.z_now.setValue(zv); f.addRow('Altura Z actual de la boquilla:', self.z_now)
        self.homez.toggled.connect(lambda on: self.z_now.setEnabled(not on))
        self.mesh = W.QCheckBox('Activar compensación de cama (G29 S1)'); self.mesh.setChecked(st['mesh']); f.addRow(self.mesh)
        self.lift = W.QDoubleSpinBox(); self.lift.setRange(0, 100); self.lift.setValue(5); self.lift.setSuffix(' mm')
        f.addRow('Elevación de seguridad sobre la capa:', self.lift)
        self.purge = W.QDoubleSpinBox(); self.purge.setRange(0, 100); self.purge.setValue(0); self.purge.setSuffix(' mm de filamento')
        f.addRow('Purga antes de bajar:', self.purge)
        bb = W.QDialogButtonBox(W.QDialogButtonBox.Ok | W.QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept); bb.rejected.connect(self.reject); f.addRow(bb)

    def options(self):
        return dict(bed=self.bed.value(), temps={t: s.value() for t, s in self.temps.items()}, tool=self.tool.value(),
                    home_xy=self.home_xy.isChecked(), home_z=self.homez.isChecked(), z_now=self.z_now.value(),
                    mesh=self.mesh.isChecked(), lift=self.lift.value(), purge=self.purge.value())


# =============================================================== Ventana principal
class Main(W.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Modix Big Meter - Monitor'); self.resize(1600, 920)
        self.cfg = C.QSettings('MODIX_6', 'MonitorNativo')
        self.g = None; self.path = None; self.cap = None; self.duet = None; self.poller = None
        self.hm = None; self.bed_item = None; self.verts = None; self.cols = None
        self.k_live = None; self.line_live = None; self.k_manual = None; self._drawn = None; self._code_idx = None
        self.prev_st = None; self.snap = None; self.snap_active = None; self.cancel_logged = False
        self.conn_lost = False; self.faulted = set(); self.last_ck = None
        self.live = {}; self.job = {}; self.tools = []; self.comp = {}; self.file_match = False
        self.events = []; self.shared = Shared(); self.server = None; self.tunnel = None; self._cam_enc_t = 0
        self.replies = []; self.fil_mon = None; self.pause_eval = None; self.auto_resuming = False; self.auto_cancelling = None
        self.fil = self._load_fil()
        self._bg = Bg(); self._bg.done.connect(lambda cb, res, err: cb(res, err))
        self._bg.want_view.connect(lambda: self.grab_view(force=True))
        self.shared.request_view = self._bg.want_view.emit
        os.makedirs(LOG_DIR, exist_ok=True)
        self._build_ui()
        self._load_events(); self.update_fil_label()
        self.t_cam = C.QTimer(self, interval=40); self.t_cam.timeout.connect(self.frame)
        self.t_view = C.QTimer(self, interval=2500); self.t_view.timeout.connect(self.grab_view); self.t_view.start()
        self.push_remote()

    # ------------------------------------------------------------ UI
    def _build_ui(self):
        cfg = self.cfg
        self.ip = W.QLineEdit(cfg.value('ip', '')); self.ip.setPlaceholderText('IP de la Modix, ej. 192.168.1.50'); self.ip.setFixedWidth(200)
        self.pw = W.QLineEdit(); self.pw.setEchoMode(W.QLineEdit.Password); self.pw.setPlaceholderText('contraseña (si tiene)'); self.pw.setFixedWidth(130)
        self.b_con = W.QPushButton('Conectar'); self.b_con.clicked.connect(self.toggle_connect)
        b_open = W.QPushButton('Abrir GCODE'); b_open.clicked.connect(self.open_gcode)
        b_dl = W.QPushButton('Bajar GCODE del trabajo'); b_dl.clicked.connect(self.fetch_job)
        b_up = W.QPushButton('Subir e imprimir'); b_up.clicked.connect(lambda: self.upload(self.path))
        self.status = W.QLabel('Desconectado'); self.status.setWordWrap(True)
        top = W.QHBoxLayout()
        for w in (W.QLabel('IP:'), self.ip, self.pw, self.b_con, b_open, b_dl, b_up):
            top.addWidget(w)
        top.addWidget(self.status, 1)

        self.banner = W.QLabel(); self.banner.hide(); self.banner.setWordWrap(True)
        self.banner.setCursor(C.Qt.PointingHandCursor); self.banner.setToolTip('Clic para ocultar')
        self.banner.mousePressEvent = lambda e: self.banner.hide()

        # --- 3D
        self.view = gl.GLViewWidget(); self.view.setBackgroundColor((20, 22, 28))
        self.grid = gl.GLGridItem(); self.view.addItem(self.grid)
        self.item_ghost = gl.GLLinePlotItem(mode='lines', width=1.0, antialias=False, glOptions='translucent')
        self.item_done = gl.GLLinePlotItem(mode='lines', width=1.0, antialias=False)
        self.item_cur = gl.GLLinePlotItem(mode='lines', width=3.0, antialias=True)
        self.noz_real = gl.GLScatterPlotItem(size=14, color=(1, 0.15, 0.15, 1), pxMode=True)
        self.noz_file = gl.GLScatterPlotItem(size=9, color=(0.2, 1, 0.3, 1), pxMode=True)
        self.noz_body = gl.GLLinePlotItem(mode='lines', width=3, color=(1, 0.3, 0.3, 0.9))
        for it in (self.item_ghost, self.item_done, self.item_cur, self.noz_body, self.noz_real, self.noz_file):
            self.view.addItem(it)
        self.noz_file.setGLOptions('additive')

        self.mode = W.QComboBox(); self.mode.addItems(['En vivo (hasta la línea actual)', 'Modelo completo', 'Manual (por capa)'])
        self.mode.setCurrentIndex(int(cfg.value('mode', 0))); self.mode.currentIndexChanged.connect(self.on_mode)
        self.colmode = W.QComboBox(); self.colmode.addItems(['Color por capa', 'Color por altura', 'Color por herramienta'])
        self.colmode.currentIndexChanged.connect(self.recolor)
        self.ghost = W.QCheckBox('Resto en gris'); self.ghost.setChecked(True); self.ghost.toggled.connect(self.redraw)
        self.hilite = W.QCheckBox('Resaltar capa actual'); self.hilite.setChecked(True); self.hilite.toggled.connect(self.redraw)
        row1 = W.QHBoxLayout()
        for w in (W.QLabel('Vista:'), self.mode, self.colmode, self.ghost, self.hilite):
            row1.addWidget(w)
        row1.addStretch(1)

        b_hm = W.QPushButton('Heightmap de la Modix'); b_hm.clicked.connect(self.fetch_heightmap)
        b_hmf = W.QPushButton('Abrir heightmap.csv'); b_hmf.clicked.connect(self.open_heightmap)
        self.show_bed = W.QCheckBox('Mostrar cama'); self.show_bed.setChecked(True); self.show_bed.toggled.connect(self.apply_heightmap)
        self.deform = W.QCheckBox('Deformar modelo según la cama'); self.deform.setChecked(True); self.deform.toggled.connect(self.apply_heightmap)
        self.exag = W.QDoubleSpinBox(); self.exag.setRange(1, 500); self.exag.setValue(float(cfg.value('exag', 20))); self.exag.setPrefix('× ')
        self.exag.setToolTip('Exageración vertical de las desviaciones de la cama'); self.exag.editingFinished.connect(self.apply_heightmap)
        self.hm_lbl = W.QLabel('Sin heightmap')
        row2 = W.QHBoxLayout()
        for w in (W.QLabel('Cama:'), b_hm, b_hmf, self.show_bed, self.deform, W.QLabel('Exageración'), self.exag, self.hm_lbl):
            row2.addWidget(w)
        row2.addStretch(1)

        self.slider = W.QSlider(C.Qt.Horizontal); self.slider.valueChanged.connect(self.on_slider)
        self.line_lbl = W.QLabel('Línea: -'); self.line_lbl.setStyleSheet('font-family:Consolas,monospace'); self.line_lbl.setTextFormat(C.Qt.RichText)
        left = W.QWidget(); lv = W.QVBoxLayout(left); lv.setContentsMargins(0, 0, 0, 0)
        lv.addWidget(self.view, 1); lv.addLayout(row1); lv.addLayout(row2); lv.addWidget(self.slider); lv.addWidget(self.line_lbl)

        # --- panel boquilla
        self.noz = W.QLabel('Boquilla: sin datos'); self.noz.setTextFormat(C.Qt.RichText)
        self.noz.setStyleSheet('background:#151a20;color:#e6e9ee;padding:8px;border-radius:6px;font-family:Consolas,monospace;font-size:13px')

        # --- cámara
        self.cam_sel = W.QComboBox(); self.cam_sel.setEditable(True); self.fill_cams()
        self.cam_sel.setToolTip('Elige una cámara o escribe una URL (ej. http://IP:8080/cam.mjpg)')
        if cfg.value('cam'): self.cam_sel.setCurrentText(cfg.value('cam'))
        b_cam = W.QPushButton('Iniciar cámara'); b_cam.clicked.connect(self.start_cam)
        b_ref = W.QPushButton('↻'); b_ref.setFixedWidth(30); b_ref.clicked.connect(self.fill_cams)
        self.video = W.QLabel('Sin cámara'); self.video.setAlignment(C.Qt.AlignCenter)
        self.video.setMinimumSize(320, 240); self.video.setStyleSheet('background:#111;color:#888')
        self.video.setSizePolicy(W.QSizePolicy.Ignored, W.QSizePolicy.Ignored)
        camw = W.QWidget(); cv = W.QVBoxLayout(camw); cv.setContentsMargins(0, 0, 0, 0)
        h = W.QHBoxLayout(); h.addWidget(W.QLabel('Cámara / URL:')); h.addWidget(self.cam_sel, 1); h.addWidget(b_ref); h.addWidget(b_cam)
        cv.addLayout(h); cv.addWidget(self.video, 1)

        # --- pestañas
        self.tabs = W.QTabWidget()
        self.code = W.QPlainTextEdit(); self.code.setReadOnly(True); self.code.setLineWrapMode(W.QPlainTextEdit.NoWrap)
        self.code.setFont(G.QFont('Consolas', 9))
        self.tabs.addTab(self.code, 'Código')
        self.tabs.addTab(self._events_tab(), 'Eventos')
        self.tabs.addTab(self._remote_tab(), 'Acceso remoto')

        rsp = W.QSplitter(C.Qt.Vertical); rsp.addWidget(self.noz); rsp.addWidget(camw); rsp.addWidget(self.tabs)
        rsp.setSizes([110, 420, 330])
        sp = W.QSplitter(); sp.addWidget(left); sp.addWidget(rsp); sp.setSizes([900, 700])
        c = W.QWidget(); v = W.QVBoxLayout(c); v.addLayout(top); v.addWidget(self.banner); v.addWidget(sp, 1)
        self.setCentralWidget(c)

    def _events_tab(self):
        w = W.QWidget(); v = W.QVBoxLayout(w)
        self.auto_fil = W.QCheckBox('Reanudar automáticamente si falta filamento')
        self.auto_fil.setChecked(str(self.cfg.value('auto_fil', 'false')).lower() == 'true')
        self.auto_fil.toggled.connect(lambda on: self.cfg.setValue('auto_fil', 'true' if on else 'false'))
        self.fil_limit = W.QSpinBox(); self.fil_limit.setRange(1, 10); self.fil_limit.setValue(int(self.cfg.value('fil_limit', 2)))
        self.fil_limit.setToolTip('Con este número de errores de filamento seguidos en la misma boquilla la impresión se CANCELA (M0)')
        self.fil_limit.valueChanged.connect(lambda x: self.cfg.setValue('fil_limit', x))
        self.fil_delay = W.QSpinBox(); self.fil_delay.setRange(0, 600); self.fil_delay.setValue(int(self.cfg.value('fil_delay', 5)))
        self.fil_delay.setSuffix(' s'); self.fil_delay.valueChanged.connect(lambda x: self.cfg.setValue('fil_delay', x))
        self.fil_lbl = W.QLabel(); self.fil_lbl.setStyleSheet('color:#f5a623')
        fh = W.QHBoxLayout()
        for x in (self.auto_fil, W.QLabel(' Cancelar la impresión en el error n.º'), self.fil_limit, W.QLabel('seguido en la misma boquilla. Esperar'),
                  self.fil_delay, W.QLabel('antes de reanudar.')):
            fh.addWidget(x)
        fh.addStretch(1); v.addLayout(fh); v.addWidget(self.fil_lbl)
        self.ev_table = W.QTableWidget(0, 10)
        self.ev_table.setHorizontalHeaderLabels(['Fecha', 'Evento', 'Línea', 'Byte', 'Capa', 'Z capa', 'Herr.', 'X / Y / Z', 'Archivo', 'Detalle'])
        self.ev_table.setEditTriggers(W.QAbstractItemView.NoEditTriggers)
        self.ev_table.setSelectionBehavior(W.QAbstractItemView.SelectRows)
        self.ev_table.horizontalHeader().setStretchLastSection(True)
        self.ev_table.verticalHeader().setVisible(False)
        self.ev_table.doubleClicked.connect(self.goto_event)
        v.addWidget(self.ev_table, 1)
        h = W.QHBoxLayout()
        for txt, fn in (('Ir a la línea', self.goto_event), ('Generar GCODE de reanudación', self.make_resume),
                        ('Reanudar con resurrect.g (M916)', self.resume_m916), ('Abrir carpeta de registros', self.open_logs)):
            b = W.QPushButton(txt); b.clicked.connect(fn); h.addWidget(b)
        h.addStretch(1); v.addLayout(h)
        return w

    def _remote_tab(self):
        w = W.QWidget(); f = W.QFormLayout(w)
        self.port = W.QSpinBox(); self.port.setRange(1024, 65535); self.port.setValue(int(self.cfg.value('port', 8765)))
        self.web_user = W.QLineEdit(self.cfg.value('web_user', 'modix'))
        self.web_pw = W.QLineEdit(); self.web_pw.setEchoMode(W.QLineEdit.Password)
        self.web_pw.setPlaceholderText('obligatoria para acceso por Internet')
        self.b_srv = W.QPushButton('Iniciar servidor web'); self.b_srv.clicked.connect(self.toggle_server)
        self.srv_lbl = W.QLabel('Detenido'); self.srv_lbl.setTextInteractionFlags(C.Qt.TextSelectableByMouse); self.srv_lbl.setOpenExternalLinks(True)
        self.b_tun = W.QPushButton('Abrir acceso por Internet (cloudflared)'); self.b_tun.clicked.connect(self.toggle_tunnel)
        self.tun_lbl = W.QLabel('-'); self.tun_lbl.setTextInteractionFlags(C.Qt.TextSelectableByMouse); self.tun_lbl.setOpenExternalLinks(True)
        b_copy = W.QPushButton('Copiar enlace'); b_copy.clicked.connect(lambda: W.QApplication.clipboard().setText(getattr(self, 'tunnel_url', '') or ''))
        f.addRow('Puerto:', self.port); f.addRow('Usuario:', self.web_user); f.addRow('Contraseña:', self.web_pw)
        f.addRow(self.b_srv, self.srv_lbl)
        th = W.QHBoxLayout(); th.addWidget(self.tun_lbl, 1); th.addWidget(b_copy)
        f.addRow(self.b_tun, th)
        tip = W.QLabel('• En la misma red (Wi‑Fi del FabLab): abra la dirección local en el celular o PC.<br>'
                       '• Fuera de la red: use el botón de cloudflared (crea un enlace https temporal; requiere '
                       '<i>winget install Cloudflare.cloudflared</i>) o instale <b>Tailscale</b> en este PC y en el celular '
                       'y abra http://&lt;IP‑Tailscale&gt;:puerto (privado, sin exponer nada a Internet).<br>'
                       '• La página es solo de visualización: no puede pausar ni modificar la impresión.')
        tip.setWordWrap(True); tip.setStyleSheet('color:#8a94a3'); f.addRow(tip)
        return w

    # ------------------------------------------------------------ utilidades
    def run_bg(self, fn, cb):
        def work():
            try: res, err = fn(), None
            except Exception as e: res, err = None, e
            self._bg.done.emit(cb, res, err)
        threading.Thread(target=work, daemon=True).start()

    def msg(self, text):
        self.status.setText(text)

    # ------------------------------------------------------------ GCODE / 3D
    def open_gcode(self):
        p, _ = W.QFileDialog.getOpenFileName(self, 'GCODE', self.cfg.value('dir', ''), 'GCODE (*.gcode *.gco *.g *.nc);;Todos (*)')
        if p:
            self.cfg.setValue('dir', os.path.dirname(p)); self.load(p)

    def fetch_job(self):
        """Baja de la Modix el GCODE del trabajo actual."""
        if not self.duet: self.msg('Conéctese primero a la Modix'); return
        name = ((self.job.get('file') or {}).get('fileName')) or self.job.get('lastFileName')
        if not name: self.msg('No hay trabajo activo en la Modix'); return
        self.msg(f'Bajando {name}…')
        dst = tempfile.mkdtemp(prefix='trabajo_',dir=os.path.dirname(LOG_DIR)); os.makedirs(dst, exist_ok=True)
        p = os.path.join(dst, os.path.basename(name))

        def work():
            data = self.duet.download(name)
            with open(p, 'wb') as f: f.write(data)
            return p
        self.run_bg(work, lambda res, err: self.load(res) if res else self.msg(f'Error al bajar GCODE: {err}'))

    def load(self, p):
        self.msg(f'Cargando {os.path.basename(p)}…'); W.QApplication.setOverrideCursor(C.Qt.WaitCursor)
        self.run_bg(lambda: parse_gcode(p), self._loaded)

    def _loaded(self, g, err):
        W.QApplication.restoreOverrideCursor()
        if err: self.msg(f'Error al leer el GCODE: {err}'); return
        self.g, self.path = g, g.path
        self.k_live = self.line_live = self.k_manual = None; self._drawn = None; self._code_idx = None
        self.check_match()
        if not g.N:
            self.msg('GCODE sin movimientos de extrusión'); self.redraw(); return
        self.recolor(redraw=False); self.build_verts()
        lo = g.segs.reshape(-1, 3).min(0); hi = g.segs.reshape(-1, 3).max(0); c = (lo + hi) / 2
        self.grid.resetTransform(); self.grid.setSize(x=float(hi[0] - lo[0]) + 20, y=float(hi[1] - lo[1]) + 20, z=0)
        self.grid.setSpacing(10, 10, 1); self.grid.translate(float(c[0]), float(c[1]), 0.0)
        self.view.opts['center'] = Vector(float(c[0]), float(c[1]), float(c[2]))
        self.view.setCameraPosition(distance=float(max(hi - lo)) * 2, elevation=30, azimuth=-60)
        self.slider.blockSignals(True); self.slider.setRange(0, g.nl - 1); self.slider.setValue(g.nl - 1); self.slider.blockSignals(False)
        self.msg(f'{os.path.basename(g.path)}: {g.N} segmentos, {g.nl} capas (por {g.layer_src}), {len(g.text)} líneas, '
                 f'herramientas {", ".join("T%d" % t for t in g.tools_used)}')
        if self.live: self.on_poll_state()
        self.redraw(); self.push_remote()

    def recolor(self, *_, redraw=True):
        g = self.g
        if not g or not g.N: return
        m = self.colmode.currentIndex()
        if m == 0:
            rgb = layer_rgb(g.nl)[g.layer_of]
        elif m == 1:
            z = g.segs[:, 1, 2]; t = (z - z.min()) / max(float(z.max() - z.min()), 1e-6)
            rgb = np.stack([0.15 + 0.85 * t, 0.55 + 0.3 * (1 - t), 1.0 - 0.8 * t], 1)
        else:
            rgb = TOOL_RGB[g.seg_tool % len(TOOL_RGB)]
        rgba = np.concatenate([rgb, np.ones((len(rgb), 1))], 1).astype(np.float32)
        self.cols = np.repeat(rgba[:, None, :], 2, 1)
        hl = rgba.copy(); hl[:, :3] = 0.45 * hl[:, :3] + 0.55
        self.cols_hl = np.repeat(hl[:, None, :], 2, 1)
        self._drawn = None
        if redraw: self.redraw()

    def build_verts(self):
        g = self.g
        if not g or not g.N: return
        self.verts = g.segs.copy()
        if self.hm and self.deform.isChecked():
            pts = g.segs.reshape(-1, 3)
            dz = self.hm.at(pts[:, 0], pts[:, 1]) * self.hm.fade_factor(pts[:, 2]) * self.exag.value()
            self.verts[:, :, 2] += dz.reshape(-1, 2).astype(np.float32)
        self._drawn = None

    def bed_dz(self, x, y, z):
        if self.hm and self.deform.isChecked():
            return float(self.hm.at(x, y) * self.hm.fade_factor(z) * self.exag.value())
        return 0.0

    def current_k(self):
        g = self.g; m = self.mode.currentIndex()
        if m == 0:
            if self.k_live is not None:return self.k_live
            # An active job with an unverified local file has no confirmed printed paths.
            return 0 if (self.live.get('state') or {}).get('status') in ACTIVE else g.N
        if m == 1: return g.N
        return self.k_manual if self.k_manual is not None else int(g.layer_end[self.slider.value()])

    def _set(self, item, a, b, maxn, cols=None, const=None):
        if b <= a:
            item.setData(pos=np.zeros((0, 3), np.float32), color=(1, 1, 1, 1)); return
        step = max(1, -(-(b - a) // maxn))
        v = self.verts[a:b:step].reshape(-1, 3)
        item.setData(pos=v, color=cols[a:b:step].reshape(-1, 4) if cols is not None else const)

    def redraw(self, *_):
        g = self.g
        if not g or not g.N or self.verts is None:
            for it in (self.item_done, self.item_ghost, self.item_cur):
                it.setData(pos=np.zeros((0, 3), np.float32), color=(1, 1, 1, 1))
            self.update_markers(); return
        m = self.mode.currentIndex(); k = self.current_k()
        if m == 2: L = self.slider.value() if self.k_manual is None else g.layer_at_k(max(self.k_manual - 1, 0))
        elif self.k_live is not None: L = g.layer_at_k(self.k_live)
        else: L = None
        key = (k, m, L, self.ghost.isChecked(), self.hilite.isChecked(), id(self.verts), id(self.cols))
        if key != self._drawn:
            self._drawn = key
            self._set(self.item_done, 0, k, MAX_DRAW, cols=self.cols)
            if self.ghost.isChecked() and k < g.N:
                self._set(self.item_ghost, k, g.N, MAX_GHOST, const=(0.62, 0.65, 0.7, 0.13))
            else:
                self._set(self.item_ghost, 0, 0, 1)
            if self.hilite.isChecked() and L is not None:
                a = int(g.layer_start[L]); b = int(g.layer_end[L]) if m == 1 else min(int(g.layer_end[L]), k)
                self._set(self.item_cur, a, b, 200000, cols=self.cols_hl)
            else:
                self._set(self.item_cur, 0, 0, 1)
        # etiqueta de línea / capa
        if m == 0 and self.line_live is not None: idx = self.line_live
        elif k > 0: idx = int(g.seg_line[k - 1])
        else: idx = 0
        Ls = L if L is not None else g.layer_at_k(max(k - 1, 0))
        col = hexcol(layer_rgb(g.nl)[Ls]) if self.colmode.currentIndex() == 0 else '#ffffff'
        esc = html.escape(g.text[idx][:90])
        self.line_lbl.setText(f'<span style="color:{col};font-size:16px">■</span> Capa <b>{Ls + 1}</b>/{g.nl} '
                              f'(Z={g.layer_z[Ls]:.2f}) &nbsp;|&nbsp; Línea <b>{idx + 1}</b>/{len(g.text)}: {esc}')
        self.show_code(idx)
        self.update_markers()

    def update_markers(self):
        g = self.g
        # posición real informada por la Modix
        xyz = self.real_xyz()
        if xyz is not None:
            x, y, z = xyz; z2 = z + self.bed_dz(x, y, z)
            self.noz_real.setData(pos=np.array([[x, y, z2]], np.float32))
            self.noz_body.setData(pos=np.array([[x, y, z2], [x, y, z2 + 25]], np.float32))
        else:
            self.noz_real.setData(pos=np.zeros((0, 3), np.float32)); self.noz_body.setData(pos=np.zeros((0, 3), np.float32))
        # posición esperada según el archivo
        fp = None
        if g is not None and len(g.mv_pos):
            idx = self.line_live if (self.mode.currentIndex() != 2 and self.line_live is not None) else (
                int(g.seg_line[self.current_k() - 1]) if g.N and self.current_k() > 0 else None)
            if idx is not None: fp = g.pos_at_line(idx)
        if fp is not None:
            self.noz_file.setData(pos=np.array([[fp[0], fp[1], fp[2] + self.bed_dz(fp[0], fp[1], fp[2])]], np.float32))
        else:
            self.noz_file.setData(pos=np.zeros((0, 3), np.float32))
        self.file_xyz = fp

    def on_mode(self, i):
        self.cfg.setValue('mode', i)
        if i != 2: self.k_manual = None
        self.redraw(); self.push_remote()

    def on_slider(self, v):
        self.k_manual = None
        if self.mode.currentIndex() != 2:
            self.mode.blockSignals(True); self.mode.setCurrentIndex(2); self.mode.blockSignals(False)
        self.redraw()

    def goto_line(self, idx):
        g = self.g
        if not g: return
        self.k_manual = max(g.k_at_line(idx + 1), 0)
        self.mode.blockSignals(True); self.mode.setCurrentIndex(2); self.mode.blockSignals(False)
        self.slider.blockSignals(True); self.slider.setValue(g.layer_at_k(max(self.k_manual - 1, 0))); self.slider.blockSignals(False)
        self.redraw(); self.show_code(idx, force=True); self.tabs.setCurrentIndex(0)

    def show_code(self, idx, force=False):
        g = self.g
        if not g or (idx == self._code_idx and not force): return
        self._code_idx = idx
        a, b = max(0, idx - 14), min(len(g.text), idx + 15)
        wd = len(str(b))
        self.code.setPlainText('\n'.join(f'{i + 1:>{wd}}  {g.text[i]}' for i in range(a, b)))
        blk = self.code.document().findBlockByNumber(idx - a)
        sel = W.QTextEdit.ExtraSelection(); sel.format.setBackground(G.QColor('#3a4a1e'))
        sel.format.setProperty(G.QTextFormat.FullWidthSelection, True)
        cur = G.QTextCursor(blk); sel.cursor = cur
        self.code.setExtraSelections([sel]); self.code.setTextCursor(cur); self.code.centerCursor()

    # ------------------------------------------------------------ Heightmap
    def fetch_heightmap(self):
        if not self.duet: self.msg('Conéctese primero a la Modix'); return
        comp = self.comp or {}
        name = comp.get('file') or '0:/sys/heightmap.csv'
        if not str(name).startswith('0:'): name = '0:/sys/' + str(name)
        fade = float(comp.get('fadeHeight') or 0)
        self.msg(f'Bajando {name}…')
        self.run_bg(lambda: self.duet.download(name, 20).decode('utf8', 'ignore'),
                    lambda res, err: self.set_heightmap(res, name, fade) if res else self.msg(f'Error al bajar heightmap: {err}'))

    def open_heightmap(self):
        p, _ = W.QFileDialog.getOpenFileName(self, 'Heightmap', self.cfg.value('dir', ''), 'CSV (*.csv);;Todos (*)')
        if p:
            with open(p, encoding='utf8', errors='ignore') as f:
                self.set_heightmap(f.read(), p, 0.0)

    def set_heightmap(self, text, name, fade):
        try:
            self.hm = HeightMap(text, name, fade)
        except Exception as e:
            self.msg(f'Heightmap no válido: {e}'); return
        hm = self.hm
        self.hm_lbl.setText(f'{os.path.basename(str(name))}: {hm.nx}×{hm.ny} puntos, min {hm.zmin:+.3f} / máx {hm.zmax:+.3f} mm, '
                            f'desv. {hm.std:.3f}' + (f', fade {hm.fade:g} mm' if hm.fade else ''))
        self.msg('Heightmap cargado'); self.apply_heightmap()

    def apply_heightmap(self, *_):
        self.cfg.setValue('exag', self.exag.value())
        if self.bed_item is not None:
            self.view.removeItem(self.bed_item); self.bed_item = None
        hm = self.hm
        if hm and self.show_bed.isChecked():
            ex = self.exag.value(); Z = hm.Zf.T
            mx = max(abs(hm.zmin), abs(hm.zmax), 1e-6); t = np.clip(Z / mx, -1, 1); neg = t < 0
            col = np.empty(Z.shape + (4,), np.float32)
            col[..., 0] = np.where(neg, 1 + t * 0.8, 1.0)
            col[..., 1] = np.where(neg, 1 + t * 0.55, 1 - t * 0.7)
            col[..., 2] = np.where(neg, 1.0, 1 - t * 0.8)
            col[..., 3] = 0.78
            col[~np.isfinite(hm.Z.T)] = (0.4, 0.4, 0.4, 0.5)
            self.bed_item = gl.GLSurfacePlotItem(x=hm.xs, y=hm.ys, z=(Z * ex).astype(np.float32), colors=col.reshape(-1, 4),
                                                 showGrid=True, lineColor=(0, 0, 0, 0.35), glOptions='translucent', smooth=False)
            self.view.addItem(self.bed_item)
        self.build_verts(); self.redraw()

    # ------------------------------------------------------------ Conexión Modix
    def toggle_connect(self):
        if self.poller:
            self.poller.stop(); self.poller = None; self.duet = None
            self.b_con.setText('Conectar'); self.msg('Desconectado'); self.push_remote(); return
        if not self.ip.text().strip(): self.msg('Escriba la IP de la Modix'); return
        self.cfg.setValue('ip', self.ip.text().strip())
        self.duet = Duet(self.ip.text(), self.pw.text())
        self.poller = Poller(self.duet)
        self.poller.data.connect(self.on_poll); self.poller.failed.connect(self.on_fail)
        self.poller.start(); self.b_con.setText('Desconectar'); self.msg('Conectando…')

    def on_fail(self, err):
        self.msg(f'Sin respuesta de la Modix: {err}')
        if self.prev_st in ACTIVE and not self.conn_lost:
            self.conn_lost = True
            self.log_event('CONEXIÓN PERDIDA', f'Sin respuesta durante la impresión: {err}', self.snap_active)
        self.push_remote()

    def real_xyz(self):
        axes = ((self.live.get('move') or {}).get('axes')) or []
        d = {a.get('letter'): a for a in axes if a}
        if not all(k in d for k in 'XYZ'): return None
        try: return tuple(float(d[k].get('userPosition')) for k in 'XYZ')
        except (TypeError, ValueError): return None

    def machine_xyz(self):
        axes = ((self.live.get('move') or {}).get('axes')) or []
        d = {a.get('letter'): a for a in axes if a}
        try: return tuple(float(d[k].get('machinePosition')) for k in 'XYZ')
        except (KeyError, TypeError, ValueError): return None

    def tool_text(self):
        cur = (self.live.get('state') or {}).get('currentTool', -1)
        if cur is None or cur < 0: return 'ninguna', None
        name = next((t.get('name') for t in self.tools if t and t.get('number') == cur), '') or ''
        return f'T{cur}' + (f' ({name})' if name else ''), cur

    def temps_text(self):
        heat = self.live.get('heat') or {}; hs = heat.get('heaters') or []
        out = []

        def h(i):
            return hs[i] if isinstance(i, int) and 0 <= i < len(hs) and hs[i] else None
        for t in self.tools:
            if not t: continue
            for i in t.get('heaters') or []:
                x = h(i)
                if x: out.append(f"T{t.get('number')} {x.get('current', 0):.1f}/{x.get('active', 0):.0f}°C")
        for i in heat.get('bedHeaters') or []:
            x = h(i)
            if x: out.append(f"Cama {x.get('current', 0):.1f}/{x.get('active', 0):.0f}°C")
        for i in heat.get('chamberHeaters') or []:
            x = h(i)
            if x: out.append(f"Cámara {x.get('current', 0):.1f}/{x.get('active', 0):.0f}°C")
        return '   '.join(out)

    def job_file(self):
        f = self.job.get('file') or {}
        return f.get('fileName'), f.get('size')

    def check_match(self):
        """¿El GCODE abierto es el mismo que imprime la Modix?"""
        name, size = self.job_file()
        g = self.g
        self.file_match = bool(g and name and os.path.basename(str(name)).lower() == os.path.basename(g.path).lower()
                               and size is not None and int(size) == g.size)
        return self.file_match

    def on_poll(self, d):
        self.live = d.get('live') or {}
        job = dict(d.get('job') or {}); job.update({k: v for k, v in (self.live.get('job') or {}).items() if v is not None or k not in job})
        self.job = job; self.tools = d.get('tools') or self.tools; self.comp = d.get('comp') or self.comp
        if self.conn_lost:
            self.conn_lost = False
        self.fil_mon = d.get('fil')  # solo se consulta en pausa
        if d.get('reply'):
            self.replies = [r for r in self.replies if time.time() - r[0] < 60] + [(time.time(), d['reply'])]
        self.on_poll_state(d.get('reply'))

    def on_poll_state(self, reply=None):
        st = (self.live.get('state') or {}).get('status', '?')
        name, size = self.job_file()
        pos = self.job.get('filePosition')
        self.check_match()
        g = self.g
        # posición en el archivo -> línea, segmento, capa
        if g and self.file_match and pos is not None and st in ACTIVE:
            self.line_live = g.line_at(int(pos)); self.k_live = g.k_at_line(self.line_live)
            if self.mode.currentIndex() == 0:
                self.slider.blockSignals(True); self.slider.setValue(g.layer_at_k(self.k_live)); self.slider.blockSignals(False)
        elif st not in ACTIVE or not self.file_match:
            self.line_live = self.k_live = None
        self.snap = self.make_snapshot(st, name, size, pos)
        if st in ACTIVE and pos is not None:
            self.snap_active = self.snap
            self.checkpoint()
        # panel boquilla
        tool, _ = self.tool_text(); xyz = self.real_xyz(); mxyz = self.machine_xyz()
        frac = (float(pos) / float(size) * 100) if pos is not None and size else None
        warn = ''
        if name and g and not self.file_match and st in ACTIVE:
            warn = '<br><span style="color:#f5a623">⚠ El GCODE abierto no coincide con el que imprime la Modix. Use «Bajar GCODE del trabajo».</span>'
        fx = getattr(self, 'file_xyz', None)
        self.noz.setText(
            f'<b>Estado:</b> {ST_ES.get(st, st)}' + (f' &nbsp; {frac:.1f} %' if frac is not None else '') +
            f' &nbsp; <b>Archivo:</b> {os.path.basename(str(name)) if name else "-"}<br>'
            f'<b>Herramienta:</b> <span style="color:#ffb347;font-size:16px">{tool}</span><br>'
            + (f'<span style="font-size:20px">X <b>{xyz[0]:9.3f}</b> &nbsp;Y <b>{xyz[1]:9.3f}</b> &nbsp;Z <b>{xyz[2]:8.3f}</b></span>' if xyz else 'X - Y - Z -')
            + (f'<br><span style="color:#8a94a3">Máquina: X {mxyz[0]:.3f} Y {mxyz[1]:.3f} Z {mxyz[2]:.3f}</span>' if mxyz else '')
            + (f'<span style="color:#66ff88"> &nbsp;| Archivo (línea actual): X {fx[0]:.3f} Y {fx[1]:.3f} Z {fx[2]:.3f}</span>' if fx is not None and self.line_live is not None else '')
            + f'<br>{self.temps_text()}{warn}')
        self.msg(f'Conectado — {ST_ES.get(st, st)}' + (f' | byte {pos}' if pos is not None else ''))
        self.detect_events(st, reply)
        self.prev_st = st
        self.redraw(); self.push_remote()

    def make_snapshot(self, st, name, size, pos):
        g = self.g; tool, tnum = self.tool_text(); xyz = self.real_xyz()
        s = dict(fecha=now_iso(), estado=st, archivo=os.path.basename(str(name)) if name else None, archivo_sd=name,
                 archivo_local=self.path if self.file_match else None, byte=int(pos) if pos is not None else None,
                 linea=None, texto=None, capa=None, z_capa=None, herramienta=tnum if tnum is not None else '-',
                 x=round(xyz[0], 3) if xyz else None, y=round(xyz[1], 3) if xyz else None, z=round(xyz[2], 3) if xyz else None,
                 temperaturas=self.temps_text(), progreso=round(pos / size * 100, 2) if pos is not None and size else None)
        if g and self.file_match and pos is not None:
            idx = g.line_at(int(pos)); L = g.layer_at_line(idx)
            s.update(linea=idx + 1, texto=g.text[idx].strip(), capa=L + 1 if g.N else None,
                     z_capa=round(float(g.layer_z[L]), 3) if g.N else None)
        return s

    def checkpoint(self):
        s = self.snap
        if not s or s.get('byte') == self.last_ck: return
        self.last_ck = s.get('byte')
        try: write_atomic(CHECKPOINT, json.dumps(s, ensure_ascii=False, indent=1))
        except OSError: pass

    # ------------------------------------------------------------ Eventos
    def detect_events(self, st, reply):
        prev = self.prev_st
        if st != prev and st == 'paused':
            # se decide en los próximos segundos si la pausa fue por falta de filamento
            self.pause_eval = dict(t=time.time(), snap=self.snap, al_conectar=prev is None)
        pe = self.pause_eval
        if pe:
            fe = self.filament_evidence(pe['t'], pe['snap'])
            if st != 'paused' or fe or time.time() - pe['t'] >= 3.0:
                self.pause_eval = None
                if fe and not pe['al_conectar']:
                    self.on_filament_error(fe, pe['snap'])
                else:
                    self.log_event('PAUSA', 'Impresión pausada' + (' (ya estaba pausada al conectar)' if pe['al_conectar'] else '')
                                   + (f' por falta de filamento en {fe["herramienta_txt"]}' if fe else ''), pe['snap'], True)
        if st != prev:
            if st == 'paused':
                pass
            elif st == 'halted':
                self.log_event('ERROR', 'Máquina detenida (paro de emergencia o fallo crítico)', self.snap_active, True)
            elif st == 'cancelling' and not self.cancel_logged:
                self.cancel_logged = True; self.log_event('CANCELADA', self.cancel_detail(), self.snap_active, True)
            elif st in PRINTING and prev in ('paused', 'pausing'):
                if self.auto_resuming:
                    self.auto_resuming = False
                    self.log_event('REANUDACIÓN AUTOMÁTICA', 'Reanudada automáticamente tras falta de filamento (M24)', self.snap)
                elif self.fil.get('cancelada'):   # la cancelación automática falló y el operador reanudó a mano
                    self.fil.update(herramienta=None, seguidos=0, cancelada=False, lineas=[]); self._save_fil()
                    self.log_event('REANUDADA', 'Reanudada por el operador (contador de errores de filamento reiniciado)', self.snap)
                else:
                    self.log_event('REANUDADA', 'Impresión reanudada', self.snap)
            elif st in PRINTING and prev in (None, 'idle', 'busy', 'off', 'halted', 'starting'):
                self.cancel_logged = False
                if prev is not None or self.fil.get('archivo') != (self.snap or {}).get('archivo'):
                    self.fil = {'archivo': (self.snap or {}).get('archivo')}; self._save_fil()   # nueva impresión
                self.log_event('INICIO', 'Inicio de impresión' if prev is not None else 'Impresión en curso al conectar', self.snap)
            elif st in ('idle', 'off') and prev in ACTIVE:
                last = self.snap_active or {}
                if self.job.get('lastFileCancelled'):
                    if not self.cancel_logged: self.log_event('CANCELADA', self.cancel_detail(), last, True)
                elif self.job.get('lastFileAborted'):
                    self.log_event('ERROR', 'Impresión abortada por el firmware', last, True)
                elif not self.cancel_logged:
                    if (last.get('progreso') or 0) >= 99.5:
                        self.log_event('FINALIZADA', 'Impresión terminada', last)
                    else:
                        self.log_event('INTERRUMPIDA', 'Terminó antes del final del archivo (posible corte de energía, reinicio o cancelación)', last, True)
                self.cancel_logged = False
        # fallos de calentadores
        hs = (self.live.get('heat') or {}).get('heaters') or []
        for i, h in enumerate(hs):
            if h and h.get('state') == 'fault' and i not in self.faulted:
                self.faulted.add(i); self.log_event('ERROR', f'Fallo del calentador {i}', self.snap if st in ACTIVE else self.snap_active, True)
            elif h and h.get('state') != 'fault':
                self.faulted.discard(i)
        if reply and re.search(r'\berror\b', reply, re.I) and not FIL_MSG.search(reply):
            self.log_event('ERROR', reply[:300], self.snap if st in ACTIVE else self.snap_active)

    # ------------------------------------------------------------ Falta de filamento
    def _load_fil(self):
        try:
            with open(FIL_FILE, encoding='utf-8') as f: return json.load(f)
        except (OSError, ValueError):
            return {}

    def _save_fil(self):
        try: write_atomic(FIL_FILE, json.dumps(self.fil, ensure_ascii=False, indent=1))
        except OSError: pass
        self.update_fil_label()

    def update_fil_label(self):
        f = self.fil
        if f.get('seguidos'):
            self.fil_lbl.setText(f'Impresión actual ({f.get("archivo")}): {f["seguidos"]} error(es) de filamento seguidos en '
                                 f'{f.get("herramienta_txt", "?")}' + (' — IMPRESIÓN CANCELADA' if f.get('cancelada') else ''))
        else:
            self.fil_lbl.setText('')

    def tool_of_extruder(self, ext):
        for t in self.tools:
            if t and ext is not None and ext in (t.get('extruders') or []):
                return t.get('number')
        return None

    def filament_evidence(self, t0, snap=None):
        """¿La pausa fue por falta de filamento? Usa los sensores (M591) y los mensajes del firmware."""
        ext, why = None, None
        bad = [i for i, m in enumerate(self.fil_mon or []) if m and m.get('status') in FIL_BAD]
        if bad:
            # si varios sensores marcan falta, se prefiere el de la boquilla que estaba imprimiendo
            cur = (snap or self.snap or {}).get('herramienta')
            mine = [i for i in bad if self.tool_of_extruder(i) == cur]
            ext = (mine or bad)[0]
            why = f'sensor {ext}: {FIL_BAD[self.fil_mon[ext]["status"]]}'
        if why is None:
            for t, txt in self.replies:
                if t >= t0 - 20 and FIL_MSG.search(txt):
                    mm = EXT_MSG.search(txt); ext = int(mm.group(1)) if mm else None
                    why = txt.strip().splitlines()[0][:150]; break
        if why is None:
            return None
        tool = self.tool_of_extruder(ext)
        if tool is None:
            h = (snap or self.snap or {}).get('herramienta')
            tool = h if isinstance(h, int) else (ext if ext is not None else None)
        name = next((t.get('name') for t in self.tools if t and t.get('number') == tool), '') if tool is not None else ''
        txt = (f'T{tool}' + (f' ({name})' if name else '')) if tool is not None else 'boquilla desconocida'
        return dict(extrusor=ext, herramienta=tool, herramienta_txt=txt, motivo=why)

    def on_filament_error(self, fe, snap):
        snap = snap or self.snap or {}
        f = self.fil
        if f.get('archivo') != snap.get('archivo'):
            f.clear(); f['archivo'] = snap.get('archivo')
        key = fe['herramienta'] if fe['herramienta'] is not None else fe['herramienta_txt']
        if f.get('herramienta') == key and f.get('seguidos'):
            f['seguidos'] += 1
        else:  # primer error, o el anterior fue en otra boquilla: la racha empieza de nuevo
            f.update(herramienta=key, seguidos=1, lineas=[])
        f['herramienta_txt'] = fe['herramienta_txt']
        f['lineas'].append(snap.get('linea'))
        f.setdefault('historial', []).append(dict(fecha=now_iso(), herramienta=fe['herramienta_txt'], linea=snap.get('linea'),
                                                  byte=snap.get('byte'), capa=snap.get('capa'), motivo=fe['motivo']))
        self.replies = []  # mensajes ya usados como evidencia
        n, limit = f['seguidos'], self.fil_limit.value()
        base = f'Falta de filamento en {fe["herramienta_txt"]} ({fe["motivo"]}). Error {n} seguido en esta boquilla.'
        if not self.auto_fil.isChecked():
            self._save_fil()
            self.log_event('FALTA DE FILAMENTO', base + ' Reanudación automática desactivada: queda en pausa.', snap, True)
        elif n < limit:
            delay = self.fil_delay.value(); self._save_fil()
            self.log_event('FALTA DE FILAMENTO', base + f' Se reanudará automáticamente en {delay} s.', snap, True)
            C.QTimer.singleShot(delay * 1000, lambda a=snap.get('archivo'), k=n: self.auto_resume(a, k))
        else:
            f['cancelada'] = True; self._save_fil()
            lines = ', '.join(str(x) for x in f['lineas'] if x)
            resumen = (f'{n} errores de filamento seguidos en {fe["herramienta_txt"]}' + (f' en las líneas {lines}' if lines else ''))
            # primero se registra la línea exacta y se copia resurrect.g; después se envía M0 para cancelar
            self.log_event('CANCELADA POR FILAMENTO',
                           f'{base} Se CANCELA la impresión (M0). Resumen: {resumen}. Para retomarla: cargue filamento y use '
                           '«Generar GCODE de reanudación» con este evento, o M916.', snap, True,
                           after=lambda a=snap.get('archivo'), r=resumen: self.auto_cancel(a, r))

    def auto_resume(self, archivo, n):
        st = (self.live.get('state') or {}).get('status')
        if not self.duet or not self.auto_fil.isChecked() or st != 'paused' or (self.snap or {}).get('archivo') != archivo \
                or self.fil.get('cancelada') or self.fil.get('seguidos') != n:
            self.msg('Reanudación automática omitida: el estado de la impresión cambió'); return
        self.auto_resuming = True; duet = self.duet
        self.msg('Reanudando automáticamente (M24)…')

        def done(r, e):
            if e:
                self.auto_resuming = False
                self.log_event('ERROR', f'No se pudo reanudar automáticamente: {e}', self.snap)
        self.run_bg(lambda: duet.gcode('M24'), done)

    def auto_cancel(self, archivo, resumen):
        """Cancela la impresión pausada (M0: ejecuta cancel.g o stop.g y apaga calentadores)."""
        st = (self.live.get('state') or {}).get('status')
        if not self.duet or st not in ('paused', 'pausing') or (self.snap or {}).get('archivo') != archivo:
            self.log_event('ERROR', f'No se envió la cancelación automática: el estado de la Modix cambió ({ST_ES.get(st, st)}).', self.snap)
            return
        self.auto_cancelling = resumen; duet = self.duet
        self.msg('Cancelando la impresión por falta de filamento (M0)…')

        def done(r, e):
            if e:
                self.auto_cancelling = None
                self.log_event('ERROR', f'No se pudo cancelar automáticamente ({e}). La impresión sigue EN PAUSA.', self.snap)
        self.run_bg(lambda: duet.gcode('M0'), done)

    def cancel_detail(self):
        if self.auto_cancelling:
            txt = f'Cancelada automáticamente por la app (M0): {self.auto_cancelling}'
            self.auto_cancelling = None
            return txt
        return 'Impresión cancelada'

    def log_event(self, kind, detail, snap=None, resurrect=False, after=None):
        ev = dict(snap or self.snap or {})
        ev.update(evento=kind, detalle=detail, fecha=now_iso())
        g = self.g
        if g and ev.get('linea'):
            i = ev['linea'] - 1
            ev['contexto'] = [f'{j + 1}: {g.text[j]}' for j in range(max(0, i - 5), min(len(g.text), i + 6))]
        if resurrect and self.duet and kind != 'CONEXIÓN PERDIDA':
            duet = self.duet
            def fin(res, err):
                self._finish_event(res or ev)
                if after: after()
            self.run_bg(lambda: self._resurrect(duet, ev), fin)
        else:
            self._finish_event(ev)
            if after: after()

    def _resurrect(self, duet, ev):
        """Copia resurrect.g (lo escribe RRF al pausar o ante corte de energía) y extrae el byte exacto (M26 S)."""
        time.sleep(1.5)  # dar tiempo a que el firmware lo escriba
        txt = duet.download('0:/sys/resurrect.g', 15).decode('utf8', 'ignore')
        ev = dict(ev)
        fn = re.search(r'M23\s+"?([^"\r\n]+)"?', txt); ps = re.search(r'M26\s+S(\d+)', txt)
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        path = os.path.join(LOG_DIR, f'resurrect_{stamp}.g')
        with open(path, 'w', encoding='utf8') as f: f.write(txt)
        ev['resurrect_archivo'] = path
        if fn and ps and ev.get('archivo') and os.path.basename(fn.group(1).strip()).lower() == str(ev['archivo']).lower():
            b = int(ps.group(1)); ev['resurrect_byte'] = b
            # válido solo si corresponde a esta interrupción: igual o poco después de la última posición conocida
            ok = ev.get('byte') is None or -4096 <= b - int(ev['byte']) < 262_144
            ev['resurrect_valido'] = ok
            g = self.g
            if g and ev.get('archivo_local') and os.path.basename(g.path).lower() == str(ev['archivo']).lower():
                ev['resurrect_linea'] = g.line_at(b) + 1
            if not ok: ev['detalle'] += ' | resurrect.g parece de una pausa anterior'
        return ev

    def _finish_event(self, ev):
        self.events.append(ev)
        try:
            with open(EVENTS_JSONL, 'a', encoding='utf-8') as f:
                f.write(json.dumps(ev, ensure_ascii=False, default=str) + '\n')
            new = not os.path.exists(EVENTS_CSV)
            with open(EVENTS_CSV, 'a', encoding='utf-8-sig' if new else 'utf-8', newline='') as f:
                w = csv.DictWriter(f, CSV_COLS, delimiter=';', extrasaction='ignore')
                if new: w.writeheader()
                w.writerow({k: ev.get(k, '') for k in CSV_COLS})
        except OSError as e:
            self.msg(f'No se pudo escribir el registro: {e}')
        self.add_event_row(ev, len(self.events) - 1)
        kind = ev.get('evento')
        if kind not in ('INICIO', 'REANUDADA'):
            col = EV_COLOR.get(kind, '#4aa3ff')
            ln = ev.get('resurrect_linea') or ev.get('linea')
            self.banner.setText(f'<b>{kind}</b> — {ev.get("fecha")} — {ev.get("detalle", "")}'
                                + (f' — <b>línea {ln}</b>' if ln else (f' — byte {ev.get("byte")}' if ev.get('byte') is not None else ''))
                                + (f', capa {ev.get("capa")}' if ev.get('capa') else '') + '  (clic para ocultar)')
            self.banner.setStyleSheet(f'background:{col};color:#111;padding:6px;border-radius:4px;font-size:13px')
            self.banner.show()
            if kind in ('ERROR', 'CANCELADA', 'INTERRUMPIDA', 'PAUSA', 'CONEXIÓN PERDIDA'):
                W.QApplication.beep(); W.QApplication.alert(self)
        self.push_remote()

    def add_event_row(self, ev, index):
        t = self.ev_table; r = 0; t.insertRow(r)
        ln = ev.get('linea'); rl = ev.get('resurrect_linea')
        line_txt = f'{ln}' if ln else '-'
        if rl and rl != ln: line_txt += f' (resurrect: {rl})'
        xyz = ' / '.join('-' if ev.get(k) is None else f'{ev.get(k)}' for k in 'xyz')
        vals = [ev.get('fecha'), ev.get('evento'), line_txt, ev.get('byte'), ev.get('capa'), ev.get('z_capa'),
                ev.get('herramienta'), xyz, ev.get('archivo'), ev.get('detalle')]
        for c, v in enumerate(vals):
            it = W.QTableWidgetItem('' if v is None else str(v))
            if c == 1: it.setForeground(G.QColor(EV_COLOR.get(ev.get('evento'), '#ffffff'))); it.setFont(G.QFont('', -1, G.QFont.Bold))
            if c == 2 and ev.get('texto'): it.setToolTip(ev['texto'])
            t.setItem(r, c, it)
        t.item(r, 0).setData(C.Qt.UserRole, index)
        t.resizeColumnsToContents()

    def _load_events(self):
        if not os.path.exists(EVENTS_JSONL): return
        try:
            with open(EVENTS_JSONL, encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try: self.events.append(json.loads(line))
                        except ValueError: pass
        except OSError:
            return
        self.events = self.events[-500:]
        for i, ev in enumerate(self.events): self.add_event_row(ev, i)

    def selected_event(self):
        r = self.ev_table.currentRow()
        if r < 0: return None
        i = self.ev_table.item(r, 0).data(C.Qt.UserRole)
        return self.events[i] if isinstance(i, int) and 0 <= i < len(self.events) else None

    def event_line(self, ev):
        """Línea (0-based) del evento en el GCODE cargado; prefiere el byte exacto de resurrect.g."""
        g = self.g
        if not g or not ev: return None
        if ev.get('archivo') and os.path.basename(g.path).lower() != str(ev['archivo']).lower():
            return None
        b = ev.get('resurrect_byte') if ev.get('resurrect_valido', True) and ev.get('resurrect_byte') is not None else ev.get('byte')
        if b is not None: return g.line_at(int(b))
        return ev['linea'] - 1 if ev.get('linea') else None

    def ensure_event_file(self, ev):
        """Carga el GCODE del evento si el abierto es otro."""
        g = self.g
        if g and (not ev.get('archivo') or os.path.basename(g.path).lower() == str(ev['archivo']).lower()):
            return True
        p = ev.get('archivo_local')
        if p and os.path.exists(p):
            if W.QMessageBox.question(self, 'GCODE', f'El evento corresponde a «{ev.get("archivo")}».\n¿Cargar {p}?') == W.QMessageBox.Yes:
                self.load(p); self.msg('Archivo cargado: vuelva a pulsar el botón cuando termine de cargar.')
            return False
        W.QMessageBox.information(self, 'GCODE', f'Abra el GCODE «{ev.get("archivo")}» (o use «Bajar GCODE del trabajo») e intente de nuevo.')
        return False

    def goto_event(self, *_):
        ev = self.selected_event()
        if not ev: self.msg('Seleccione un evento'); return
        if not self.ensure_event_file(ev): return
        idx = self.event_line(ev)
        if idx is None: self.msg('El evento no tiene línea/byte registrado'); return
        self.goto_line(idx)

    def make_resume(self):
        ev = self.selected_event()
        if ev is None:
            if self.line_live is None: self.msg('Seleccione un evento de la tabla'); return
            ev = dict(self.snap or {}, evento='ACTUAL')
        if not self.ensure_event_file(ev): return
        idx = self.event_line(ev) if ev.get('evento') != 'ACTUAL' else self.line_live
        if idx is None: self.msg('El evento no tiene línea registrada'); return
        g = self.g
        W.QApplication.setOverrideCursor(C.Qt.WaitCursor)
        try: st = scan_state(g.text, idx)
        finally: W.QApplication.restoreOverrideCursor()
        dlg = ResumeDialog(self, g, idx, st, ev)
        if dlg.exec_() != W.QDialog.Accepted: return
        opt = dlg.options(); start = dlg.line.value() - 1
        if start != idx:
            st2 = scan_state(g.text, start); st2['temps'] = st['temps']; st = st2
        base, ext = os.path.splitext(os.path.basename(g.path))
        default = os.path.join(os.path.dirname(g.path), f'{base}_reanudar_L{start + 1}{ext or ".gcode"}')
        p, _ = W.QFileDialog.getSaveFileName(self, 'Guardar GCODE de reanudación', default, 'GCODE (*.gcode *.g *.gco)')
        if not p: return
        info = f'Evento: {ev.get("evento")} {ev.get("fecha", "")}, capa {ev.get("capa")}, byte {ev.get("byte")}'
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(build_resume(g.text, start, st, opt, os.path.basename(g.path), info))
        self.msg(f'Guardado {p}')
        if self.duet and W.QMessageBox.question(self, 'Reanudar', f'Archivo guardado:\n{p}\n\n¿Subirlo a la Modix e iniciar la impresión ahora?') == W.QMessageBox.Yes:
            self.upload(p, ask=False)

    def resume_m916(self):
        if not self.duet: self.msg('Conéctese primero a la Modix'); return
        if W.QMessageBox.question(self, 'M916', 'Esto reanuda la última impresión interrumpida usando /sys/resurrect.g del firmware '
                                  '(calienta, posiciona y continúa desde el byte guardado).\n\n¿Enviar M916 a la Modix?') != W.QMessageBox.Yes:
            return
        self.run_bg(lambda: self.duet.gcode('M916'), lambda r, e: self.msg(f'Error M916: {e}' if e else 'M916 enviado'))

    def open_logs(self):
        os.makedirs(LOG_DIR, exist_ok=True)
        G.QDesktopServices.openUrl(C.QUrl.fromLocalFile(LOG_DIR))

    # ------------------------------------------------------------ subir e imprimir
    def upload(self, path, ask=True):
        if not path or not self.duet:
            self.msg('Abra un GCODE y conéctese a la Modix primero'); return
        name = os.path.basename(path)
        if ask and W.QMessageBox.question(self, 'Imprimir', f'¿Subir e iniciar «{name}»?') != W.QMessageBox.Yes: return
        duet = self.duet; self.msg(f'Subiendo {name}…')

        def work():
            duet.upload(f'0:/gcodes/{name}', path)
            duet.gcode(f'M32 "0:/gcodes/{name}"')
        self.run_bg(work, lambda r, e: self.msg(f'Error al subir: {e}' if e else f'Impresión iniciada: {name}'))

    # ------------------------------------------------------------ Cámara
    def fill_cams(self):
        cur = self.cam_sel.currentText(); self.cam_sel.clear()
        for i, n in list_cams(): self.cam_sel.addItem(n, i)
        if cur: self.cam_sel.setCurrentText(cur)

    def start_cam(self):
        if self.cap: self.t_cam.stop(); self.cap.release()
        i = self.cam_sel.currentIndex()
        if i >= 0 and self.cam_sel.itemText(i) == self.cam_sel.currentText():
            src = self.cam_sel.itemData(i)
        else:
            s = self.cam_sel.currentText().strip(); src = int(s) if s.isdigit() else s
        self.cfg.setValue('cam', self.cam_sel.currentText())
        self.cap = cv2.VideoCapture(src, cv2.CAP_DSHOW) if isinstance(src, int) else cv2.VideoCapture(src)
        if self.cap.isOpened(): self.t_cam.start()
        else: self.video.setText('No se pudo abrir la cámara')

    def frame(self):
        ok, f = self.cap.read()
        if not ok: return
        now = time.time()
        if self.server and now - self.shared.cam_seen < 10 and now - self._cam_enc_t > 0.12:
            self._cam_enc_t = now
            h0, w0 = f.shape[:2]; sc = min(1.0, 960 / w0)
            small = cv2.resize(f, (int(w0 * sc), int(h0 * sc))) if sc < 1 else f
            ok2, jpg = cv2.imencode('.jpg', small, [cv2.IMWRITE_JPEG_QUALITY, 70])
            if ok2: self.shared.put_cam(jpg.tobytes())
        rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB); h, w, _ = rgb.shape
        pm = G.QPixmap.fromImage(G.QImage(rgb.data, w, h, 3 * w, G.QImage.Format_RGB888))
        self.video.setPixmap(pm.scaled(self.video.size(), C.Qt.KeepAspectRatio, C.Qt.SmoothTransformation))

    # ------------------------------------------------------------ Remoto
    def grab_view(self, force=False):
        sh = self.shared
        if not force and (not self.server or time.time() - sh.view_seen > 20): return
        try:
            img = self.view.grabFramebuffer()
            if img.width() > 1100: img = img.scaledToWidth(1100, C.Qt.SmoothTransformation)
            buf = C.QBuffer(); buf.open(C.QIODevice.WriteOnly); img.save(buf, 'JPG', 75)
            sh.view = bytes(buf.data()); sh.view_t = time.time(); self.view_err = None
        except Exception as e:
            self.view_err = str(e)
        finally:
            sh.view_evt.set()

    def push_remote(self):
        g = self.g; s = self.snap or {}
        st = (self.live.get('state') or {}).get('status') if self.poller else None
        tool, _ = self.tool_text(); xyz = self.real_xyz()
        out = dict(estado=ST_ES.get(st, st or 'Sin conexión con la Modix'), hora=datetime.now().strftime('%H:%M:%S'),
                   color={'processing': '#2f7d32', 'paused': '#b26a00', 'halted': '#b3261e', 'pausing': '#b26a00'}.get(st, '#333'),
                   archivo=s.get('archivo'), progreso=s.get('progreso'), herramienta=f'Herramienta: {tool}' if self.poller else '',
                   xyz=f'X {xyz[0]:.3f}  Y {xyz[1]:.3f}  Z {xyz[2]:.3f}' if xyz else '', temps=self.temps_text() if self.poller else '')
        idx = self.line_live if self.line_live is not None else self._code_idx
        if g and idx is not None:
            L = g.layer_at_line(idx) if g.N else 0
            out.update(capa=L + 1, capas=g.nl, z_capa=f'{g.layer_z[L]:.2f}' if g.N else '-', linea=idx + 1, lineas=len(g.text),
                       capa_color=hexcol(layer_rgb(max(g.nl, 1))[L]) if g.nl else '#888',
                       codigo=[[i + 1, g.text[i][:120], i == idx] for i in range(max(0, idx - 6), min(len(g.text), idx + 7))])
        out['eventos'] = [dict({k: e.get(k) for k in ('fecha', 'evento', 'linea', 'capa', 'herramienta', 'x', 'y', 'z', 'detalle')},
                               color=EV_COLOR.get(e.get('evento'))) for e in reversed(self.events[-20:])]
        self.shared.status = out

    def toggle_server(self):
        if self.server:
            self.stop_tunnel(); self.shared.running = False
            with self.shared.cond: self.shared.cond.notify_all()
            self.server.shutdown(); self.server.server_close(); self.server = None
            self.b_srv.setText('Iniciar servidor web'); self.srv_lbl.setText('Detenido'); return
        port = self.port.value(); user = self.web_user.text().strip() or 'modix'; pw = self.web_pw.text()
        self.cfg.setValue('port', port); self.cfg.setValue('web_user', user)
        self.shared.running = True
        try:
            self.server = ThreadingHTTPServer(('0.0.0.0', port), make_handler(self.shared, user, pw))
        except OSError as e:
            self.msg(f'No se pudo abrir el puerto {port}: {e}'); return
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        url = f'http://{lan_ip()}:{port}'
        self.srv_lbl.setText(f'<a href="{url}">{url}</a>' + ('' if pw else '  <span style="color:#f5a623">(sin contraseña: solo red local)</span>'))
        self.b_srv.setText('Detener servidor web'); self.push_remote()

    def toggle_tunnel(self):
        if self.tunnel: self.stop_tunnel(); return
        if not self.server: self.msg('Inicie primero el servidor web'); return
        if not self.web_pw.text():
            W.QMessageBox.warning(self, 'Contraseña', 'Para publicar por Internet defina una contraseña y reinicie el servidor web.'); return
        exe = shutil.which('cloudflared') or next((p for p in (os.path.join(APP_DIR, 'cloudflared.exe'),
                                                   r'C:\Program Files (x86)\cloudflared\cloudflared.exe',
                                                   r'C:\Program Files\cloudflared\cloudflared.exe') if os.path.exists(p)), None)
        if not exe:
            W.QMessageBox.information(self, 'cloudflared', 'No se encontró cloudflared.\n\nInstálelo con:\n  winget install Cloudflare.cloudflared\n'
                                      f'o copie cloudflared.exe en {APP_DIR}\n\nAlternativa privada: Tailscale (tailscale.com).'); return
        self.tunnel_url = ''
        self.tunnel = C.QProcess(self); self.tunnel.setProcessChannelMode(C.QProcess.MergedChannels)
        self.tunnel.readyRead.connect(self._tunnel_out)
        self.tunnel.finished.connect(lambda *_: self.tun_lbl.setText('Túnel cerrado') if self.tunnel else None)
        self.tunnel.start(exe, ['tunnel', '--no-autoupdate', '--url', f'http://127.0.0.1:{self.server.server_address[1]}'])
        self.tun_lbl.setText('Abriendo túnel…'); self.b_tun.setText('Cerrar acceso por Internet')

    def _tunnel_out(self):
        out = bytes(self.tunnel.readAll()).decode('utf8', 'ignore')
        m = re.search(r'https://[-a-z0-9]+\.trycloudflare\.com', out)
        if m and not self.tunnel_url:
            self.tunnel_url = m.group(0)
            self.tun_lbl.setText(f'<a href="{self.tunnel_url}">{self.tunnel_url}</a>')

    def stop_tunnel(self):
        if self.tunnel:
            t, self.tunnel = self.tunnel, None
            t.kill(); t.waitForFinished(2000)
        self.tunnel_url = ''; self.b_tun.setText('Abrir acceso por Internet (cloudflared)'); self.tun_lbl.setText('-')

    def closeEvent(self, e):
        if self.poller: self.poller.stop()
        if self.server: self.toggle_server()
        if self.cap: self.cap.release()
        super().closeEvent(e)


if __name__ == '__main__':
    C.QCoreApplication.setAttribute(C.Qt.AA_EnableHighDpiScaling, True)
    app = W.QApplication(sys.argv); m = Main(); m.show(); sys.exit(app.exec_())
