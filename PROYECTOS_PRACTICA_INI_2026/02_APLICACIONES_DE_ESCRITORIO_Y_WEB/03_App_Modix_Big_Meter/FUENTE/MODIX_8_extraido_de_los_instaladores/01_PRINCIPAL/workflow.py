"""Preparación y laminado nativos integrados con el motor del Control Center."""
import json,os,shutil,zipfile,secrets,math
from pathlib import Path
import numpy as np
from PyQt5 import QtWidgets as W,QtCore as C
import pyqtgraph.opengl as gl
from pyqtgraph import Vector
import server
from modix_core import transform_vertex,export_stl,validate_scene,safe_filename
from ui_theme import button,label

class Preparation(W.QWidget):
    def __init__(self,owner):
        super().__init__();self.owner=owner;self.items=[]
        layout=W.QVBoxLayout(self);layout.addWidget(label('Preparar placa','title'));layout.addWidget(label('Importa STL, OBJ o 3MF. Transforma, duplica y organiza las piezas antes de laminar.','muted'))
        bar=W.QHBoxLayout()
        for text,fn in [('Añadir modelos',self.add),('Duplicar',self.duplicate),('Eliminar',self.remove),('Distribuir',self.arrange),('Abrir proyecto',self.load_project),('Guardar proyecto',self.save_project),('Exportar STL',self.export)]:bar.addWidget(button(text,fn,text=='Añadir modelos'))
        layout.addLayout(bar);sp=W.QSplitter();layout.addWidget(sp,1)
        self.list=W.QListWidget();self.list.setMinimumWidth(170);self.list.currentRowChanged.connect(self.select);sp.addWidget(self.list)
        self.view=gl.GLViewWidget();self.view.setBackgroundColor('#140f16');sp.addWidget(self.view)
        self.grid=grid=gl.GLGridItem();x,y=server.CFG['plate'][:2];grid.setSize(x,y);grid.setSpacing(100,100);grid.translate(x/2,y/2,0);self.view.addItem(grid);self.view.opts['center']=Vector(x/2,y/2,0);self.view.setCameraPosition(distance=max(x,y)*1.65,elevation=45,azimuth=-60)
        editor=W.QWidget();form=W.QFormLayout(editor);form.addRow(label('Transformar pieza','section'));self.fields={}
        for key,title,value in [('pos','Posición XYZ (mm)',0),('rot','Rotación XYZ (°)',0),('scale','Escala XYZ',1)]:
            row=W.QHBoxLayout();fields=[]
            for axis in 'XYZ':
                s=W.QDoubleSpinBox();s.setRange(.001 if key=='scale' else -10000,10000);s.setDecimals(3);s.setValue(value);row.addWidget(label(axis));row.addWidget(s);fields.append(s)
            self.fields[key]=fields;form.addRow(title,row)
        form.addRow(button('Aplicar transformación',self.transform,True));form.addRow(button('Apoyar sobre la placa',self.ground));self.bounds=label('Selecciona una pieza','muted');self.bounds.setWordWrap(True);form.addRow(self.bounds);sp.addWidget(editor);sp.setSizes([180,700,360])
        self.issues=label('Sin modelos cargados','muted');self.issues.setWordWrap(True);layout.addWidget(self.issues)
    def current(self):
        i=self.list.currentRow();return server.OBJECTS[i] if 0<=i<len(server.OBJECTS) else None
    def refresh(self):
        x,y=server.CFG['plate'][:2];self.grid.resetTransform();self.grid.setSize(x,y);self.grid.setSpacing(100,100);self.grid.translate(x/2,y/2,0)
        index=self.list.currentRow();self.list.blockSignals(True);self.list.clear()
        for o in server.OBJECTS:self.list.addItem(o['name'])
        self.list.setCurrentRow(min(max(index,0),len(server.OBJECTS)-1));self.list.blockSignals(False);self.select(self.list.currentRow())
        for item in self.items:self.view.removeItem(item)
        self.items=[]
        for o in server.OBJECTS:
            faces=[]
            for raw in o['preview']:
                faces.append([transform_vertex(raw[i:i+3],o) for i in (0,3,6)])
            item=gl.GLMeshItem(vertexes=np.asarray(faces,dtype=np.float32),smooth=False,drawEdges=True,edgeColor=(1,.48,.63,.35),color=(.92,.12,.28,.8),shader='shaded',glOptions='opaque');self.view.addItem(item);self.items.append(item)
        issues=validate_scene(server.OBJECTS,server.CFG['plate']);self.issues.setText(' · '.join(issues) if issues else f"{len(server.OBJECTS)} piezas · Placa {server.CFG['plate']} mm · Revisa el perfil antes de laminar")
    def select(self,index):
        o=self.current()
        if not o:return
        for key,fields in self.fields.items():
            for f,v in zip(fields,o[key]):f.setValue(v)
        a,b=server.transformed_bounds(o);self.bounds.setText(o['name']+'\nDimensiones: '+' × '.join(f'{b[i]-a[i]:.2f}' for i in range(3))+' mm')
    def add(self):
        paths,_=W.QFileDialog.getOpenFileNames(self,'Importar modelos','','Modelos (*.stl *.obj *.3mf)')
        if not paths:return
        def work():
            models=[]
            for path in paths:
                src=Path(path);dest=server.UPLOADS/(secrets.token_hex(6)+'_'+safe_filename(src.name));shutil.copy2(src,dest);models.append(server.create_model(dest,src.name))
            return models
        def done(models,err):
            if err:self.owner.msg(str(err));return
            server.OBJECTS.extend(models);self.refresh()
        self.owner.run_bg(work,done)
    def duplicate(self):
        o=self.current()
        if o:server.OBJECTS.append({**o,'id':secrets.token_hex(6),'name':o['name']+' copia','pos':[o['pos'][0]+12,o['pos'][1]+12,o['pos'][2]],'rot':o['rot'][:],'scale':o['scale'][:]});self.refresh()
    def remove(self):
        o=self.current()
        if o:server.OBJECTS.remove(o);self.refresh()
    def transform(self):
        o=self.current()
        if o:
            for key,fields in self.fields.items():o[key]=[f.value() for f in fields]
            self.refresh()
    def ground(self):
        o=self.current()
        if o:a,b=server.transformed_bounds(o);o['pos'][2]-=a[2];self.refresh()
    def arrange(self):
        x=y=10;row=0
        for o in server.OBJECTS:
            a,b=server.transformed_bounds({**o,'pos':[0,0,0]});w=b[0]-a[0];h=b[1]-a[1]
            if x+w+10>server.CFG['plate'][0]:x=10;y+=row+10;row=0
            o['pos']=[x-a[0],y-a[1],-a[2]];x+=w+10;row=max(row,h)
        self.refresh()
    def export(self):
        problems=validate_scene(server.OBJECTS,server.CFG['plate'])
        if problems:self.owner.msg('; '.join(problems));return
        path,_=W.QFileDialog.getSaveFileName(self,'Exportar placa','placa_modix.stl','STL (*.stl)')
        if path:self.owner.run_bg(lambda:export_stl(server.OBJECTS,path),lambda _,e:self.owner.msg(str(e) if e else 'STL exportado'))
    def save_project(self):
        if not server.OBJECTS:self.owner.msg('Añade modelos primero');return
        path,_=W.QFileDialog.getSaveFileName(self,'Guardar proyecto','proyecto.modixproj','MODIX (*.modixproj)')
        if not path:return
        try:
            manifest={'version':1,'plate':server.CFG['plate'],'objects':[]}
            with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
                for o in server.OBJECTS:
                    arc='models/'+o['id']+Path(o['path']).suffix;z.write(o['path'],arc);manifest['objects'].append({k:v for k,v in o.items() if k not in ('path','preview')}|{'arc':arc})
                z.writestr('manifest.json',json.dumps(manifest))
            self.owner.msg('Proyecto guardado')
        except Exception as e:self.owner.msg(str(e))
    def load_project(self):
        path,_=W.QFileDialog.getOpenFileName(self,'Abrir proyecto','','MODIX (*.modixproj)')
        if not path:return
        def work():
            objects=[]
            with zipfile.ZipFile(path) as z:
                if sum(i.file_size for i in z.infolist())>700*1024**2:raise ValueError('Proyecto demasiado grande')
                data=json.loads(z.read('manifest.json'));saved=data.get('objects',[])
                if len(saved)>100:raise ValueError('Máximo 100 objetos')
                plate=data.get('plate')
                if not isinstance(plate,list) or len(plate)!=3 or not all(isinstance(v,(int,float)) and math.isfinite(v) and 1<=v<=5000 for v in plate):raise ValueError('Placa inválida')
                for entry in saved:
                    arc=entry['arc'];ext=Path(arc).suffix.lower()
                    if not arc.startswith('models/') or ext not in ('.stl','.obj','.3mf'):raise ValueError('Modelo inválido')
                    dest=server.UPLOADS/(secrets.token_hex(6)+ext);dest.write_bytes(z.read(arc));o=server.create_model(dest,entry['name'])
                    for key in ('pos','rot','scale'):
                        vals=entry[key]
                        if len(vals)!=3 or not all(isinstance(v,(int,float)) and math.isfinite(v) and abs(v)<10000 for v in vals):raise ValueError('Transformación inválida')
                        o[key]=vals
                    objects.append(o)
            return objects,plate
        def done(result,error):
            if error:self.owner.msg(str(error));return
            objects,plate=result;server.OBJECTS[:]=objects;server.changed_settings({'plate':plate,'plate_confirmed':False,'plate_source':'Proyecto importado; pendiente de confirmar'});self.refresh()
        self.owner.run_bg(work,done)

