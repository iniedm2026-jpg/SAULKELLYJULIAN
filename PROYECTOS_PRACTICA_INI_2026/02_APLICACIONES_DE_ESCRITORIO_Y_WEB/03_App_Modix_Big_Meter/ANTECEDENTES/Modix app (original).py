"""Modix Big Meter - monitor 3D de GCODE + cámara (API HTTP de Duet/RepRapFirmware).
Instalar: pip install PyQt5 pyqtgraph PyOpenGL numpy requests opencv-python pygrabber
"""
import sys, re, bisect, os, tempfile
import numpy as np, requests, cv2
from PyQt5 import QtWidgets as W, QtCore as C, QtGui as G
import pyqtgraph.opengl as gl
from pyqtgraph import Vector

WORD = re.compile(r'([XYZEF])\s*(-?\d*\.?\d+)')
MAX_DRAW = 600000  # segmentos máximos dibujados (rendimiento)


def list_cams():
    """Cámaras de Windows con su nombre (mismo orden que usa OpenCV/DirectShow)."""
    try:
        from pygrabber.dshow_graph import FilterGraph
        return list(enumerate(FilterGraph().get_input_devices()))
    except Exception:
        return [(i, f'Cámara {i}') for i in range(4)]


def parse_gcode(path):
    """Devuelve segmentos extruidos (N,2,3), offset de bytes por segmento, línea por segmento, texto de líneas."""
    segs, offs, lns, text = [], [], [], []
    p = [0.0, 0.0, 0.0, 0.0]
    abs_xyz, abs_e, off = True, True, 0
    with open(path, 'rb') as f:
        for n, raw in enumerate(f):
            off += len(raw)
            s = raw.decode('utf8', 'ignore').rstrip()
            text.append(s)
            l = s.split(';')[0].strip().upper()
            if not l:
                continue
            c = l.split()[0]
            if c == 'G90': abs_xyz = True
            elif c == 'G91': abs_xyz = False
            elif c == 'M82': abs_e = True
            elif c == 'M83': abs_e = False
            elif c in ('G0', 'G1', 'G00', 'G01', 'G92'):
                w = {k: float(v) for k, v in WORD.findall(l)}
                if c == 'G92':
                    for i, k in enumerate('XYZE'):
                        if k in w: p[i] = w[k]
                    continue
                q = p[:]
                for i, k in enumerate('XYZ'):
                    if k in w: q[i] = w[k] if abs_xyz else p[i] + w[k]
                if 'E' in w: q[3] = w['E'] if abs_e else p[3] + w['E']
                if q[3] > p[3] and q[:3] != p[:3]:
                    segs.append((*p[:3], *q[:3])); offs.append(off); lns.append(n)
                p = q
    return np.array(segs, float).reshape(-1, 2, 3), offs, lns, text


