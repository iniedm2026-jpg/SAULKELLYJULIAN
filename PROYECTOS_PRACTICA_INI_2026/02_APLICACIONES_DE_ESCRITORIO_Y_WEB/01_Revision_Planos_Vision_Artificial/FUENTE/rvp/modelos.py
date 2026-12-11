"""Estructuras de datos del análisis.

Vocabulario de la versión 2 (CLAUDE.md §7 del proyecto «Nuevo visor artificial»):
- Prioridad: Alta (puede afectar función, fabricación, montaje o seguridad), Media (dificulta la interpretación),
  Baja (presentación). La prioridad no demuestra que el hallazgo sea correcto.
- Resultado de una verificación: Hallazgo, No verificable, No aplica o Cumple.
- Certeza: Observable, Inferencia o No verificable.
- Validación: Pendiente, Confirmado, Descartado o Requiere datos. Todo hallazgo nace pendiente.
La aplicación no emite dictámenes de conformidad: entrega hallazgos y lo que no pudo verificar.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Optional

PRIORIDADES = ["Alta", "Media", "Baja"]
RESULTADOS = ["Hallazgo", "No verificable", "No aplica", "Cumple"]
CERTEZAS = ["Observable", "Inferencia", "No verificable"]
VALIDACIONES = ["Pendiente", "Confirmado", "Descartado", "Requiere datos"]
NIVELES = ["Automático", "Asistido", "Guarda"]
CLASIFICACIONES = {
    "RP": "Requisito de proyecto (Guía ACP)",
    "AX": "Práctica del anexo de referencia",
    "NA": "Norma aplicable",
    "RT": "Referencia técnica",
    "HP": "Hipótesis pendiente (norma no disponible)",
    "CP": "Criterio del piloto",
    "PP": "Preferencia de presentación",
    "CV": "Criterio interno validado",
}
CATEGORIAS = [
    "A. Identificación",
    "B. Hoja y cajetín",
    "C. Vistas y cortes",
    "D. Escalas",
    "E. Cotas y unidades",
    "F. Tolerancias",
    "G. Soldadura",
    "H. Lista de partes",
    "I. Notas",
    "J. Pintura",
    "K. Hidráulica",
    "L. Revisiones",
    "M. Juego de planos",
    "N. Calidad del texto",
    "Rótulo",
    "Sellos y firmas",
    "Bloque de revisiones",
    "Consistencia",
    "Capas y objetos",
    "Listas y notas",
    "Formato",
    "Contenido",
    "Inteligencia artificial",
]
DISCIPLINAS = ["Diseño de Máquinas", "Arquitectura", "Civil", "Estructural", "Mecánica", "Eléctrica", "Electrónica", "Otra"]
TIPOS_DIBUJO = {"E": "Ensamble / mecanismo", "P": "Partes", "H": "Hidráulico / neumático"}
ESTADOS = ["Pendiente de validación", "Validado", "Cerrado"]

# Equivalencias con la versión 1 (bases de datos existentes)
PRIORIDAD_V1 = {"Crítico": "Alta", "Mayor": "Media", "Menor": "Baja", "Informativo": "Baja"}
RESULTADO_V1 = {"No cumple": "Hallazgo"}

# Caja normalizada: (x0, y0, x1, y1) en fracciones 0..1 del ancho y alto de la hoja (y hacia abajo).
Caja = tuple


@dataclass
class Texto:
    texto: str
    caja: Caja
    altura_mm: float = 0.0
    origen: str = "pdf"  # pdf | ocr | dxf | idw
    norm: str = ""
    fuente: str = ""
    rotacion: float = 0.0  # grados, antihorario
    grupo: str = ""  # objeto de origen (p. ej. «SM20» en un .idw): textos de una misma cota o nota
    vista: str = ""  # nombre de la vista cuando el texto es su etiqueta
    fuera: bool = False  # el texto está fuera del papel (no se imprime)
    palabras: list = field(default_factory=list)  # [(texto, caja)] de una línea del OCR de contraste

    @property
    def cx(self) -> float:
        return (self.caja[0] + self.caja[2]) / 2

    @property
    def cy(self) -> float:
        return (self.caja[1] + self.caja[3]) / 2

    @property
    def alto(self) -> float:
        return self.caja[3] - self.caja[1]


@dataclass
class Hoja:
    numero: int
    ancho_mm: Optional[float]
    alto_mm: Optional[float]
    imagen: str  # ruta del PNG renderizado
    ancho_px: int
    alto_px: int
    textos: list = field(default_factory=list)
    texto_vectorial: bool = False
    rotulo: Optional[Caja] = None
    rotulo_confianza: int = 0
    marco: Optional[Caja] = None
    datos_rotulo: dict = field(default_factory=dict)
    revisiones: list = field(default_factory=list)
    # dónde está la revisión del plano y qué dice (revisiones.ubicar): tabla (aunque esté vacía) y casilla REV.
    espacio_revisiones: dict = field(default_factory=dict)
    # Modelo del plano (versión 2)
    vistas: list = field(default_factory=list)  # [{nombre, tipo, escala, escala_texto, etiqueta, caja, origen}]
    anotaciones: list = field(default_factory=list)  # [{id, tipo, textos, caja, origen}]
    lineas: list = field(default_factory=list)  # [(x0, y0, x1, y1, categoría, grupo)] segmentos rectos normalizados
    circulos: list = field(default_factory=list)  # [(cx, cy, radio/ancho, categoría, grupo)]
    tablas: list = field(default_factory=list)  # [{tipo, titulo, columnas, filas, caja}]
    notas: list = field(default_factory=list)  # [{numero, texto, caja}]
    tolerancias: dict = field(default_factory=dict)  # {tipo, texto, valores, caja}
    simbolos: list = field(default_factory=list)  # [{tipo, caja, confianza, origen}]
    cotas: list = field(default_factory=list)  # [{tipo, valor, prefijo, tol_sup, tol_inf, cantidad, texto, caja}]
    globos: list = field(default_factory=list)  # [{numero, caja}]
    # Lectura de hojas escaneadas (relectura.py)
    imagen_ocr: str = ""  # imagen de mayor resolución usada por el OCR (si difiere de «imagen»)
    capa_ocr: str = ""  # PDF escaneado con capa de texto propia: «usada» o «descartada»
    celdas: list = field(default_factory=list)  # [caja] celdas cerradas por líneas (tablas y cajetín)
    bloques: list = field(default_factory=list)  # [caja] grupos de celdas vecinas
    lectura: dict = field(default_factory=dict)  # resumen de la segunda lectura (celdas, globos, márgenes)
    detecciones: Optional[list] = None  # resultado del detector de símbolos (caché, no se guarda)
    partes: list = field(default_factory=list)  # inventario de partes del plano (partes.py)
    # lectura OCR de la hoja impresa de un PDF con texto vectorial (contraste.py): [Texto] con origen «ocr»; no reemplaza
    # al texto del PDF, sirve para compararlo dato por dato y para leer lo que no está en la capa de texto
    ocr_contraste: list = field(default_factory=list)


@dataclass
class Documento:
    ruta: str
    nombre: str
    tipo: str  # pdf | imagen | dxf | idw
    hojas: list = field(default_factory=list)
    capas: list = field(default_factory=list)  # [{nombre, visible, congelada, entidades, origen}]
    info_dxf: dict = field(default_factory=dict)
    advertencias: list = field(default_factory=list)
    fuentes: list = field(default_factory=list)  # tabla de fuentes del .idw [{nombre, altura_mm, negrita}]
    pdf_generado: str = ""  # PDF reconstruido de un .idw


@dataclass
class Hallazgo:
    criterio_codigo: str
    categoria: str
    criterio: str
    prioridad: str
    resultado: str
    hoja: int = 0  # 0 = documento completo
    evidencia: str = ""
    ubicacion: str = ""
    caja: Optional[Caja] = None
    recomendacion: str = ""
    confianza: int = 80
    origen: str = "Regla"
    validacion: str = "Pendiente"
    comentario: str = ""
    id: Optional[int] = None
    certeza: str = "Observable"
    fundamento: str = ""  # fuente con edición y sección o página
    clasificacion: str = ""  # RP, AX, NA, RT, HP, CP, PP, CV
    consecuencia: str = ""
    aprendizaje: str = ""  # qué aprende el autor con la corrección
    nivel: str = "Automático"
    plano: str = ""  # en el análisis de un juego: plano al que se refiere
    zona: str = ""  # vista, detalle, tabla o zona del plano
    # zonas precisas (cada cota en fracciones, cada abreviatura): se marcan una por una en la hoja; «caja» las abarca
    cajas: list = field(default_factory=list)

    def como_dict(self) -> dict:
        return asdict(self)


def _campo(h, clave, defecto=None):
    return h.get(clave, defecto) if isinstance(h, dict) else getattr(h, clave, defecto)


def conteo(hallazgos) -> dict:
    """Hallazgos activos por prioridad, no verificables y no aplica (sin contar los descartados)."""
    c = {"Alta": 0, "Media": 0, "Baja": 0, "No verificable": 0, "No aplica": 0, "Cumple": 0}
    for h in hallazgos:
        if _campo(h, "validacion") == "Descartado":
            continue
        resultado = _campo(h, "resultado")
        if resultado == "Hallazgo":
            prioridad = _campo(h, "prioridad")
            c[prioridad] = c.get(prioridad, 0) + 1
        elif resultado in c:
            c[resultado] += 1
    return c


def resumen(hallazgos) -> tuple:
    """Texto resumen del análisis y conteo. No es un dictamen de conformidad."""
    c = conteo(hallazgos)
    total = c["Alta"] + c["Media"] + c["Baja"]
    if c["Alta"]:
        texto = "Con hallazgos de prioridad alta"
    elif total:
        texto = "Con hallazgos"
    else:
        texto = "Sin hallazgos detectados"
    return texto, c
