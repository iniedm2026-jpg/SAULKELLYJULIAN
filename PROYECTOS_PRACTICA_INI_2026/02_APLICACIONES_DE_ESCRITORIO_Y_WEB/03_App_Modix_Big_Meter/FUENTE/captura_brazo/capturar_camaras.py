"""Captura de datos para unir varias cámaras y borrar el brazo de la MODIX.

Abre todas las cámaras USB seleccionadas a la vez y guarda, en el mismo instante,
una foto de cada cámara junto con la posición X/Y/Z que informa el Duet.
No mueve la impresora ni le envía órdenes: solo lee su estado.

Uso: CAPTURAR.bat (usa el Python incluido en MODIX 8 si está instalado).
"""
import os, sys, json, time, threading, datetime, base64
from urllib.parse import quote
import urllib.request

import numpy as np
import cv2
from PyQt5 import QtWidgets as W, QtCore as C, QtGui as G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_ROOT = os.environ.get('CAPTURA_DIR') or os.path.join(HERE, 'capturas')
FAKE = os.environ.get('CAPTURA_PRUEBA') == '1'      # cámaras simuladas para pruebas sin hardware
RES = {'1280 × 720 (recomendada)': (1280, 720), '1920 × 1080': (1920, 1080), '640 × 480': (640, 480)}
TIPOS = {
    'fondo': 'Fondo: brazo fuera de la vista (o lo más lejos posible)',
    'posiciones': 'Posiciones: mover el brazo por toda la cama',
    'impresion': 'Impresión real: grabación durante una impresión',
    'marcadores': 'Marcadores: hoja de calibración sobre la cama',
}


# ----------------------------------------------------------------------------- cámaras
def list_cameras():
    if FAKE:
        return [(i, f'Cámara simulada {i}') for i in range(3)]
    try:
        from pygrabber.dshow_graph import FilterGraph
        return list(enumerate(FilterGraph().get_input_devices()))
    except Exception:
        found = []
        for i in range(6):
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
            if cap.isOpened(): found.append((i, f'Cámara {i}'))
            cap.release()
        return found


class Cam:
    """Hilo de captura continua; conserva solo el fotograma más reciente."""

    def __init__(self, index, name, size, pos_fn=None):
        self.index, self.name, self.size, self.pos_fn = index, name, size, pos_fn
        self.lock = threading.Lock(); self.frame = None; self.ts = 0.0; self.seq = 0
        self.error = None; self.fps = 0.0; self.actual = None
        self.stop_evt = threading.Event()
        self.th = threading.Thread(target=self._run, daemon=True); self.th.start()

    def latest(self):
        with self.lock:
            return self.frame, self.ts, self.seq

    def _fake_frame(self):
        w, h = self.size
        img = np.full((h, w, 3), (60, 70, 80), np.uint8)
        for k in range(0, w, 80): cv2.line(img, (k, 0), (k, h), (90, 100, 110), 1)
        x, y, z = (self.pos_fn() or {}).get('xyz') or (0.0, 0.0, 0.0)
        bx = int((x % 1000) / 1000 * w); by = int((y % 1000) / 1000 * h) + self.index * 15
        cv2.rectangle(img, (0, by - 25), (w, by + 25), (40, 40, 40), -1)          # viga
        cv2.rectangle(img, (bx - 50, by - 60), (bx + 50, by + 60), (20, 20, 180), -1)  # cabezal
        cv2.putText(img, f'SIM {self.index} {time.time():.2f}', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        time.sleep(1 / 15)
        return True, img

    def _run(self):
        cap = None; count = 0; since = time.monotonic()
        try:
            while not self.stop_evt.is_set():
                if not FAKE:
                    cap = cv2.VideoCapture(self.index, cv2.CAP_DSHOW)
                    if not cap.isOpened():
                        cap.release(); cap = cv2.VideoCapture(self.index)
                    if not cap.isOpened():
                        self.error = 'No se pudo abrir (¿la usa otro programa? ¿puerto USB saturado?)'
                        cap.release(); cap = None; self.stop_evt.wait(3); continue
                    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.size[0]); cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.size[1])
                    cap.set(cv2.CAP_PROP_FPS, 30); cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                fails = 0
                while not self.stop_evt.is_set():
                    ok, fr = self._fake_frame() if FAKE else cap.read()
                    if not ok:
                        fails += 1
                        if fails > 30: break
                        time.sleep(0.03); continue
                    fails = 0; count += 1
                    with self.lock:
                        self.frame = fr; self.ts = time.time(); self.seq += 1
                        self.actual = (fr.shape[1], fr.shape[0]); self.error = None
                    if time.monotonic() - since >= 1:
                        self.fps = count / (time.monotonic() - since); count = 0; since = time.monotonic()
                if cap is not None: cap.release(); cap = None
                if not self.stop_evt.is_set():
                    self.error = 'Se perdió la cámara; reintentando…'; self.stop_evt.wait(1.5)
        except Exception as e:
            self.error = str(e)
        finally:
            if cap is not None: cap.release()

    def stop(self):
        self.stop_evt.set(); self.th.join(4)


