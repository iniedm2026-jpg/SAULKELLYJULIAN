"""Ajustes y último resultado del ciclo M591 de la estación principal."""
from PyQt5 import QtWidgets as W,QtCore as C
from ui_theme import label

class FilamentPanel(W.QWidget):
    def __init__(self,owner):
        super().__init__();self.owner=owner;v=W.QVBoxLayout(self);v.addWidget(label('Sensor de filamento dinámico','title'))
        self.enabled=W.QCheckBox('Consultar y ajustar M591 automáticamente mientras imprime');self.enabled.setChecked(owner.cfg.value('dynamic_filament_enabled',True,type=bool));v.addWidget(self.enabled)
        form=W.QFormLayout();self.interval=W.QComboBox();self.interval.addItem('Cada 10 segundos',10);self.interval.addItem('Cada 15 segundos',15);self.interval.setCurrentIndex(max(0,self.interval.findData(owner.cfg.value('dynamic_filament_interval',15,type=int))));form.addRow('Frecuencia',self.interval);v.addLayout(form)
        tip=label('Se consulta M591 D0 o D1 según el extrusor real de la herramienta activa. L toma la sensibilidad medida de esa respuesta y E conserva el valor «check every». P7, S1, e0stop/e1stop y R5:800.','muted');tip.setWordWrap(True);v.addWidget(tip)
        note=label('Sin medición nueva, durante una pausa o con un fallo del sensor, se conserva la configuración actual. R5:800 acepta entre 5% y 800% del movimiento esperado: es un margen amplio. Reconfigurar M591 reinicia sus datos de calibración.','muted');note.setWordWrap(True);v.addWidget(note)
        self.status=label('Esperando conexión e impresión','section');self.status.setWordWrap(True);v.addWidget(self.status);self.readings={}
        for drive in (0,1):
            reading=label(f'D{drive}: aún no se ha enviado un ajuste con medición válida.');reading.setWordWrap(True);self.readings[drive]=reading;v.addWidget(reading)
        self.log=W.QPlainTextEdit();self.log.setReadOnly(True);self.log.setMaximumBlockCount(220);self.log.setMinimumHeight(130);v.addWidget(self.log,1);self.previous=None;self.enabled.toggled.connect(self.apply);self.interval.currentIndexChanged.connect(self.apply)
    def apply(self,*args):
        options={'enabled':self.enabled.isChecked(),'interval':self.interval.currentData()};self.owner.cfg.setValue('dynamic_filament_enabled',options['enabled']);self.owner.cfg.setValue('dynamic_filament_interval',options['interval'])
        if self.owner.duet is not None:self.owner.duet.filament_options=options
    def update_report(self,report):
        if not isinstance(report,dict):return
        self.status.setText(report.get('message','Esperando lectura M591'))
        marker=report.get('timestamp')
        if marker==self.previous:return
        self.previous=marker
        if report.get('query'):self.log.appendPlainText('> '+report['query'])
        if report.get('reply'):self.log.appendPlainText(report['reply'])
        if report.get('state')=='sent':
            drive=report['drive'];self.readings[drive].setText(f"D{drive} · L medido: {report['measured_L']:.9g} mm/pulso · E conservado: {report['retained_E']:.9g} mm");self.log.appendPlainText('> '+report['command']+'\n'+report['message'])
        elif report.get('query'):self.log.appendPlainText(report.get('message',''))