class Main(W.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Modix Big Meter - Monitor')
        self.resize(1400, 800)
        self.segs = np.zeros((0, 2, 3)); self.offs = []; self.lns = []; self.text = []
        self.path = None; self.cap = None; self.sess = requests.Session()

        # --- barra superior
        self.ip = W.QLineEdit(); self.ip.setPlaceholderText('IP de la Modix, ej. 192.168.1.50'); self.ip.setFixedWidth(220)
        b_con = W.QPushButton('Conectar'); b_con.clicked.connect(self.connect)
        b_open = W.QPushButton('Abrir GCODE'); b_open.clicked.connect(self.open_gcode)
        b_up = W.QPushButton('Subir e imprimir'); b_up.clicked.connect(self.upload)
        b_dl = W.QPushButton('Bajar GCODE del trabajo'); b_dl.clicked.connect(self.fetch_job)
        self.follow = W.QCheckBox('Seguir impresión'); self.follow.setChecked(True)
        self.status = W.QLabel('Desconectado')
        top = W.QHBoxLayout()
        for w in (W.QLabel('IP:'), self.ip, b_con, b_open, b_dl, b_up, self.follow):
            top.addWidget(w)
        top.addWidget(self.status, 1)

        # --- 3D (izquierda)
        self.view = gl.GLViewWidget(); self.view.setBackgroundColor((20, 22, 28))
        self.item = gl.GLLinePlotItem(mode='lines', width=1.0, antialias=False); self.view.addItem(self.item)
        self.grid = gl.GLGridItem(); self.view.addItem(self.grid)
        left = W.QWidget(); lv = W.QVBoxLayout(left); lv.addWidget(self.view, 1)
        self.slider = W.QSlider(C.Qt.Horizontal); self.slider.valueChanged.connect(self.on_layer)
        self.line_lbl = W.QLabel('Línea: -'); self.line_lbl.setStyleSheet('font-family:monospace')
        lv.addWidget(self.slider); lv.addWidget(self.line_lbl)

        # --- cámara (derecha)
        self.cam_sel = W.QComboBox(); self.cam_sel.setEditable(True)
        self.fill_cams()
        self.cam_sel.setToolTip('Elige una cámara o escribe una URL (ej. http://IP:8080/cam.mjpg)')
        b_cam = W.QPushButton('Iniciar cámara'); b_cam.clicked.connect(self.start_cam)
        b_ref = W.QPushButton('↻'); b_ref.setFixedWidth(30); b_ref.clicked.connect(self.fill_cams)
        self.video = W.QLabel('Sin cámara'); self.video.setAlignment(C.Qt.AlignCenter)
        self.video.setMinimumSize(480, 360); self.video.setStyleSheet('background:#111;color:#888')
        right = W.QWidget(); rv = W.QVBoxLayout(right)
        h = W.QHBoxLayout(); h.addWidget(W.QLabel('Cámara / URL:')); h.addWidget(self.cam_sel, 1); h.addWidget(b_ref); h.addWidget(b_cam)
        rv.addLayout(h); rv.addWidget(self.video, 1)

        sp = W.QSplitter(); sp.addWidget(left); sp.addWidget(right); sp.setSizes([700, 700])
        c = W.QWidget(); v = W.QVBoxLayout(c); v.addLayout(top); v.addWidget(sp, 1)
        self.setCentralWidget(c)

        self.t_poll = C.QTimer(self, interval=2000); self.t_poll.timeout.connect(self.poll)
        self.t_cam = C.QTimer(self, interval=40); self.t_cam.timeout.connect(self.frame)

    # ---------- GCODE / 3D ----------
    def open_gcode(self):
        p, _ = W.QFileDialog.getOpenFileName(self, 'GCODE', '', 'GCODE (*.gcode *.gco *.g *.nc);;Todos (*)')
        if p: self.load(p)

    def fetch_job(self):
        """Baja de la Modix el GCODE del trabajo actual (útil en modo remoto)."""
        try:
            name = self.sess.get(self.url('rr_model'), params={'key': 'job.file.fileName'}, timeout=5).json()['result']
            if not name: self.status.setText('No hay trabajo activo'); return
            r = self.sess.get(self.url('rr_download'), params={'name': name}, timeout=120)
            p = os.path.join(tempfile.gettempdir(), os.path.basename(name))
            with open(p, 'wb') as f: f.write(r.content)
            self.load(p)
        except Exception as e:
            self.status.setText(f'Error al bajar GCODE: {e}')

    def load(self, p):
        self.path = p; self._k = -1
        self.segs, self.offs, self.lns, self.text = parse_gcode(p)
        n = len(self.segs)
        self.item.setData(pos=np.zeros((0, 3), np.float32))
        if not n:
            self.status.setText('GCODE sin movimientos de extrusión'); return
        z = np.round(self.segs[:, 0, 2], 2)
        lv = np.unique(z); self.layer_z = lv
        self.layer_of = np.maximum.accumulate(np.searchsorted(lv, z))  # capa de cada segmento
        self.layer_end = np.searchsorted(self.layer_of, np.arange(len(lv)), side='right')
        t = ((self.segs[:, :, 2] - lv[0]) / max(lv[-1] - lv[0], 1e-6)).reshape(-1)
        self.verts = self.segs.reshape(-1, 3).astype(np.float32)
        self.cols = np.stack([0.15 + 0.85 * t, 0.55 + 0.3 * (1 - t), 1.0 - 0.8 * t, np.ones_like(t)], 1).astype(np.float32)
        lo, hi = self.verts.min(0), self.verts.max(0); c = (lo + hi) / 2
        self.grid.resetTransform(); self.grid.setSize(x=float(hi[0] - lo[0]) + 20, y=float(hi[1] - lo[1]) + 20, z=0)
        self.grid.setSpacing(10, 10, 1); self.grid.translate(float(c[0]), float(c[1]), float(lo[2]))
        self.view.opts['center'] = Vector(float(c[0]), float(c[1]), float(c[2]))
        self.view.setCameraPosition(distance=float(max(hi - lo)) * 2, elevation=30, azimuth=-60)
        self.slider.blockSignals(True); self.slider.setRange(0, len(lv) - 1); self.slider.setValue(len(lv) - 1); self.slider.blockSignals(False)
        self.status.setText(f'{os.path.basename(p)}: {n} segmentos, {len(lv)} capas')
        self.draw_to(n)

    def draw_to(self, k):
        k = int(k)
        if k <= 0 or not len(self.segs):
            self.item.setData(pos=np.zeros((0, 3), np.float32)); return
        step = max(1, k // MAX_DRAW)
        v = self.verts.reshape(-1, 2, 3)[:k:step].reshape(-1, 3)
        c = self.cols.reshape(-1, 2, 4)[:k:step].reshape(-1, 4)
        self.item.setData(pos=v, color=c)
        ln = self.lns[k - 1]; L = int(self.layer_of[k - 1])
        self.line_lbl.setText(f'Capa {L + 1}/{len(self.layer_z)} (Z={self.layer_z[L]:.2f}) | Línea {ln + 1}/{len(self.text)}: {self.text[ln][:80]}')

    def on_layer(self, L):
        if len(self.segs): self.draw_to(self.layer_end[L])

    # ---------- Modix (Duet HTTP) ----------
    def url(self, path): return f'http://{self.ip.text().strip()}/{path}'

    def connect(self):
        try:
            r = self.sess.get(self.url('rr_connect'), params={'password': ''}, timeout=4).json()
            ok = r.get('err', 1) == 0
            self.status.setText('Conectado' if ok else f'Error de conexión: {r}')
            if ok: self.t_poll.start()
        except Exception as e:
            self.status.setText(f'No se pudo conectar: {e}')

    def poll(self):
        try:
            g = lambda k: self.sess.get(self.url('rr_model'), params={'key': k, 'flags': 'd2'}, timeout=1.5).json()['result']
            st = g('state').get('status', '?'); job = g('job')
            pos = job.get('filePosition') or 0
            self.status.setText(f'Estado: {st} | Posición archivo: {pos} B')
            if self.follow.isChecked() and self.offs and st in ('processing', 'busy', 'pausing', 'paused'):
                k = bisect.bisect_right(self.offs, pos)
                if k != getattr(self, '_k', -1):
                    self._k = k
                    self.slider.blockSignals(True); self.slider.setValue(int(self.layer_of[k - 1]) if k else 0); self.slider.blockSignals(False)
                    self.draw_to(k)
        except Exception as e:
            self.status.setText(f'Sin respuesta: {e}')

    def upload(self):
        if not self.path or not self.ip.text():
            self.status.setText('Abre un GCODE y escribe la IP primero'); return
        name = os.path.basename(self.path)
        if W.QMessageBox.question(self, 'Imprimir', f'¿Subir e iniciar "{name}"?') != W.QMessageBox.Yes: return
        try:
            with open(self.path, 'rb') as f:
                self.sess.post(self.url('rr_upload'), params={'name': f'0:/gcodes/{name}'}, data=f, timeout=300)
            self.sess.get(self.url('rr_gcode'), params={'gcode': f'M32 "0:/gcodes/{name}"'}, timeout=5)
            self.status.setText('Impresión iniciada')
        except Exception as e:
            self.status.setText(f'Error al subir: {e}')

    # ---------- Cámara ----------
    def fill_cams(self):
        self.cam_sel.clear()
        for i, n in list_cams(): self.cam_sel.addItem(n, i)

    def start_cam(self):
        if self.cap: self.cap.release()
        i = self.cam_sel.currentIndex()
        if i >= 0 and self.cam_sel.itemText(i) == self.cam_sel.currentText():
            src = self.cam_sel.itemData(i)
        else:
            s = self.cam_sel.currentText().strip(); src = int(s) if s.isdigit() else s
        self.cap = cv2.VideoCapture(src, cv2.CAP_DSHOW) if isinstance(src, int) else cv2.VideoCapture(src)
        if self.cap.isOpened(): self.t_cam.start()
        else: self.video.setText('No se pudo abrir la cámara')

    def frame(self):
        ok, f = self.cap.read()
        if not ok: return
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB); h, w, _ = f.shape
        pm = G.QPixmap.fromImage(G.QImage(f.data, w, h, 3 * w, G.QImage.Format_RGB888))
        self.video.setPixmap(pm.scaled(self.video.size(), C.Qt.KeepAspectRatio, C.Qt.SmoothTransformation))


if __name__ == '__main__':
    app = W.QApplication(sys.argv); m = Main(); m.show(); sys.exit(app.exec_())