# ----------------------------------------------------------------------------- Duet (solo lectura)
class DuetReader(threading.Thread):
    """Lee estado y posición del Duet unas 5 veces por segundo. No envía G-code."""

    def __init__(self, host, password):
        super().__init__(daemon=True)
        self.base = 'http://' + host.strip().rstrip('/'); self.password = password
        self.lock = threading.Lock(); self.last = None; self.error = None; self.stop_evt = threading.Event()
        self.history = []   # (t, (x, y, z))

    def _get(self, path, timeout=3):
        req = urllib.request.Request(self.base + path)
        if getattr(self, 'key', None): req.add_header('X-Session-Key', self.key)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()

    def run(self):
        connected = False
        while not self.stop_evt.is_set():
            try:
                if not connected:
                    r = json.loads(self._get('/rr_connect?password=' + quote(self.password or '') + '&time=' +
                                             quote(datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S'))))
                    if r.get('err', 0) != 0: raise RuntimeError('Contraseña del Duet rechazada')
                    self.key = r.get('sessionKey') and str(r['sessionKey']); connected = True
                res = json.loads(self._get('/rr_model?key=&flags=d99fn')).get('result') or {}
                t = time.time(); axes = (res.get('move') or {}).get('axes') or []
                pos = {a.get('letter'): a.get('userPosition') for a in axes}
                mpos = {a.get('letter'): a.get('machinePosition') for a in axes}
                state = res.get('state') or {}; job = res.get('job') or {}
                snap = {'t': t, 'estado': state.get('status'), 'herramienta': state.get('currentTool'),
                        'xyz': (pos.get('X'), pos.get('Y'), pos.get('Z')),
                        'maquina_xyz': (mpos.get('X'), mpos.get('Y'), mpos.get('Z')),
                        'ejes': {k: v for k, v in pos.items() if k},
                        'capa': job.get('layer'), 'byte': job.get('filePosition'),
                        'archivo': (job.get('file') or {}).get('fileName')}
                with self.lock:
                    self.last = snap; self.error = None
                    if None not in snap['xyz']:
                        self.history.append((t, snap['xyz'])); self.history = self.history[-40:]
                self.stop_evt.wait(0.2)
            except Exception as e:
                with self.lock: self.error = str(e)
                connected = False; self.stop_evt.wait(2)

    def snapshot(self):
        with self.lock:
            return dict(self.last) if self.last else None, self.error

    def still_for(self, seconds, tol=0.05):
        """True si la posición no cambió durante los últimos `seconds`."""
        with self.lock:
            h = list(self.history)
        if len(h) < 3 or time.time() - h[-1][0] > 1.0 or h[0][0] > h[-1][0] - seconds: return False
        ref = h[-1][1]
        return all(max(abs(a - b) for a, b in zip(p, ref)) <= tol for t, p in h if t >= h[-1][0] - seconds)

    def stop(self): self.stop_evt.set()


# ----------------------------------------------------------------------------- ventana
def to_qpixmap(bgr, w, h):
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB); hh, ww = rgb.shape[:2]
    img = G.QImage(rgb.data, ww, hh, 3 * ww, G.QImage.Format_RGB888).copy()
    return G.QPixmap.fromImage(img).scaled(w, h, C.Qt.KeepAspectRatio, C.Qt.SmoothTransformation)


class Main(W.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('MODIX · Captura para unir cámaras y borrar el brazo'); self.resize(1280, 820)
        self.cfg = C.QSettings('FabLab', 'ModixCapturaBrazo')
        self.cams = []; self.duet = None; self.session = None; self.count = {k: 0 for k in TIPOS}
        self.last_saved_xyz = None; self.last_auto = 0.0; self.bytes = 0

        root = W.QWidget(); self.setCentralWidget(root); lay = W.QVBoxLayout(root)

        # Duet
        row = W.QHBoxLayout(); lay.addLayout(row)
        row.addWidget(W.QLabel('IP del Duet:')); self.ip = W.QLineEdit(self.cfg.value('ip', '')); self.ip.setPlaceholderText('ej. 192.168.1.50'); row.addWidget(self.ip)
        row.addWidget(W.QLabel('Contraseña:')); self.pw = W.QLineEdit(); self.pw.setEchoMode(W.QLineEdit.Password); row.addWidget(self.pw)
        self.btn_duet = W.QPushButton('Conectar (solo lectura)'); self.btn_duet.clicked.connect(self.toggle_duet); row.addWidget(self.btn_duet)
        self.duet_lbl = W.QLabel('Duet: sin conectar'); row.addWidget(self.duet_lbl, 1)

        # cámaras
        box = W.QGroupBox('Cámaras (marca todas las que vas a usar; deben estar ya fijas en su lugar definitivo)'); lay.addWidget(box)
        bl = W.QHBoxLayout(box); self.cam_checks = []
        self.cam_list_lay = W.QHBoxLayout(); bl.addLayout(self.cam_list_lay, 1)
        self.res = W.QComboBox(); self.res.addItems(RES.keys()); bl.addWidget(self.res)
        b = W.QPushButton('Buscar'); b.clicked.connect(self.refresh_cams); bl.addWidget(b)
        self.btn_cams = W.QPushButton('Abrir cámaras'); self.btn_cams.clicked.connect(self.toggle_cams); bl.addWidget(self.btn_cams)
        self.refresh_cams()

        # vista previa
        self.grid_w = W.QWidget(); self.grid = W.QGridLayout(self.grid_w); self.grid.setSpacing(4)
        lay.addWidget(self.grid_w, 1); self.previews = []

        # captura
        cap = W.QGroupBox('Captura'); lay.addWidget(cap); cl = W.QGridLayout(cap)
        cl.addWidget(W.QLabel('Qué estás capturando:'), 0, 0)
        self.tipo = W.QComboBox()
        for k, v in TIPOS.items(): self.tipo.addItem(v, k)
        self.tipo.currentIndexChanged.connect(self.tipo_changed); cl.addWidget(self.tipo, 0, 1, 1, 3)
        cl.addWidget(W.QLabel('Modo:'), 1, 0)
        self.modo = W.QComboBox()
        self.modo.addItem('Manual (botón Guardar ahora)', 'manual')
        self.modo.addItem('Automático: cuando el brazo se detiene en un punto nuevo', 'parada')
        self.modo.addItem('Automático: cada N segundos', 'tiempo')
        cl.addWidget(self.modo, 1, 1)
        cl.addWidget(W.QLabel('N segundos:'), 1, 2); self.every = W.QDoubleSpinBox(); self.every.setRange(0.5, 60); self.every.setValue(2.0); cl.addWidget(self.every, 1, 3)
        cl.addWidget(W.QLabel('Distancia mínima entre puntos (mm):'), 2, 0); self.min_mm = W.QSpinBox(); self.min_mm.setRange(1, 500); self.min_mm.setValue(40); cl.addWidget(self.min_mm, 2, 1)
        self.btn_save = W.QPushButton('Guardar ahora'); self.btn_save.clicked.connect(lambda: self.save_set('manual')); cl.addWidget(self.btn_save, 2, 2)
        b = W.QPushButton('Hoja de marcadores (imprimir)'); b.clicked.connect(self.make_markers); cl.addWidget(b, 2, 3)
        self.help = W.QLabel(); self.help.setWordWrap(True); cl.addWidget(self.help, 3, 0, 1, 4)
        row = W.QHBoxLayout(); lay.addLayout(row)
        self.count_lbl = W.QLabel(); row.addWidget(self.count_lbl, 1)
        b = W.QPushButton('Abrir carpeta de capturas'); b.clicked.connect(self.open_folder); row.addWidget(b)
        self.tipo_changed()

        self.timer = C.QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(100)
        self.update_counts()

    # --- cámaras
    def refresh_cams(self):
        if self.cams: return
        for c in self.cam_checks: c.setParent(None)
        self.cam_checks = []
        saved = set(str(self.cfg.value('cams', '')).split(','))
        for idx, name in list_cameras():
            cb = W.QCheckBox(f'{idx}: {name}'); cb.idx = idx; cb.cname = name
            cb.setChecked(str(idx) in saved or not saved - {''}); self.cam_list_lay.addWidget(cb); self.cam_checks.append(cb)
        if not self.cam_checks:
            lbl = W.QCheckBox('No se encontraron cámaras'); lbl.setEnabled(False); self.cam_list_lay.addWidget(lbl); self.cam_checks.append(lbl)

    def toggle_cams(self):
        if self.cams:
            for c in self.cams: c.stop()
            self.cams = []
            for p in self.previews: p.setParent(None)
            self.previews = []; self.btn_cams.setText('Abrir cámaras'); return
        sel = [c for c in self.cam_checks if c.isEnabled() and c.isChecked()]
        if not sel:
            W.QMessageBox.warning(self, 'Cámaras', 'Marca al menos una cámara.'); return
        size = RES[self.res.currentText()]
        self.cfg.setValue('cams', ','.join(str(c.idx) for c in sel))
        pos_fn = lambda: self.duet.snapshot()[0] if self.duet else None
        self.cams = [Cam(c.idx, c.cname, size, pos_fn) for c in sel]
        cols = 1 if len(self.cams) == 1 else 2 if len(self.cams) <= 4 else 3
        for i, cam in enumerate(self.cams):
            lbl = W.QLabel('Abriendo…'); lbl.setAlignment(C.Qt.AlignCenter); lbl.setMinimumSize(200, 120)
            lbl.setStyleSheet('background:#111;color:#ddd'); lbl.setSizePolicy(W.QSizePolicy.Ignored, W.QSizePolicy.Ignored)
            self.grid.addWidget(lbl, i // cols, i % cols); self.previews.append(lbl)
        self.btn_cams.setText('Cerrar cámaras')

    # --- Duet
    def toggle_duet(self):
        if self.duet:
            self.duet.stop(); self.duet = None; self.btn_duet.setText('Conectar (solo lectura)'); self.duet_lbl.setText('Duet: sin conectar'); return
        if not self.ip.text().strip():
            W.QMessageBox.warning(self, 'Duet', 'Escribe la IP del Duet.'); return
        self.cfg.setValue('ip', self.ip.text().strip())
        self.duet = DuetReader(self.ip.text(), self.pw.text()); self.duet.start(); self.btn_duet.setText('Desconectar')

    # --- ayuda por tipo
    def tipo_changed(self):
        t = self.tipo.currentData(); self.last_saved_xyz = None
        txt = {
            'fondo': 'Lleva el brazo lo más lejos posible de la vista de todas las cámaras (por ejemplo, al fondo y arriba), con la cama vacía '
                     'y la iluminación de siempre. Pulsa «Guardar ahora» 3–5 veces. Si el brazo nunca sale de la vista, hazlo en 2 o 3 posiciones distintas.',
            'posiciones': 'Modo recomendado: «cuando el brazo se detiene». Mueve el brazo con la app o con DWC por una cuadrícula de unos 5 × 5 puntos '
                          'que cubra toda la cama, y repítelo a 2 o 3 alturas Z. Espera 1 segundo quieto en cada punto: se guarda solo. Meta: 50–75 capturas.',
            'impresion': 'Modo recomendado: «cada 2 segundos» durante 10–15 minutos de una impresión normal (unas 300–450 capturas). '
                         'Cierra antes la app principal si usa las mismas cámaras.',
            'marcadores': 'Imprime la hoja de marcadores en A4 o carta al 100 %, pégala plana sobre la cama donde la vean todas las cámaras y guarda 3 capturas. '
                          'Muévela a otras 3 o 4 zonas de la cama (esquinas y centro) y repite. Brazo fuera de la vista si es posible.',
        }[t]
        self.help.setText(txt)
        self.modo.setCurrentIndex({'fondo': 0, 'posiciones': 1, 'impresion': 2, 'marcadores': 0}[t])

    # --- guardado
    def ensure_session(self):
        if self.session: return self.session
        self.session = os.path.join(OUT_ROOT, datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
        os.makedirs(self.session, exist_ok=True)
        info = {'creado': datetime.datetime.now().isoformat(timespec='seconds'),
                'camaras': [{'indice': c.index, 'nombre': c.name, 'resolucion_pedida': c.size, 'resolucion_real': c.actual} for c in self.cams],
                'duet': self.ip.text().strip() or None, 'opencv': cv2.__version__}
        with open(os.path.join(self.session, 'camaras.json'), 'w', encoding='utf-8') as f: json.dump(info, f, ensure_ascii=False, indent=1)
        return self.session

    def save_set(self, motivo):
        if not self.cams:
            if motivo == 'manual': W.QMessageBox.warning(self, 'Captura', 'Abre primero las cámaras.')
            return
        frames = [(c,) + c.latest() for c in self.cams]
        if any(f[1] is None for f in frames):
            if motivo == 'manual': W.QMessageBox.warning(self, 'Captura', 'Alguna cámara todavía no entrega imagen.')
            return
        sess = self.ensure_session(); tipo = self.tipo.currentData()
        n = sum(self.count.values()) + 1; t = time.time()
        duet, err = self.duet.snapshot() if self.duet else (None, None)
        rec = {'n': n, 'tipo': tipo, 'motivo': motivo, 't': t, 'hora': datetime.datetime.fromtimestamp(t).isoformat(timespec='milliseconds'),
               'duet': duet, 'duet_error': err, 'camaras': {}}
        for cam, fr, ts, seq in frames:
            d = os.path.join(sess, f'cam{cam.index}'); os.makedirs(d, exist_ok=True)
            name = f'{n:05d}_{tipo}.jpg'; path = os.path.join(d, name)
            ok, buf = cv2.imencode('.jpg', fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
            if ok:
                buf.tofile(path); self.bytes += buf.size
            rec['camaras'][str(cam.index)] = {'archivo': f'cam{cam.index}/{name}', 't': ts, 'desfase_ms': round((t - ts) * 1000, 1),
                                               'ancho': fr.shape[1], 'alto': fr.shape[0]}
        with open(os.path.join(sess, 'capturas.jsonl'), 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        self.count[tipo] += 1
        if duet and None not in duet['xyz']: self.last_saved_xyz = duet['xyz']
        self.update_counts()
        self.statusBar().showMessage(f'Captura {n} guardada ({tipo})', 2500)

    def update_counts(self):
        meta = {'fondo': '3–5', 'posiciones': '50–75', 'impresion': '300–450', 'marcadores': '12–15'}
        parts = [f'{k}: {self.count[k]} (meta {meta[k]})' for k in TIPOS]
        self.count_lbl.setText('Capturas — ' + ' · '.join(parts) + f' · {self.bytes / 1e6:.0f} MB' +
                               (f'\nCarpeta: {self.session}' if self.session else ''))

    # --- marcadores ArUco
    def make_markers(self):
        sess = self.ensure_session()
        dpi = 150; W_, H_ = int(8.27 * dpi), int(11.0 * dpi)   # cabe en A4 y en carta
        page = np.full((H_, W_), 255, np.uint8)
        d = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        side = int(3.3 / 2.54 * dpi)   # 3.3 cm por marcador
        gen = getattr(cv2.aruco, 'generateImageMarker', None) or getattr(cv2.aruco, 'drawMarker')
        m = int(1.6 / 2.54 * dpi)
        spots = [(m, m), (W_ - m - side, m), (m, H_ - m - side), (W_ - m - side, H_ - m - side), ((W_ - side) // 2, (H_ - side) // 2)]
        for i, (x, y) in enumerate(spots):
            page[y:y + side, x:x + side] = gen(d, i, side)
            cv2.putText(page, f'ID {i}', (x, y + side + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, 0, 2)
        cv2.putText(page, 'MODIX - hoja de calibracion (imprimir al 100 %)', (m, H_ // 2 - side), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 0, 2)
        path = os.path.join(sess, 'hoja_marcadores.png')
        ok, buf = cv2.imencode('.png', page); buf.tofile(path)
        if hasattr(os, 'startfile') and not FAKE: os.startfile(path)
        self.statusBar().showMessage('Hoja guardada: ' + path, 6000)

    def open_folder(self):
        p = self.session or OUT_ROOT; os.makedirs(p, exist_ok=True)
        if hasattr(os, 'startfile'): os.startfile(p)

    # --- ciclo
    def tick(self):
        # vista previa
        for cam, lbl in zip(self.cams, self.previews):
            fr, ts, seq = cam.latest()
            if fr is not None and getattr(lbl, 'seq', -1) != seq and lbl.width() > 10:
                lbl.setPixmap(to_qpixmap(fr, lbl.width(), lbl.height())); lbl.seq = seq
            lbl.setToolTip(f'{cam.name} · {cam.actual} · {cam.fps:.0f} FPS' + (f' · {cam.error}' if cam.error else ''))
            if cam.error and fr is None: lbl.setText(f'{cam.name}\n{cam.error}')
        # Duet
        if self.duet:
            s, err = self.duet.snapshot()
            if s and not err:
                x, y, z = s['xyz']
                self.duet_lbl.setText(f'Duet: {s["estado"]} · X {x:.1f} Y {y:.1f} Z {z:.2f} · T{s["herramienta"]}' if None not in s['xyz'] else f'Duet: {s["estado"]}')
            else:
                self.duet_lbl.setText('Duet: ' + (err or 'conectando…'))
        # automático
        modo = self.modo.currentData(); now = time.time()
        if not self.cams or modo == 'manual': return
        if modo == 'tiempo' and now - self.last_auto >= self.every.value():
            self.last_auto = now; self.save_set('tiempo')
        elif modo == 'parada':
            if not self.duet: return
            s, err = self.duet.snapshot()
            if err or not s or None in s['xyz'] or now - self.last_auto < 0.5: return
            if self.duet.still_for(0.8):
                far = self.last_saved_xyz is None or max(abs(a - b) for a, b in zip(s['xyz'], self.last_saved_xyz)) >= self.min_mm.value()
                if far:
                    self.last_auto = now; self.save_set('parada')

    def closeEvent(self, e):
        self.timer.stop()
        for c in self.cams: c.stop()
        if self.duet: self.duet.stop()
        super().closeEvent(e)


if __name__ == '__main__':
    app = W.QApplication(sys.argv)
    m = Main(); m.show()
    sys.exit(app.exec_())
