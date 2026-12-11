# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Identidad visual: colores institucionales del Canal de Panama y hoja de
estilos Qt.

Los colores estan tomados de la imagen de referencia del diseno
(assets/referencia_diseno.png), muestreados directamente sobre ella.

Los colores de las TRAYECTORIAS no se definen aqui: los reparte
processing/buques.py, que ya paso el validador de paletas para separacion
entre parejas y contraste. La identidad institucional viste la ventana; los
datos conservan su codigo de color propio.
"""

from PySide6 import QtGui, QtWidgets

# --- Colores institucionales ------------------------------------------------

AZUL_PROFUNDO = "#013363"      # cabecera, pestana activa
AZUL_PROFUNDO_2 = "#01254A"    # presionado
AZUL = "#1266B5"               # acento principal
AZUL_HOVER = "#0E5799"
AZUL_CLARO = "#E3EDF7"         # seleccion suave
AZUL_MUY_CLARO = "#F2F7FC"
FONDO = "#EBF0F5"              # fondo de la ventana
TARJETA = "#FFFFFF"
BORDE = "#DCE5EE"
BORDE_SUAVE = "#E9EFF3"
ROJO = "#B21A38"               # acento institucional / accion principal
ROJO_HOVER = "#96162F"
ROJO_CLARO = "#FDEEF1"
TEXTO = "#16283D"
TEXTO_SEC = "#5C6B7A"
TEXTO_TENUE = "#8A97A6"
VERDE = "#1B8A5A"
AMBAR = "#B4761A"

# Superficie del mapa: la misma que usaba la version anterior, para que el
# contraste de las trayectorias siga siendo el validado.
SUPERFICIE_MAPA = "#FCFCFB"

FUENTE = "Segoe UI"


def aplicar(app: QtWidgets.QApplication):
    """Aplica fuente, paleta y hoja de estilos a toda la aplicacion."""
    app.setStyle("Fusion")
    # El backend offscreen no descubre por sí solo todas las fuentes Windows.
    import os
    for name in ('segoeui.ttf', 'segoeuib.ttf', 'seguisb.ttf', 'seguisym.ttf'):
        path = os.path.join(os.environ.get('WINDIR','C:/Windows'),'Fonts',name)
        if os.path.isfile(path):
            QtGui.QFontDatabase.addApplicationFont(path)

    fuente = QtGui.QFont(FUENTE, 9)
    fuente.setStyleStrategy(QtGui.QFont.PreferAntialias)
    app.setFont(fuente)

    paleta = QtGui.QPalette()
    paleta.setColor(QtGui.QPalette.Window, QtGui.QColor(FONDO))
    paleta.setColor(QtGui.QPalette.WindowText, QtGui.QColor(TEXTO))
    paleta.setColor(QtGui.QPalette.Base, QtGui.QColor(TARJETA))
    paleta.setColor(QtGui.QPalette.AlternateBase, QtGui.QColor(AZUL_MUY_CLARO))
    paleta.setColor(QtGui.QPalette.Text, QtGui.QColor(TEXTO))
    paleta.setColor(QtGui.QPalette.Button, QtGui.QColor(TARJETA))
    paleta.setColor(QtGui.QPalette.ButtonText, QtGui.QColor(TEXTO))
    paleta.setColor(QtGui.QPalette.Highlight, QtGui.QColor(AZUL))
    paleta.setColor(QtGui.QPalette.HighlightedText, QtGui.QColor("#FFFFFF"))
    paleta.setColor(QtGui.QPalette.ToolTipBase, QtGui.QColor("#FFFFFF"))
    paleta.setColor(QtGui.QPalette.ToolTipText, QtGui.QColor(TEXTO))
    app.setPalette(paleta)

    app.setStyleSheet(HOJA)


HOJA = """
QWidget {
    color: %(TEXTO)s;
}
QMainWindow, QDialog {
    background: %(FONDO)s;
}