class Slicing(W.QWidget):
    def __init__(self,owner):
        super().__init__();self.owner=owner;v=W.QVBoxLayout(self);v.addWidget(label('Laminar y cargar el resultado','title'));v.addWidget(label('Usa el motor instalado y el perfil calibrado de tu Modix. El resultado se abre en el monitor 3D nativo.','muted'));form=W.QFormLayout();v.addLayout(form)
        self.engine=W.QComboBox();self.engine.addItems(['PrusaSlicer','CuraEngine']);self.engine.setCurrentText(server.CFG['slicer']);form.addRow('Motor',self.engine);self.fields={}
        for key,title,filter in [('slicer_exe','Ejecutable del motor','Ejecutable (*.exe)'),('slicer_profile','Perfil PrusaSlicer','Perfil (*.ini)'),('cura_machine','Máquina Cura','Definición (*.json)'),('cura_extruder','Extrusor Cura','Definición (*.json)')]:
            row=W.QHBoxLayout();entry=W.QLineEdit(server.CFG.get(key,''));row.addWidget(entry,1)
            def browse(checked=False,e=entry,f=filter):
                path,_=W.QFileDialog.getOpenFileName(self,'Seleccionar archivo','',f)
                if path:e.setText(path)
            row.addWidget(button('Examinar…',browse));form.addRow(title,row);self.fields[key]=entry
        self.numbers={}
        for key,title,low,high,step in [('layer_height','Altura de capa (mm)',.05,1.5,.05),('infill','Relleno (%)',0,100,1),('perimeters','Perímetros',1,15,1),('brim','Brim (mm)',0,25,.5)]:
            s=W.QDoubleSpinBox();s.setRange(low,high);s.setSingleStep(step);s.setValue(server.CFG[key]);self.numbers[key]=s;form.addRow(title,s)
        self.supports=W.QCheckBox('Generar soportes');self.supports.setChecked(server.CFG['supports']);form.addRow(self.supports)
        self.start=button('Laminar placa y abrir G-code en el monitor',self.slice,True);v.addWidget(self.start);self.log=W.QPlainTextEdit();self.log.setReadOnly(True);v.addWidget(self.log,1)
    def slice(self):
        try:
            settings={k:e.text().strip() for k,e in self.fields.items()};settings.update({k:e.value() for k,e in self.numbers.items()});settings.update(slicer=self.engine.currentText(),supports=self.supports.isChecked());server.changed_settings(settings)
        except Exception as e:self.owner.msg(str(e));return
        self.start.setEnabled(False);self.log.setPlainText('Laminando…')
        def done(result,error):
            self.start.setEnabled(True);path=server.DATA/'ultimo_laminado.log';self.log.setPlainText(path.read_text(encoding='utf-8')[-30000:] if path.exists() else '')
            if error:self.owner.msg(str(error));self.log.appendPlainText(str(error));return
            self.owner.load(result['path']);self.owner.pages.setCurrentIndex(0);self.owner.nav_buttons[0].setChecked(True)
        self.owner.run_bg(server.slice_job,done)
