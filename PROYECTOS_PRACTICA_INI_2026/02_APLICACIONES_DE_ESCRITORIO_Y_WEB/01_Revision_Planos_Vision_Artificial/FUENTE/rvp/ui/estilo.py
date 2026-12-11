"""Paleta y hoja de estilos de la interfaz."""
from PySide6.QtGui import QColor

AZUL = "#003E6C"
AZUL_MEDIO = "#0F5C99"
AZUL_CLARO = "#E8F0F8"
FONDO = "#F3F4F6"
BORDE = "#D5D9DE"
TEXTO = "#262626"
TEXTO_SUAVE = "#5F6B76"

COLOR_PRIORIDAD = {"Alta": "#C00000", "Media": "#D9640A", "Baja": "#B38600"}
COLOR_SEVERIDAD = COLOR_PRIORIDAD  # nombre de la versión 1
COLOR_RESULTADO = {"Con hallazgos de prioridad alta": "#C00000", "Con hallazgos": "#B38600", "Sin hallazgos detectados": "#38761D"}
COLOR_HALLAZGO = {"Cumple": "#38761D", "Hallazgo": "#C00000", "No verificable": "#6B6B6B", "No aplica": "#9AA5B1"}
COLOR_VALIDACION = {"Pendiente": "#6B6B6B", "Confirmado": "#C00000", "Descartado": "#38761D", "Requiere datos": "#2F75B5"}
COLOR_CERTEZA = {"Observable": "#262626", "Inferencia": "#7F4F00", "No verificable": "#6B6B6B"}
COLOR_LECTURA = {"Leída": "#38761D", "Leída con dudas": "#D9640A", "No encontrada": "#C00000", "No aplica": "#9AA5B1"}
COLOR_DATO = {"Correcto": "#38761D", "Revisar": "#C00000", "Con dudas": "#D9640A", "Sin dato": "#6B6B6B",
              "No verificable": "#6B6B6B", "Sin comprobaciones": "#9AA5B1"}
# lectura OCR de contraste de cada dato (contraste.py)
COLOR_OCR = {"Coincide": "#38761D", "Parecido": "#7F4F00", "Difiere": "#C00000", "Sin lectura": "#6B6B6B"}
# origen de lo leído: escrito en el plano, extraído del CAD o inferido (OCR, visión o deducción)
COLOR_ORIGEN = {"Escrito": "#262626", "Extraído": "#0F5C99", "Inferido": "#7F4F00"}


def color_origen(origen):
    """Color del origen de un dato por su primera palabra («Inferido (OCR)» → el de «Inferido»)."""
    return COLOR_ORIGEN.get((origen or "").split(" ")[0])


def qcolor(hex_color, alfa=255):
    c = QColor(hex_color)
    c.setAlpha(alfa)
    return c


QSS = f"""
QWidget {{ font-family: 'Segoe UI'; font-size: 10pt; color: {TEXTO}; }}
QMainWindow, QStackedWidget > QWidget {{ background: {FONDO}; }}
#navegacion {{ background: {AZUL}; border: none; outline: none; padding-top: 6px; }}
#navegacion::item {{ color: #DCE6F0; padding: 11px 14px; border-left: 4px solid transparent; }}
#navegacion::item:selected {{ background: #0B4F86; color: white; border-left: 4px solid #6CB4F0; }}
#navegacion::item:hover:!selected {{ background: #08487B; }}
#marca {{ background: {AZUL}; color: white; font-size: 13pt; font-weight: 600; padding: 16px 14px 6px 14px; }}
#marcaSub {{ background: {AZUL}; color: #A9C3DB; font-size: 8.5pt; padding: 0 14px 12px 14px; }}
#titulo {{ font-size: 16pt; font-weight: 600; color: {AZUL}; }}
#subtitulo {{ color: {TEXTO_SUAVE}; }}
#tarjeta {{ background: white; border: 1px solid {BORDE}; border-radius: 8px; }}
#zonaArchivos {{ background: white; border: 2px dashed #9DB4CC; border-radius: 8px; }}
QPushButton {{ background: white; border: 1px solid {AZUL}; color: {AZUL}; border-radius: 6px; padding: 6px 14px; }}
QPushButton:hover {{ background: {AZUL_CLARO}; }}
QPushButton:disabled {{ color: #9AA5B1; border-color: #C5CCD3; background: #F7F8F9; }}
QPushButton[tipo="primario"] {{ background: {AZUL}; color: white; }}
QPushButton[tipo="primario"]:hover {{ background: {AZUL_MEDIO}; }}
QPushButton[tipo="primario"]:disabled {{ background: #9AA5B1; border-color: #9AA5B1; color: white; }}
QPushButton[tipo="peligro"] {{ border-color: #C00000; color: #C00000; }}
QPushButton[tipo="exito"] {{ border-color: #38761D; color: #38761D; }}
QLineEdit, QComboBox, QPlainTextEdit, QSpinBox, QDoubleSpinBox {{
    background: white; border: 1px solid {BORDE}; border-radius: 5px; padding: 4px 6px; }}
QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus {{ border: 1px solid {AZUL_MEDIO}; }}
QTableWidget {{ background: white; border: 1px solid {BORDE}; border-radius: 6px; gridline-color: #EEF0F2;
    selection-background-color: #CFE2F5; selection-color: {TEXTO}; alternate-background-color: #F8FAFC; }}
QHeaderView::section {{ background: {AZUL}; color: white; padding: 5px; border: none; font-weight: 600; }}
QTabWidget::pane {{ border: 1px solid {BORDE}; border-radius: 6px; background: white; top: -1px; }}
QTabBar::tab {{ background: #E4E8EC; padding: 7px 14px; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 2px; }}
QTabBar::tab:selected {{ background: white; color: {AZUL}; font-weight: 600; }}
QGroupBox {{ background: white; border: 1px solid {BORDE}; border-radius: 8px; margin-top: 14px; padding: 12px 10px 10px 10px; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 4px; color: {AZUL}; font-weight: 600; }}
QProgressBar {{ border: 1px solid {BORDE}; border-radius: 5px; background: white; text-align: center; height: 18px; }}
QProgressBar::chunk {{ background: {AZUL_MEDIO}; border-radius: 4px; }}
QStatusBar {{ background: white; color: {TEXTO_SUAVE}; }}
QListWidget#listaArchivos, QListWidget#listaListas {{ background: white; border: 1px solid {BORDE}; border-radius: 6px; }}
QSplitter::handle {{ background: {FONDO}; }}
"""