/* ----- Tarjetas con titulo numerado ----- */
QGroupBox#tarjeta {
    background: %(TARJETA)s;
    border: 1px solid %(BORDE)s;
    border-radius: 8px;
    margin-top: 16px;
    padding: 10px 12px 12px 12px;
    font-weight: 600;
}
QGroupBox#tarjeta::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    top: 2px;
    padding: 0 4px;
    color: %(AZUL_PROFUNDO)s;
    font-size: 11px;
    font-weight: 700;
}
QFrame#tarjeta {
    background: %(TARJETA)s;
    border: 1px solid %(BORDE)s;
    border-radius: 8px;
}
QFrame#separador {
    background: %(BORDE)s;
    max-height: 1px;
    border: none;
}

/* ----- Cabecera institucional ----- */
QFrame#cabecera {
    background: %(AZUL_PROFUNDO)s;
    border: none;
}
QLabel#tituloApp {
    color: #FFFFFF;
    font-size: 19px;
    font-weight: 700;
}
QLabel#subtituloApp {
    color: #BBD0E6;
    font-size: 11px;
}
QLabel#separadorCabecera {
    color: #3B6390;
    font-size: 20px;
}
QToolButton#accionCabecera {
    background: transparent;
    border: none;
    border-radius: 15px;
    padding: 4px;
    color: #CFE0F0;
}
QToolButton#accionCabecera:hover {
    background: #124A81;
}

/* ----- Botones ----- */
QPushButton {
    background: %(TARJETA)s;
    border: 1px solid %(BORDE)s;
    border-radius: 6px;
    padding: 7px 14px;
    color: %(TEXTO)s;
}
QPushButton:hover  { background: %(AZUL_MUY_CLARO)s; border-color: #C3D3E4; }
QPushButton:pressed{ background: %(AZUL_CLARO)s; }
QPushButton:disabled { color: %(TEXTO_TENUE)s; background: #F6F8FA;
                       border-color: %(BORDE_SUAVE)s; }

QPushButton#primario {
    background: %(ROJO)s; color: #FFFFFF; border: none; font-weight: 600;
    padding: 9px 20px;
}
QPushButton#primario:hover   { background: %(ROJO_HOVER)s; }
QPushButton#primario:disabled{ background: #D8A3AF; color: #FFF0F3; }

QPushButton#azul {
    background: %(AZUL)s; color: #FFFFFF; border: none; font-weight: 600;
}
QPushButton#azul:hover    { background: %(AZUL_HOVER)s; }
QPushButton#azul:disabled { background: #A8C4DD; color: #EEF5FB; }

QPushButton#peligro {
    color: %(ROJO)s; border: 1px solid #EFC6CF; background: %(TARJETA)s;
}
QPushButton#peligro:hover { background: %(ROJO_CLARO)s; }

/* ----- Campos ----- */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateTimeEdit, QPlainTextEdit {
    background: %(TARJETA)s;
    border: 1px solid %(BORDE)s;
    border-radius: 6px;
    padding: 5px 8px;
    selection-background-color: %(AZUL)s;
    selection-color: #FFFFFF;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDateTimeEdit:focus {
    border-color: %(AZUL)s;
}
QLineEdit:disabled, QComboBox:disabled { background: #F6F8FA;
                                         color: %(TEXTO_TENUE)s; }
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView {
    background: %(TARJETA)s;
    border: 1px solid %(BORDE)s;
    selection-background-color: %(AZUL_CLARO)s;
    selection-color: %(TEXTO)s;
    outline: none;
}
QCheckBox, QRadioButton { spacing: 7px; }
QCheckBox::indicator, QRadioButton::indicator { width: 15px; height: 15px; }
QCheckBox::indicator:unchecked {
    border: 1px solid #B9C7D6; border-radius: 3px; background: #FFFFFF;
}
QCheckBox::indicator:checked {
    border: 1px solid %(AZUL)s; border-radius: 3px; background: %(AZUL)s;
}
QRadioButton::indicator:unchecked {
    border: 1px solid #B9C7D6; border-radius: 8px; background: #FFFFFF;
}
QRadioButton::indicator:checked {
    border: 4px solid %(AZUL)s; border-radius: 8px; background: #FFFFFF;
}

