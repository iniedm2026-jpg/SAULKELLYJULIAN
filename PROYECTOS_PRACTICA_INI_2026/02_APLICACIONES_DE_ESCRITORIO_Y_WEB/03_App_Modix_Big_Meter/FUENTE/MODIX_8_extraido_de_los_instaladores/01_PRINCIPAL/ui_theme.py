from PyQt5 import QtWidgets as W,QtGui as G
STYLE='''
QWidget{background:#141115;color:#f6edf1;font-family:'Segoe UI';font-size:12px}
QMainWindow,QDialog{background:#141115} QLabel{background:transparent}
QFrame#sidebar{background:#211219;border-right:1px solid #632337} QLabel#brand{color:#ff2433;font-size:31px;font-weight:900;letter-spacing:3px}
QLabel#title{font-size:22px;font-weight:800} QLabel#muted{color:#b49fa9} QLabel#section{color:#ff7278;font-weight:700;letter-spacing:1px}
QFrame#card{background:#211a21;border:1px solid #49303f;border-radius:12px} QLabel#metric{font-size:22px;font-weight:800;color:#fff} QLabel#metricCaption{color:#bd9fae;font-size:10px;font-weight:700}
QPushButton{background:#32212b;color:#fff;border:1px solid #6e354a;border-radius:7px;padding:9px 13px;font-weight:650;min-height:17px}
QPushButton:hover{background:#602035;border-color:#fd3154} QPushButton:pressed{background:#8c1933}
QPushButton[primary="true"]{background:#e51e2b;border-color:#ff4650;color:white} QPushButton:disabled{color:#7f6974;background:#251b21;border-color:#40303a}
QPushButton[nav="true"]{text-align:left;background:transparent;border:none;padding:13px 14px;color:#c2a8b4}
QPushButton[nav="true"]:checked{background:#56192d;color:#fff;border-left:3px solid #ff3155;border-radius:5px}
QLineEdit,QComboBox,QSpinBox,QDoubleSpinBox,QPlainTextEdit,QTextEdit{background:#100e13;color:#f9eaf1;border:1px solid #5e3448;border-radius:5px;padding:7px;selection-background-color:#bc2044}
QComboBox QAbstractItemView{background:#211720;selection-background-color:#9f2140} QCheckBox{spacing:7px;background:transparent} QCheckBox::indicator{width:16px;height:16px;border:1px solid #92506a;border-radius:3px;background:#170f17} QCheckBox::indicator:checked{background:#ed2230;border-color:#ff6068}
QTabWidget::pane{border:1px solid #52303f;background:#1d151d;border-radius:7px} QTabBar::tab{background:#2c1c27;color:#bfa5b2;padding:10px 15px;border-bottom:2px solid transparent} QTabBar::tab:selected{background:#42172a;color:white;border-bottom:2px solid #ef2432}
QGroupBox{border:1px solid #593346;border-radius:9px;margin-top:13px;padding:15px 10px 10px;font-weight:700} QGroupBox::title{subcontrol-origin:margin;left:13px;color:#ff829a}
QHeaderView::section{background:#3b2031;color:#ffb7c9;padding:8px;border:none;border-bottom:1px solid #87405d} QTableWidget,QListWidget{background:#1a131a;border:1px solid #4d2b3e;gridline-color:#432435;alternate-background-color:#261923;selection-background-color:#6b1d3a}
QSlider::groove:horizontal{height:5px;background:#49303e;border-radius:2px} QSlider::sub-page:horizontal{background:#e92235;border-radius:2px} QSlider::handle:horizontal{background:#ff4350;width:15px;margin:-5px 0;border-radius:7px}
QProgressBar{background:#39212f;border:0;border-radius:5px;text-align:center;min-height:17px} QProgressBar::chunk{background:#ed2149;border-radius:5px}
QSplitter::handle{background:#472636} QToolTip{background:#481c31;color:white;border:1px solid #fa466c;padding:6px}
QScrollBar:vertical{background:#1a121a;width:10px} QScrollBar::handle:vertical{background:#65334b;border-radius:4px;min-height:24px} QStatusBar{background:#20121c;color:#e5afc6}
'''
STYLE += """
QWidget{background:#070d17;color:#e5edff;font-family:'Segoe UI';font-size:12px}
QMainWindow,QDialog{background:#050a12} QLabel{background:transparent}
QFrame#sidebar{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #060a13,stop:1 #151326);border-right:1px solid #25334a}
QLabel#brand{color:#ff123e;font-size:49px;font-weight:900;letter-spacing:1px}
QLabel#studioTitle{font-size:25px;font-weight:850} QLabel#partner{font-size:13px;font-weight:750;color:white;padding-left:24px} QLabel#station{color:#a7f7d9;font-size:11px}
QLabel#panelTitle{font-size:14px;font-weight:750;color:#eef3ff} QLabel#muted{color:#9cafd1} QLabel#section{color:#b5d9ff}
QFrame#card{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #121c2e,stop:1 #08111e);border:1px solid #2c3b55;border-radius:13px}
QLabel#metricCaption{color:#b7c7e7;font-size:10px} QLabel#metric{font-size:21px;font-weight:800;color:white}
QPushButton,QToolButton{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #24304a,stop:1 #0e1728);border:1px solid #30415c;border-radius:9px;padding:8px 12px;color:#eef3ff;font-weight:650}
QPushButton:hover,QToolButton:hover{border:1px solid #5584ad;background:#172b43} QPushButton[primary="true"]{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #ff1648,stop:1 #d0002f);border:1px solid #ff4265;color:white}
QToolButton[nav="true"]{background:transparent;border:0;border-radius:10px;padding:7px 3px;font-weight:700} QToolButton[nav="true"]:checked{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #fa0a3d,stop:1 #3b1027);border:1px solid #ff2857;color:white}
QLineEdit,QComboBox,QSpinBox,QDoubleSpinBox,QPlainTextEdit,QTextEdit,QListWidget{background:#080f1b;border:1px solid #2c3d59;color:#e4edff;border-radius:8px;padding:6px;selection-background-color:#a70031}
QComboBox QAbstractItemView{background:#0c1729;selection-background-color:#8c1237} QCheckBox{background:transparent;spacing:7px} QCheckBox::indicator{border:1px solid #b10938;background:#180f1e} QCheckBox::indicator:checked{background:#f30d3e;border-color:#ff3a60}
QTabWidget::pane{background:#070e19;border:1px solid #283b58;border-radius:10px} QTabBar::tab{background:#111c2f;color:#c3d2f4;padding:9px 15px;border-bottom:2px solid transparent} QTabBar::tab:selected{background:#ab0632;color:#fff;border-bottom:2px solid #ff1844}
QLabel#videoSurface{background:#040a13;border:1px solid #1f334c;border-radius:9px;color:#b9c9ef} QSlider::groove:horizontal{background:#25364f;height:5px} QSlider::sub-page:horizontal{background:#f20d41} QSplitter::handle{background:#18273d} QScrollBar:vertical{background:#07101d;width:9px} QScrollBar::handle:vertical{background:#344765;border-radius:4px} QStatusBar{background:#07101b;color:#9eb3d4}
"""
def apply_theme(app):
    app.setStyle('Fusion');app.setStyleSheet(STYLE)
    palette=app.palette();palette.setColor(G.QPalette.Window,G.QColor('#141115'));palette.setColor(G.QPalette.Text,G.QColor('#fff0f5'));palette.setColor(G.QPalette.Base,G.QColor('#171017'));palette.setColor(G.QPalette.Highlight,G.QColor('#bd2247'));palette.setColor(G.QPalette.WindowText,G.QColor('#f9eff4'));app.setPalette(palette)
def button(text,fn=None,primary=False):
    b=W.QPushButton(text);b.setProperty('primary',primary)
    if fn:b.clicked.connect(fn)
    return b
def label(text,name=None):
    l=W.QLabel(text)
    if name:l.setObjectName(name)
    return l
def card():
    f=W.QFrame();f.setObjectName('card');return f
