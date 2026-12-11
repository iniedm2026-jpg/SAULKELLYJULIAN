"""Base de datos local (SQLite): proyectos, listas de verificación, análisis, hallazgos, historial y base de verdad.

Esquema 2 (versión 2.0 de la aplicación): los hallazgos llevan prioridad, certeza, fundamento, clasificación,
consecuencia y aprendizaje (CLAUDE.md §7). Las bases de la versión 1 se migran solas al abrirlas.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from . import lista_dm
from .criterios import LISTA_PREDETERMINADA
from .modelos import PRIORIDAD_V1, RESULTADO_V1

ESQUEMA_VERSION = 2

ESQUEMA = """
CREATE TABLE IF NOT EXISTS meta (clave TEXT PRIMARY KEY, valor TEXT);
CREATE TABLE IF NOT EXISTS proyectos (
    id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, codigo TEXT DEFAULT '', descripcion TEXT DEFAULT '',
    activo INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS listas (
    id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, descripcion TEXT DEFAULT '', activa INTEGER DEFAULT 1,
    predeterminada INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS criterios (
    id INTEGER PRIMARY KEY, lista_id INTEGER NOT NULL REFERENCES listas(id) ON DELETE CASCADE,
    codigo TEXT NOT NULL, tipo TEXT NOT NULL, categoria TEXT NOT NULL, descripcion TEXT NOT NULL,
    prioridad TEXT NOT NULL, activo INTEGER DEFAULT 1, parametros TEXT DEFAULT '{}', orden INTEGER DEFAULT 0,
    fuente TEXT DEFAULT '', clasificacion TEXT DEFAULT '', nivel TEXT DEFAULT 'Automático', aplica TEXT DEFAULT 'EPH');
CREATE TABLE IF NOT EXISTS analisis (
    id INTEGER PRIMARY KEY, codigo TEXT UNIQUE, proyecto_id INTEGER, lista_id INTEGER, lote TEXT DEFAULT '',
    archivo_nombre TEXT, archivo_ruta TEXT, carpeta TEXT, tipo TEXT, hojas INTEGER,
    numero_declarado TEXT DEFAULT '', revision_declarada TEXT DEFAULT '', disciplina TEXT DEFAULT '', notas TEXT DEFAULT '',
    usuario TEXT, fecha TEXT, duracion REAL, estado TEXT DEFAULT 'Pendiente de validación',
    resultado TEXT, puntaje INTEGER, criticos INTEGER, mayores INTEGER, menores INTEGER, no_verificables INTEGER,
    total INTEGER, datos_rotulo TEXT DEFAULT '{}', capas TEXT DEFAULT '[]', advertencias TEXT DEFAULT '[]',
    resumen_ia TEXT DEFAULT '', ia_usada INTEGER DEFAULT 0, comentario TEXT DEFAULT '',
    altas INTEGER DEFAULT 0, medias INTEGER DEFAULT 0, bajas INTEGER DEFAULT 0, no_aplica INTEGER DEFAULT 0,
    numero_plano TEXT DEFAULT '', tipo_plano TEXT DEFAULT '', anterior_id INTEGER);
CREATE TABLE IF NOT EXISTS hallazgos (
    id INTEGER PRIMARY KEY, analisis_id INTEGER NOT NULL REFERENCES analisis(id) ON DELETE CASCADE,
    numero INTEGER, hoja INTEGER, criterio_codigo TEXT, categoria TEXT, criterio TEXT, prioridad TEXT, resultado TEXT,
    evidencia TEXT, ubicacion TEXT, caja TEXT, recomendacion TEXT, confianza INTEGER, origen TEXT,
    validacion TEXT DEFAULT 'Pendiente', comentario TEXT DEFAULT '', validado_por TEXT DEFAULT '', fecha_validacion TEXT DEFAULT '',
    certeza TEXT DEFAULT 'Observable', fundamento TEXT DEFAULT '', clasificacion TEXT DEFAULT '', consecuencia TEXT DEFAULT '',
    aprendizaje TEXT DEFAULT '', nivel TEXT DEFAULT 'Automático', plano TEXT DEFAULT '', zona TEXT DEFAULT '',
    cajas TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS historial (
    id INTEGER PRIMARY KEY, analisis_id INTEGER, fecha TEXT, usuario TEXT, accion TEXT, detalle TEXT);
CREATE TABLE IF NOT EXISTS base_verdad (
    id INTEGER PRIMARY KEY, numero_plano TEXT NOT NULL, hoja INTEGER DEFAULT 0, criterio_codigo TEXT NOT NULL,
    resultado TEXT NOT NULL, descripcion TEXT DEFAULT '', zona TEXT DEFAULT '', autor TEXT DEFAULT '', fecha TEXT DEFAULT '',
    archivo TEXT DEFAULT '');
CREATE INDEX IF NOT EXISTS ix_hallazgos_analisis ON hallazgos(analisis_id);
CREATE INDEX IF NOT EXISTS ix_criterios_lista ON criterios(lista_id);
CREATE INDEX IF NOT EXISTS ix_analisis_numero ON analisis(numero_plano);
CREATE INDEX IF NOT EXISTS ix_verdad_numero ON base_verdad(numero_plano);
"""

COLUMNAS_NUEVAS = {
    "criterios": [("fuente", "TEXT DEFAULT ''"), ("clasificacion", "TEXT DEFAULT ''"), ("nivel", "TEXT DEFAULT 'Automático'"),
                  ("aplica", "TEXT DEFAULT 'EPH'")],
    "hallazgos": [("certeza", "TEXT DEFAULT 'Observable'"), ("fundamento", "TEXT DEFAULT ''"), ("clasificacion", "TEXT DEFAULT ''"),
                  ("consecuencia", "TEXT DEFAULT ''"), ("aprendizaje", "TEXT DEFAULT ''"), ("nivel", "TEXT DEFAULT 'Automático'"),
                  ("plano", "TEXT DEFAULT ''"), ("zona", "TEXT DEFAULT ''"), ("cajas", "TEXT DEFAULT ''")],
    "analisis": [("altas", "INTEGER DEFAULT 0"), ("medias", "INTEGER DEFAULT 0"), ("bajas", "INTEGER DEFAULT 0"),
                 ("no_aplica", "INTEGER DEFAULT 0"), ("numero_plano", "TEXT DEFAULT ''"), ("tipo_plano", "TEXT DEFAULT ''"),
                 ("anterior_id", "INTEGER")],
}
CAMPOS_CRITERIO = ("codigo", "tipo", "categoria", "descripcion", "prioridad", "activo", "parametros", "orden", "fuente",
                   "clasificacion", "nivel", "aplica")
CAMPOS_HALLAZGO = ("numero", "hoja", "criterio_codigo", "categoria", "criterio", "prioridad", "resultado", "evidencia", "ubicacion",
                   "caja", "recomendacion", "confianza", "origen", "validacion", "comentario", "certeza", "fundamento",
                   "clasificacion", "consecuencia", "aprendizaje", "nivel", "plano", "zona", "cajas")


def ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class BaseDatos:
    def __init__(self, carpeta_datos):
        Path(carpeta_datos).mkdir(parents=True, exist_ok=True)
        self.ruta = Path(carpeta_datos) / "revision_planos.db"
        self.con = sqlite3.connect(str(self.ruta), check_same_thread=False)
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys = ON")
        self._migrar_columnas_v1()
        self.con.executescript(ESQUEMA)
        self._migrar()
        if not self.con.execute("SELECT 1 FROM listas LIMIT 1").fetchone():
            self.crear_lista_predeterminada()
        self._asegurar_listas_dm()
        self._retirar_lista_general()
        self.con.commit()

    def _retirar_lista_general(self):
        """2.6.1: la «Verificación general de planos» de la versión 1 queda inactiva. Lee el cajetín con el lector de la
        versión 1, que solo toma el título si lleva la etiqueta «TÍTULO»/«TITLE» (los planos de la ACP lo escriben sin
        ella): esos análisis decían «No se encontró la etiqueta Título del plano» con el título a la vista. Al estar
        inactiva no se ofrece al analizar ni al reanalizar; los análisis hechos con ella conservan su nombre."""
        self.con.execute("UPDATE listas SET activa = 0, predeterminada = 0 WHERE nombre = ?", (LISTA_PREDETERMINADA["nombre"],))
        if not self.con.execute("SELECT 1 FROM listas WHERE activa = 1 AND predeterminada = 1").fetchone():
            guia = self.con.execute("SELECT id FROM listas WHERE activa = 1 AND nombre = ?",
                                    (lista_dm.NOMBRES_PERFIL[lista_dm.PERFIL_GUIA],)).fetchone()
            if guia:
                self.marcar_predeterminada(guia["id"])

    def _filas(self, sql, params=()):
        return [dict(r) for r in self.con.execute(sql, params).fetchall()]

    def _columnas(self, tabla):
        return {r[1] for r in self.con.execute(f"PRAGMA table_info({tabla})").fetchall()}

    # ---------------------------------------------------------- migración desde la versión 1
    def _migrar_columnas_v1(self):
        """En bases de la versión 1: severidad → prioridad y columnas nuevas, antes de crear los índices nuevos."""
        for tabla in ("criterios", "hallazgos"):
            cols = self._columnas(tabla)
            if "severidad" in cols and "prioridad" not in cols:
                self.con.execute(f"ALTER TABLE {tabla} RENAME COLUMN severidad TO prioridad")
        for tabla, columnas in COLUMNAS_NUEVAS.items():
            existentes = self._columnas(tabla)
            if not existentes:
                continue  # base nueva: el esquema crea la tabla completa
            for nombre, tipo in columnas:
                if nombre not in existentes:
                    self.con.execute(f"ALTER TABLE {tabla} ADD COLUMN {nombre} {tipo}")

    def _migrar(self):
        fila = self.con.execute("SELECT valor FROM meta WHERE clave = 'esquema'").fetchone()
        nueva = not self.con.execute("SELECT 1 FROM analisis LIMIT 1").fetchone() and not \
            self.con.execute("SELECT 1 FROM listas LIMIT 1").fetchone()
        version = int(fila["valor"]) if fila else (ESQUEMA_VERSION if nueva else 1)
        if version < 2:
            for viejo, nuevo in PRIORIDAD_V1.items():
                self.con.execute("UPDATE criterios SET prioridad = ? WHERE prioridad = ?", (nuevo, viejo))
                self.con.execute("UPDATE hallazgos SET prioridad = ? WHERE prioridad = ?", (nuevo, viejo))
            for viejo, nuevo in RESULTADO_V1.items():
                self.con.execute("UPDATE hallazgos SET resultado = ? WHERE resultado = ?", (nuevo, viejo))
            for a in self._filas("SELECT id FROM analisis"):
                self._actualizar_conteo(a["id"])
            self.con.execute("INSERT OR REPLACE INTO meta (clave, valor) VALUES ('esquema', ?)", (str(ESQUEMA_VERSION),))
        elif not fila:
            self.con.execute("INSERT OR REPLACE INTO meta (clave, valor) VALUES ('esquema', ?)", (str(ESQUEMA_VERSION),))

    # ---------------------------------------------------------- listas y criterios
    def crear_lista_predeterminada(self):
        cur = self.con.execute("INSERT INTO listas (nombre, descripcion, predeterminada) VALUES (?, ?, 0)",
                               (LISTA_PREDETERMINADA["nombre"], LISTA_PREDETERMINADA["descripcion"]))
        for orden, (codigo, tipo, categoria, desc, sev, params) in enumerate(LISTA_PREDETERMINADA["criterios"]):
            self._insertar_criterio(cur.lastrowid, {
                "codigo": codigo, "tipo": tipo, "categoria": categoria, "descripcion": desc,
                "prioridad": PRIORIDAD_V1.get(sev, sev), "parametros": params, "orden": orden, "activo": 0 if tipo == "ia" else 1,
                "fuente": "Lista general v1", "clasificacion": "CP", "nivel": "Asistido" if tipo == "ia" else "Automático",
                "aplica": "EPH"})
        self.con.commit()
        return cur.lastrowid

    def _asegurar_listas_dm(self):
        """Crea las listas de Diseño de Máquinas si faltan; la de planos nuevos queda como predeterminada la primera vez."""
        nombres = {l["nombre"]: l["id"] for l in self._filas("SELECT id, nombre FROM listas")}
        nuevas = []
        for lista in lista_dm.listas():
            if lista["nombre"] in nombres:
                self._completar_lista_dm(nombres[lista["nombre"]], lista)
                continue
            cur = self.con.execute("INSERT INTO listas (nombre, descripcion) VALUES (?, ?)", (lista["nombre"], lista["descripcion"]))
            for c in lista["criterios"]:
                self._insertar_criterio(cur.lastrowid, c)
            nuevas.append((lista["clave"], cur.lastrowid))
        guia = next((lid for clave, lid in nuevas if clave == lista_dm.PERFIL_GUIA), None)
        if guia and not self.con.execute("SELECT 1 FROM meta WHERE clave = 'predeterminada_dm'").fetchone():
            self.marcar_predeterminada(guia)
            self.con.execute("INSERT OR REPLACE INTO meta (clave, valor) VALUES ('predeterminada_dm', '1')")

    def _completar_lista_dm(self, lista_id, lista):
        """Lista DM creada por una versión anterior: agrega los puntos nuevos y actualiza los que cambiaron de verificación
        y no fueron editados (lista_dm.MIGRACIONES)."""
        actuales = {c["codigo"]: c for c in self._filas("SELECT codigo, tipo FROM criterios WHERE lista_id = ?", (lista_id,))}
        for c in lista["criterios"]:
            previo = actuales.get(c["codigo"])
            if previo is None:
                self._insertar_criterio(lista_id, c)
            elif lista_dm.MIGRACIONES.get(c["codigo"]) == previo["tipo"] and previo["tipo"] != c["tipo"]:
                self.con.execute("UPDATE criterios SET tipo = ?, descripcion = ?, prioridad = ?, nivel = ?, parametros = ? "
                                 "WHERE lista_id = ? AND codigo = ?",
                                 (c["tipo"], c["descripcion"], c["prioridad"], c["nivel"],
                                  json.dumps(c.get("parametros", {}), ensure_ascii=False), lista_id, c["codigo"]))
        self.con.commit()

    def _insertar_criterio(self, lista_id, c):
        params = c.get("parametros", {})
        return self.con.execute(
            "INSERT INTO criterios (lista_id, codigo, tipo, categoria, descripcion, prioridad, activo, parametros, orden, fuente,"
            " clasificacion, nivel, aplica) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (lista_id, c["codigo"], c["tipo"], c["categoria"], c["descripcion"], c.get("prioridad") or c.get("severidad") or "Media",
             int(c.get("activo", 1)), params if isinstance(params, str) else json.dumps(params, ensure_ascii=False),
             int(c.get("orden", 0)), c.get("fuente", ""), c.get("clasificacion", ""), c.get("nivel", "Automático"),
             c.get("aplica", "EPH"))).lastrowid

    def restaurar_lista_dm(self, lista_id):
        """Vuelve a cargar los criterios de una lista DM desde la definición de la aplicación (conserva el nombre)."""
        nombre = self.con.execute("SELECT nombre FROM listas WHERE id = ?", (lista_id,)).fetchone()["nombre"]
        lista = next((l for l in lista_dm.listas() if l["nombre"] == nombre), None)
        if not lista:
            return False
        self.con.execute("DELETE FROM criterios WHERE lista_id = ?", (lista_id,))
        for c in lista["criterios"]:
            self._insertar_criterio(lista_id, c)
        self.con.commit()
        return True

    def listas(self, solo_activas=False):
        sql = "SELECT * FROM listas" + (" WHERE activa = 1" if solo_activas else "") + " ORDER BY predeterminada DESC, nombre"
        return self._filas(sql)

    def lista_predeterminada(self):
        fila = self.con.execute("SELECT id FROM listas WHERE activa = 1 ORDER BY predeterminada DESC, id LIMIT 1").fetchone()
        return fila["id"] if fila else self.crear_lista_predeterminada()

    def nombre_lista(self, lista_id):
        fila = self.con.execute("SELECT nombre FROM listas WHERE id = ?", (lista_id,)).fetchone()
        return fila["nombre"] if fila else ""

    def criterios(self, lista_id, solo_activos=False):
        sql = "SELECT * FROM criterios WHERE lista_id = ?" + (" AND activo = 1" if solo_activos else "") + " ORDER BY orden, codigo"
        filas = self._filas(sql, (lista_id,))
        for f in filas:
            try:
                f["parametros"] = json.loads(f["parametros"] or "{}")
            except ValueError:
                f["parametros"] = {}
        return filas

    def guardar_lista(self, nombre, descripcion="", lista_id=None):
        if lista_id:
            self.con.execute("UPDATE listas SET nombre = ?, descripcion = ? WHERE id = ?", (nombre, descripcion, lista_id))
        else:
            lista_id = self.con.execute("INSERT INTO listas (nombre, descripcion) VALUES (?, ?)", (nombre, descripcion)).lastrowid
        self.con.commit()
        return lista_id

    def duplicar_lista(self, lista_id, nombre):
        nueva = self.guardar_lista(nombre, self.con.execute("SELECT descripcion FROM listas WHERE id=?", (lista_id,)).fetchone()[0])
        campos = ", ".join(CAMPOS_CRITERIO)
        self.con.execute(f"INSERT INTO criterios (lista_id, {campos}) SELECT ?, {campos} FROM criterios WHERE lista_id = ?",
                         (nueva, lista_id))
        self.con.commit()
        return nueva

    def eliminar_lista(self, lista_id):
        self.con.execute("DELETE FROM listas WHERE id = ?", (lista_id,))
        self.con.commit()

    def marcar_predeterminada(self, lista_id):
        self.con.execute("UPDATE listas SET predeterminada = CASE WHEN id = ? THEN 1 ELSE 0 END", (lista_id,))
        self.con.commit()

    def guardar_criterio(self, datos):
        datos = dict(datos)
        datos.setdefault("prioridad", datos.pop("severidad", "Media"))
        params = json.dumps(datos.get("parametros", {}), ensure_ascii=False)
        if datos.get("id"):
            self.con.execute(
                "UPDATE criterios SET codigo=?, tipo=?, categoria=?, descripcion=?, prioridad=?, activo=?, parametros=?, orden=?,"
                " fuente=?, clasificacion=?, nivel=?, aplica=? WHERE id=?",
                (datos["codigo"], datos["tipo"], datos["categoria"], datos["descripcion"], datos["prioridad"],
                 int(datos.get("activo", 1)), params, int(datos.get("orden", 0)), datos.get("fuente", ""),
                 datos.get("clasificacion", ""), datos.get("nivel", "Automático"), datos.get("aplica", "EPH"), datos["id"]))
        else:
            datos["parametros"] = params
            datos["id"] = self._insertar_criterio(datos["lista_id"], datos)
        self.con.commit()
        return datos["id"]

    def eliminar_criterio(self, criterio_id):
        self.con.execute("DELETE FROM criterios WHERE id = ?", (criterio_id,))
        self.con.commit()

    def exportar_lista(self, lista_id, ruta):
        lista = dict(self.con.execute("SELECT nombre, descripcion FROM listas WHERE id = ?", (lista_id,)).fetchone())
        lista["criterios"] = [{k: c[k] for k in CAMPOS_CRITERIO} for c in self.criterios(lista_id)]
        Path(ruta).write_text(json.dumps(lista, ensure_ascii=False, indent=2), encoding="utf-8")

    def importar_lista(self, ruta):
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
        lista_id = self.guardar_lista(datos.get("nombre", Path(ruta).stem), datos.get("descripcion", ""))
        for c in datos.get("criterios", []):
            c["lista_id"] = lista_id
            c.pop("id", None)
            if "severidad" in c and "prioridad" not in c:
                c["prioridad"] = PRIORIDAD_V1.get(c.pop("severidad"), "Media")
            self.guardar_criterio(c)
        return lista_id

    # ---------------------------------------------------------- proyectos
    def proyectos(self, solo_activos=False):
        return self._filas("SELECT * FROM proyectos" + (" WHERE activo = 1" if solo_activos else "") + " ORDER BY nombre")

    def guardar_proyecto(self, nombre, codigo="", descripcion="", proyecto_id=None, activo=1):
        if proyecto_id:
            self.con.execute("UPDATE proyectos SET nombre=?, codigo=?, descripcion=?, activo=? WHERE id=?",
                             (nombre, codigo, descripcion, activo, proyecto_id))
        else:
            proyecto_id = self.con.execute("INSERT INTO proyectos (nombre, codigo, descripcion) VALUES (?, ?, ?)",
                                           (nombre, codigo, descripcion)).lastrowid
        self.con.commit()
        return proyecto_id

    # ---------------------------------------------------------- análisis
    def nuevo_codigo(self, prefijo="RVP"):
        base = prefijo + "-" + datetime.now().strftime("%Y%m%d-%H%M%S")
        codigo, n = base, 1
        while self.con.execute("SELECT 1 FROM analisis WHERE codigo = ?", (codigo,)).fetchone():
            n += 1
            codigo = f"{base}-{n}"
        return codigo

    def guardar_analisis(self, datos, hallazgos):
        columnas = list(datos.keys())
        cur = self.con.execute(
            f"INSERT INTO analisis ({', '.join(columnas)}) VALUES ({', '.join('?' * len(columnas))})",
            [datos[c] for c in columnas])
        analisis_id = cur.lastrowid
        self._insertar_hallazgos(analisis_id, hallazgos)
        self.registrar(analisis_id, datos.get("usuario", ""), "Análisis", datos.get("resultado", ""))
        self.con.commit()
        return analisis_id

    def reemplazar_analisis(self, analisis_id, datos, hallazgos, usuario):
        asignaciones = ", ".join(f"{c} = ?" for c in datos)
        self.con.execute(f"UPDATE analisis SET {asignaciones} WHERE id = ?", list(datos.values()) + [analisis_id])
        self.con.execute("DELETE FROM hallazgos WHERE analisis_id = ?", (analisis_id,))
        self._insertar_hallazgos(analisis_id, hallazgos)
        self.registrar(analisis_id, usuario, "Reanálisis", datos.get("resultado", ""))
        self.con.commit()

    def _insertar_hallazgos(self, analisis_id, hallazgos):
        for h in hallazgos:
            valores = dict(h)
            valores["caja"] = json.dumps(list(h["caja"])) if h.get("caja") else ""
            valores["cajas"] = json.dumps([[round(float(v), 5) for v in c] for c in h["cajas"]]) if h.get("cajas") else ""
            valores.setdefault("validacion", "Pendiente")
            valores.setdefault("comentario", "")
            self.con.execute(
                f"INSERT INTO hallazgos (analisis_id, {', '.join(CAMPOS_HALLAZGO)}) VALUES (?, {', '.join('?' * len(CAMPOS_HALLAZGO))})",
                [analisis_id] + [valores.get(c, "") for c in CAMPOS_HALLAZGO])

    def analisis(self, filtro=""):
        sql = ("SELECT a.*, p.nombre AS proyecto, l.nombre AS lista FROM analisis a "
               "LEFT JOIN proyectos p ON p.id = a.proyecto_id LEFT JOIN listas l ON l.id = a.lista_id")
        params = ()
        if filtro:
            sql += (" WHERE a.codigo LIKE ? OR a.archivo_nombre LIKE ? OR a.numero_declarado LIKE ? OR a.numero_plano LIKE ?"
                    " OR p.nombre LIKE ? OR a.lote LIKE ?")
            params = (f"%{filtro}%",) * 6
        return self._filas(sql + " ORDER BY a.id DESC", params)

    def obtener_analisis(self, analisis_id):
        filas = self._filas("SELECT a.*, p.nombre AS proyecto, l.nombre AS lista FROM analisis a "
                            "LEFT JOIN proyectos p ON p.id = a.proyecto_id LEFT JOIN listas l ON l.id = a.lista_id WHERE a.id = ?",
                            (analisis_id,))
        if not filas:
            return None
        a = filas[0]
        for campo, defecto in (("datos_rotulo", {}), ("capas", []), ("advertencias", [])):
            try:
                a[campo] = json.loads(a[campo] or json.dumps(defecto))
            except ValueError:
                a[campo] = defecto
        return a

    def analisis_del_lote(self, lote):
        return self._filas("SELECT * FROM analisis WHERE lote = ? AND tipo != 'juego' ORDER BY archivo_nombre", (lote,))

    def hallazgos(self, analisis_id):
        filas = self._filas("SELECT * FROM hallazgos WHERE analisis_id = ? ORDER BY numero", (analisis_id,))
        for f in filas:
            f["caja"] = tuple(json.loads(f["caja"])) if f["caja"] else None
            try:
                f["cajas"] = [tuple(c) for c in json.loads(f.get("cajas") or "[]")]
            except ValueError:
                f["cajas"] = []
            f["severidad"] = f["prioridad"]  # compatibilidad con código de la versión 1
        return filas

    def validar(self, hallazgo_id, validacion, comentario, usuario):
        fila = self.con.execute("SELECT analisis_id, numero FROM hallazgos WHERE id = ?", (hallazgo_id,)).fetchone()
        self.con.execute("UPDATE hallazgos SET validacion=?, comentario=?, validado_por=?, fecha_validacion=? WHERE id=?",
                         (validacion, comentario, usuario, ahora(), hallazgo_id))
        self.registrar(fila["analisis_id"], usuario, "Validación", f"Hallazgo {fila['numero']}: {validacion}"
                       + (f" — {comentario}" if comentario else ""))
        self.con.commit()
        return fila["analisis_id"]

    def _actualizar_conteo(self, analisis_id):
        from .modelos import resumen
        texto, c = resumen(self.hallazgos(analisis_id))
        self.con.execute("UPDATE analisis SET resultado=?, puntaje=NULL, altas=?, medias=?, bajas=?, no_verificables=?, no_aplica=?,"
                         " criticos=?, mayores=?, menores=? WHERE id=?",
                         (texto, c["Alta"], c["Media"], c["Baja"], c["No verificable"], c["No aplica"],
                          c["Alta"], c["Media"], c["Baja"], analisis_id))
        return texto, c

    def actualizar_resumen(self, analisis_id):
        resultado = self._actualizar_conteo(analisis_id)
        self.con.commit()
        return resultado

    def cambiar_estado(self, analisis_id, estado, comentario, usuario):
        self.con.execute("UPDATE analisis SET estado = ?, comentario = ? WHERE id = ?", (estado, comentario, analisis_id))
        self.registrar(analisis_id, usuario, "Estado", estado + (f" — {comentario}" if comentario else ""))
        self.con.commit()

    def eliminar_analisis(self, analisis_id):
        self.con.execute("DELETE FROM analisis WHERE id = ?", (analisis_id,))
        self.con.execute("DELETE FROM historial WHERE analisis_id = ?", (analisis_id,))
        self.con.commit()

    def registrar(self, analisis_id, usuario, accion, detalle):
        self.con.execute("INSERT INTO historial (analisis_id, fecha, usuario, accion, detalle) VALUES (?, ?, ?, ?, ?)",
                         (analisis_id, ahora(), usuario, accion, detalle))

    def historial(self, analisis_id):
        return self._filas("SELECT * FROM historial WHERE analisis_id = ? ORDER BY id DESC", (analisis_id,))

    def versiones(self, numero, excluir_id=None):
        if not numero:
            return []
        return self._filas("SELECT id, codigo, fecha, revision_declarada, resultado, archivo_nombre, altas, medias, bajas FROM analisis "
                           "WHERE (numero_plano = ? OR numero_declarado = ?) AND id != ? AND tipo != 'juego' ORDER BY id DESC",
                           (numero, numero, excluir_id or 0))

    def anterior(self, numero, archivo_nombre, excluir_id=None):
        """Análisis previo del mismo número de plano con otro archivo (otra revisión)."""
        for v in self.versiones(numero, excluir_id):
            if v["archivo_nombre"] != archivo_nombre:
                return self.obtener_analisis(v["id"])
        return None

    def pendientes_por_analisis(self):
        """{id del análisis: hallazgos pendientes de validar} (sin contar los no verificables)."""
        return {r[0]: r[1] for r in self.con.execute(
            "SELECT analisis_id, COUNT(*) FROM hallazgos WHERE resultado = 'Hallazgo' AND validacion = 'Pendiente' "
            "GROUP BY analisis_id")}

    def estadisticas(self):
        fila = self.con.execute(
            "SELECT COUNT(*) total, SUM(estado = 'Pendiente de validación') pendientes, SUM(altas > 0) con_altas,"
            " SUM(altas + medias + bajas) hallazgos FROM analisis WHERE tipo != 'juego'").fetchone()
        validacion = self.con.execute(
            "SELECT SUM(validacion = 'Confirmado') confirmados, SUM(validacion = 'Descartado') descartados,"
            " SUM(validacion = 'Pendiente' AND resultado = 'Hallazgo') pendientes_h FROM hallazgos").fetchone()
        return dict(fila) | dict(validacion)

    def metricas_criterios(self):
        """Por criterio: hallazgos emitidos, confirmados, descartados, requieren datos y pendientes (aprendizaje del piloto)."""
        return self._filas(
            "SELECT criterio_codigo AS codigo, MAX(criterio) AS criterio, COUNT(*) AS total,"
            " SUM(validacion = 'Confirmado') AS confirmados, SUM(validacion = 'Descartado') AS descartados,"
            " SUM(validacion = 'Requiere datos') AS requiere_datos, SUM(validacion = 'Pendiente') AS pendientes"
            " FROM hallazgos WHERE resultado = 'Hallazgo' GROUP BY criterio_codigo ORDER BY criterio_codigo")

    def validados(self):
        """Hallazgos con decisión del revisor (para exportar decisiones y criterios candidatos)."""
        return self._filas(
            "SELECT h.*, a.codigo AS analisis_codigo, a.archivo_nombre, a.numero_plano, a.revision_declarada FROM hallazgos h"
            " JOIN analisis a ON a.id = h.analisis_id WHERE h.validacion != 'Pendiente' ORDER BY h.fecha_validacion")

    # ---------------------------------------------------------- base de verdad (revisión independiente del senior)
    def guardar_verdad(self, filas, archivo=""):
        for f in filas:
            self.con.execute(
                "INSERT INTO base_verdad (numero_plano, hoja, criterio_codigo, resultado, descripcion, zona, autor, fecha, archivo)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (f["numero_plano"], int(f.get("hoja") or 0), f["criterio_codigo"], f["resultado"], f.get("descripcion", ""),
                 f.get("zona", ""), f.get("autor", ""), f.get("fecha") or ahora(), archivo))
        self.con.commit()

    def borrar_verdad(self, numero_plano=None):
        if numero_plano:
            self.con.execute("DELETE FROM base_verdad WHERE numero_plano = ?", (numero_plano,))
        else:
            self.con.execute("DELETE FROM base_verdad")
        self.con.commit()

    def verdad(self, numero_plano=None):
        if numero_plano:
            return self._filas("SELECT * FROM base_verdad WHERE numero_plano = ? ORDER BY criterio_codigo", (numero_plano,))
        return self._filas("SELECT * FROM base_verdad ORDER BY numero_plano, criterio_codigo")