/* ----- Pestanas ----- */
QTabWidget::pane {
    border: 1px solid %(BORDE)s;
    border-radius: 8px;
    background: %(TARJETA)s;
    top: -1px;
}
QTabBar::tab {
    background: transparent;
    color: %(TEXTO_SEC)s;
    padding: 9px 18px;
    margin-right: 3px;
    border: 1px solid transparent;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: 600;
}
QTabBar::tab:hover:!selected { background: #E1EAF3; color: %(AZUL_PROFUNDO)s; }
QTabBar::tab:selected {
    background: %(AZUL_PROFUNDO)s;
    color: #FFFFFF;
}

/* ----- Tablas ----- */
QTableView {
    background: %(TARJETA)s;
    alternate-background-color: #F7FAFD;
    gridline-color: #EDF2F7;
    border: none;
    selection-background-color: %(AZUL_CLARO)s;
    selection-color: %(TEXTO)s;
}
QHeaderView::section {
    background: #F3F7FB;
    color: %(AZUL_PROFUNDO)s;
    border: none;
    border-right: 1px solid %(BORDE_SUAVE)s;
    border-bottom: 1px solid %(BORDE)s;
    padding: 7px 8px;
    font-weight: 600;
}
QHeaderView::section:hover { background: %(AZUL_CLARO)s; }
QTableView QTableCornerButton::section { background: #F3F7FB; border: none; }

/* ----- Listas ----- */
QListWidget, QListView {
    background: %(TARJETA)s;
    border: 1px solid %(BORDE)s;
    border-radius: 6px;
    outline: none;
    padding: 2px;
}
QListWidget::item { padding: 5px 6px; border-radius: 4px; }
QListWidget::item:hover    { background: %(AZUL_MUY_CLARO)s; }
QListWidget::item:selected { background: %(AZUL_CLARO)s; color: %(TEXTO)s; }

/* ----- Barras ----- */
QProgressBar {
    border: 1px solid %(BORDE)s; border-radius: 6px;
    background: #F1F5F9; height: 16px; text-align: center;
    color: %(TEXTO)s; font-weight: 600;
}
QProgressBar::chunk { background: %(AZUL)s; border-radius: 5px; }

QSlider::groove:horizontal {
    height: 5px; background: #D6E1EC; border-radius: 3px;
}
QSlider::sub-page:horizontal { background: %(AZUL)s; border-radius: 3px; }
QSlider::handle:horizontal {
    background: #FFFFFF; border: 2px solid %(AZUL)s;
    width: 13px; height: 13px; margin: -5px 0; border-radius: 8px;
}
QSlider::handle:horizontal:hover { border-color: %(AZUL_PROFUNDO)s; }

QScrollBar:vertical {
    background: transparent; width: 11px; margin: 0;
}
QScrollBar::handle:vertical {
    background: #C4D2E0; border-radius: 5px; min-height: 28px;
}
QScrollBar::handle:vertical:hover { background: #A9BCCF; }
QScrollBar:horizontal { background: transparent; height: 11px; }
QScrollBar::handle:horizontal {
    background: #C4D2E0; border-radius: 5px; min-width: 28px;
}
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }

/* ----- Barra de estado ----- */
QStatusBar {
    background: %(TARJETA)s;
    border-top: 1px solid %(BORDE)s;
    color: %(TEXTO_SEC)s;
}
QStatusBar::item { border: none; }

QToolTip {
    background: %(AZUL_PROFUNDO)s; color: #FFFFFF;
    border: none; padding: 5px 8px; border-radius: 4px;
}
""" % {
    "TEXTO": TEXTO, "TEXTO_SEC": TEXTO_SEC, "TEXTO_TENUE": TEXTO_TENUE,
    "FONDO": FONDO, "TARJETA": TARJETA, "BORDE": BORDE,
    "BORDE_SUAVE": BORDE_SUAVE, "AZUL": AZUL, "AZUL_HOVER": AZUL_HOVER,
    "AZUL_CLARO": AZUL_CLARO, "AZUL_MUY_CLARO": AZUL_MUY_CLARO,
    "AZUL_PROFUNDO": AZUL_PROFUNDO, "ROJO": ROJO, "ROJO_HOVER": ROJO_HOVER,
    "ROJO_CLARO": ROJO_CLARO,
}
