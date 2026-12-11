"""Controles Duet, descubrimiento de luces y macros. No asigna pines nuevos."""
from __future__ import annotations
import re,math,time,json
from pathlib import PurePosixPath
from PyQt5 import QtWidgets as W,QtCore as C
from ui_theme import button,label,card
import server

LIGHT_WORDS=re.compile(r'\b(leds?|lights?|lighting|luces|luz|iluminaci[oó]n)\b',re.I)
ACTIVE={'processing','simulating','resuming','pausing','changingTool','cancelling'}
def json_text(data):return json.dumps(data,ensure_ascii=False)
def macro_path(value):
    if not isinstance(value,str) or any(x in value for x in ('"','\n','\r','\x00','\\')):raise ValueError('Nombre de macro inválido')
    if not value.startswith('0:/macros/') or '..' in value.split('/'):raise ValueError('Selecciona una macro de 0:/macros')
    return value
def macro_command(path):return 'M98 P"'+macro_path(path)+'"'
def jog_command(axis,delta,axes,status):
    if status not in ('idle','paused','busy'):raise ValueError('El movimiento manual está disponible en reposo o en pausa')
    if axis not in 'XYZ' or not math.isfinite(delta) or delta==0 or abs(delta)>(10 if axis=='Z' else 100):raise ValueError('Paso de movimiento inválido')
    item=next((a for a in axes if a.get('axis',a.get('letter'))==axis),{})
    if not item.get('homed'):raise ValueError(f'Haz home del eje {axis} antes de moverlo')
    position=item.get('position',item.get('machinePosition'));lo=item.get('min');hi=item.get('max')
    if not all(isinstance(v,(int,float)) and math.isfinite(v) for v in (position,lo,hi)):raise ValueError('Duet no confirmó posición y límites del eje')
    if not lo<=position+delta<=hi:raise ValueError('El movimiento saldría del recorrido configurado en Duet')
    feed=300 if axis=='Z' else 1800
    return f'M120\nG91\nG1 {axis}{delta:g} F{feed}\nM121'

def inspect_machine(duet):
    result={'macros':[],'lights':[],'fans':[],'leds':[],'gpouts':[],'warnings':[]};seen=set()
    def listing(directory,depth=0):
        if depth>3 or len(result['macros'])>=500:return
        offset=0
        for page in range(10):
            response=duet.get('rr_filelist',{'dir':directory,'first':offset},timeout=7).json()
            if response.get('err',0):return
            for entry in response.get('files',[]):
                if not isinstance(entry,dict):continue
                name=entry.get('name','')
                if not name or any(c in name for c in '/\\\r\n"') or name in ('.','..'):continue
                path=directory.rstrip('/')+'/'+name
                if entry.get('type')=='d':listing(path,depth+1)
                elif entry.get('type')=='f' and path not in seen:
                    macro_path(path);seen.add(path);result['macros'].append(path)
            following=response.get('next',0)
            if not isinstance(following,int) or following<=offset:break
            offset=following
    try:listing('0:/macros')
    except Exception as e:result['warnings'].append('Macros: '+str(e))
    for key,dest in [('fans','fans'),('ledStrips','leds'),('state.gpOut','gpouts')]:
        try:result[dest]=duet.model(key,'d99vn') or []
        except Exception as e:result['warnings'].append(key+': '+str(e))
    for i,fan in enumerate(result['fans']):
        if isinstance(fan,dict) and LIGHT_WORDS.search(str(fan.get('name',''))):result['lights'].append({'kind':'fan','index':i,'name':fan['name'],'source':'Nombre informado por Duet'})
    for i,led in enumerate(result['leds']):
        if isinstance(led,dict):result['lights'].append({'kind':'led','index':i,'name':f"Tira LED {i} · {led.get('pin','Duet')}",'source':'ledStrips del firmware','count':int(led.get('maxLeds') or 1),'stopMovement':bool(led.get('stopMovement')),'rgbw':led.get('type')=='NeoPixel_RGBW'})
    try:
        text=duet.download('0:/sys/config.g',timeout=10).decode('utf-8','replace')
        for raw in text.splitlines():
            code,_,comment=raw.partition(';')
            if not re.match(r'^\s*M950\b',code,re.I) or not LIGHT_WORDS.search(comment):continue
            port=re.search(r'\bP\s*(\d+)',code,re.I)
            if not port:continue
            index=int(port[1]);ports=result['gpouts']
            if index<len(ports) and isinstance(ports[index],dict):result['lights'].append({'kind':'gpio','index':index,'name':comment.strip() or f'Luces P{index}','source':'GPIO existente identificado como luces en config.g'})
    except Exception as e:result['warnings'].append('Lectura de config.g: '+str(e))
    return result

def light_command(device,percent,status='idle'):
    if not isinstance(percent,(int,float)) or not math.isfinite(percent) or not 0<=percent<=100:raise ValueError('Brillo entre 0 y 100%')
    index=device.get('index')
    if not isinstance(index,int) or not 0<=index<=255:raise ValueError('Salida no válida')
    if device.get('kind')=='fan':return f'M106 P{index} S{percent/100:.3f}'
    if device.get('kind')=='gpio':return f'M42 P{index} S{percent/100:.3f}'
    if device.get('kind')=='led':
        if device.get('stopMovement') and status in ACTIVE:raise ValueError('Esta tira LED requiere detener movimiento; úsala con la impresora en reposo')
        count=max(1,min(1000,int(device.get('count',1))));brightness=round(percent*255/100)
        return f'M150 E{index} '+('R0 U0 B0 W255' if device.get('rgbw') else 'R255 U255 B255')+f' P{brightness} S{count}'
    raise ValueError('Selecciona una salida de luces detectada en Duet')

class MachineControls(W.QWidget):
    def __init__(self,owner):
        super().__init__();self.owner=owner;self.info={};self.busy=False;v=W.QVBoxLayout(self);v.addWidget(label('Control directo de la Modix','title'));self.readout=label('Conecta Duet para leer herramientas, temperaturas y salidas.','muted');self.readout.setWordWrap(True);v.addWidget(self.readout)
        bar=W.QHBoxLayout();bar.addWidget(button('Leer macros, luces y salidas de Duet',self.discover,True));bar.addWidget(button('Parada de emergencia M112',self.emergency));v.addLayout(bar)
        tabs=W.QTabWidget();v.addWidget(tabs,1);tabs.addTab(self.movement_page(),'Movimiento');tabs.addTab(self.thermal_page(),'Temperaturas y ajuste');tabs.addTab(self.lights_page(),'Luces');tabs.addTab(self.macros_page(),'Macros');tabs.addTab(self.console_page(),'Consola Duet')
        from filament_panel import FilamentPanel
        self.filament=FilamentPanel(owner);tabs.addTab(self.filament,'Sensor de filamento')
    def console_page(self):
        w=W.QWidget();v=W.QVBoxLayout(w);tip=label('Comandos avanzados enviados al Duet desde la estación principal. Revisa el comando y el estado de la máquina antes de enviarlo.','muted');tip.setWordWrap(True);v.addWidget(tip);self.console=W.QPlainTextEdit();self.console.setPlaceholderText('Ejemplo de consulta: M115');self.console.setMaximumHeight(120);v.addWidget(self.console);row=W.QHBoxLayout();row.addWidget(button('Enviar comando…',self.console_send,True));row.addWidget(button('Leer respuesta de Duet',self.console_read));v.addLayout(row);self.console_output=W.QPlainTextEdit();self.console_output.setReadOnly(True);v.addWidget(self.console_output,1);return w
    def console_send(self):
        if not self.connected():return
        code=self.console.toPlainText().strip()
        if not code or len(code.encode('utf-8'))>480 or '\x00' in code:self.owner.msg('Introduce hasta 480 bytes de comandos; usa macros para secuencias largas');return
        if W.QMessageBox.question(self,'Consola Duet',f'¿Enviar este comando a la Modix?\n\n{code}')!=W.QMessageBox.Yes:return
        duet=self.owner.duet
        def work():
            response=duet.gcode(code);data=response.json()
            if isinstance(data,dict) and data.get('err',0):raise RuntimeError('Duet rechazó el comando: '+str(data))
            return json_text(data)
        def done(text,error):self.console_output.appendPlainText('> '+code+'\n'+(str(error) if error else text))
        self.owner.run_bg(work,done)
    def console_read(self):
        if not self.connected():return
        duet=self.owner.duet;self.owner.run_bg(lambda:duet.get('rr_reply',timeout=5).text,lambda text,error:self.console_output.appendPlainText(str(error) if error else text or '(Sin respuesta pendiente)'))
    def connected(self):
        if not self.owner.duet or not self.owner._transport_ok:self.owner.msg('Conecta la impresora primero');return False
        return True
    def send(self,code,message,confirm=False):
        if not self.connected():return
        if confirm and W.QMessageBox.question(self,'Confirmar en la Modix',message)!=W.QMessageBox.Yes:return
        duet=self.owner.duet
        def work():
            response=duet.gcode(code)
            try:
                data=response.json()
                if isinstance(data,dict) and data.get('err',0):raise RuntimeError('Duet rechazó el comando: '+str(data))
            except ValueError:pass
            return True
        self.owner.run_bg(work,lambda _,e:self.owner.msg(str(e) if e else message+' · enviado a Duet'))
    def movement_page(self):
        w=W.QWidget();v=W.QVBoxLayout(w);v.addWidget(label('Movimiento manual: respeta homing y límites informados por Duet.','muted'));self.jog_step=W.QDoubleSpinBox();self.jog_step.setRange(.1,100);self.jog_step.setDecimals(1);self.jog_step.setValue(1);form=W.QFormLayout();form.addRow('Paso XY (mm)',self.jog_step);self.z_step=W.QDoubleSpinBox();self.z_step.setRange(.1,10);self.z_step.setValue(.5);form.addRow('Paso Z (mm)',self.z_step);v.addLayout(form)
        grid=W.QGridLayout()
        for row,axis in enumerate('XYZ'):
            grid.addWidget(label(axis,'section'),row,0)
            for col,direction in [(1,-1),(2,1)]:grid.addWidget(button(axis+(' −' if direction<0 else ' +'),lambda checked=False,a=axis,d=direction:self.jog(a,d)),row,col)
            grid.addWidget(button('Home '+axis,lambda checked=False,a=axis:self.home(a)),row,3)
        v.addLayout(grid);v.addWidget(button('Home XYZ…',lambda:self.home('XYZ')));v.addStretch();return w
    def jog(self,axis,direction):
        if not self.connected():return
        try:code=jog_command(axis,direction*(self.z_step.value() if axis=='Z' else self.jog_step.value()),server.STATUS.get('axes',[]),server.STATUS.get('status'))
        except ValueError as e:self.owner.msg(str(e));return
        self.send(code,'Movimiento '+axis)
    def home(self,axes):
        if server.STATUS.get('status') not in ('idle','paused','busy'):self.owner.msg('Haz home únicamente en reposo o en pausa');return
        self.send('G28 '+' '.join(axes),'¿Hacer home '+axes+'? Comprueba que la pieza y el recorrido permiten este movimiento.',True)
    def thermal_page(self):
        w=W.QWidget();v=W.QVBoxLayout(w);form=W.QFormLayout();v.addLayout(form);self.tool=W.QComboBox();form.addRow('Herramienta',self.tool);self.tool_temp=W.QSpinBox();self.tool_temp.setRange(0,290);self.tool_temp.setValue(200);row=W.QHBoxLayout();row.addWidget(self.tool_temp);row.addWidget(button('Aplicar temperatura',self.set_tool_temp));form.addRow('Boquilla (°C)',row);form.addRow(button('Seleccionar herramienta…',self.select_tool))
        self.bed=W.QComboBox();form.addRow('Zona de cama',self.bed);self.bed_temp=W.QSpinBox();self.bed_temp.setRange(0,150);self.bed_temp.setValue(60);row=W.QHBoxLayout();row.addWidget(self.bed_temp);row.addWidget(button('Aplicar cama',self.set_bed_temp));form.addRow('Cama (°C)',row)
        self.adjust={}
        for key,title,low,high,value in [('speed','Velocidad (%)',25,150,100),('flow','Flujo (%)',60,140,100),('fan','Ventilador de pieza (%)',0,100,100)]:
            row=W.QHBoxLayout();spin=W.QSpinBox();spin.setRange(low,high);spin.setValue(value);self.adjust[key]=spin;row.addWidget(spin);row.addWidget(button('Aplicar',lambda checked=False,k=key:self.adjust_value(k)));form.addRow(title,row)
        v.addWidget(button('Apagar herramientas y cama…',self.heaters_off));v.addStretch();return w
    def set_tool_temp(self):
        tool=self.tool.currentData()
        if not isinstance(tool,int):self.owner.msg('Duet aún no informó herramientas');return
        self.send(f'M568 P{tool} S{self.tool_temp.value()}',f'¿Ajustar T{tool} a {self.tool_temp.value()} °C?',True)
    def select_tool(self):
        tool=self.tool.currentData()
        if not isinstance(tool,int):return
        if server.STATUS.get('status') not in ('idle','paused','busy'):self.owner.msg('Cambia de herramienta en reposo o en pausa');return
        self.send('T'+str(tool),f'¿Seleccionar T{tool}? Duet ejecutará sus macros de cambio de herramienta.',True)
    def set_bed_temp(self):
        bed=self.bed.currentData()
        if not isinstance(bed,int):self.owner.msg('Duet aún no informó cama caliente');return
        self.send(f'M140 P{bed} S{self.bed_temp.value()}',f'¿Ajustar la zona de cama {bed} a {self.bed_temp.value()} °C?',True)
    def adjust_value(self,kind):
        value=self.adjust[kind].value();code={'speed':f'M220 S{value}','flow':f'M221 S{value}','fan':f'M106 S{value/100:.3f}'}[kind];self.send(code,f'¿Aplicar {kind}: {value}%?',True)
    def heaters_off(self):
        codes=[f"M568 P{t['number']} A0" for t in self.owner.tools if isinstance(t,dict) and isinstance(t.get('number'),int)];codes += [f"M140 P{bed.get('number',i)} S-273.15" for i,bed in enumerate(server.STATUS.get('beds',[]))]
        if not codes:self.owner.msg('No se conocen calentadores de esta máquina');return
        self.send('\n'.join(codes),'¿Apagar las herramientas y la cama? Esto afecta a la impresión en curso.',True)
    def emergency(self):self.send('M112','¿Enviar PARADA DE EMERGENCIA M112? La máquina quedará detenida por firmware.',True)
    def lights_page(self):
        w=W.QWidget();v=W.QVBoxLayout(w);tip=label('Se leen las macros y la configuración existentes. No se crean asignaciones M950 ni se adivinan pines.','muted');tip.setWordWrap(True);v.addWidget(tip);form=W.QFormLayout();v.addLayout(form);self.light_on=W.QComboBox();self.light_off=W.QComboBox();form.addRow('Macro para encender',self.light_on);form.addRow('Macro para apagar',self.light_off);row=W.QHBoxLayout();row.addWidget(button('Encender luces',lambda:self.run_light_macro(True),True));row.addWidget(button('Apagar luces',lambda:self.run_light_macro(False)));v.addLayout(row)
        self.light_device=W.QComboBox();form.addRow('Salida existente de luces',self.light_device);self.brightness=W.QSpinBox();self.brightness.setRange(0,100);self.brightness.setSuffix(' %');self.brightness.setValue(50);form.addRow('Brillo de salida',self.brightness);v.addWidget(button('Aplicar a la salida seleccionada…',self.apply_light));self.light_info=label('Pulsa Leer macros, luces y salidas después de conectar Duet.','muted');self.light_info.setWordWrap(True);v.addWidget(self.light_info);v.addStretch();return w
    def run_light_macro(self,on):
        selector=self.light_on if on else self.light_off;path=selector.currentData()
        if not path:self.owner.msg('Selecciona la macro de luces después de leer Duet');return
        self.run_macro(path)
    def apply_light(self):
        device=self.light_device.currentData()
        if not isinstance(device,dict):self.owner.msg('No hay una salida de luces identificada; usa las macros de tu máquina');return
        try:code=light_command(device,self.brightness.value(),server.STATUS.get('status'))
        except ValueError as e:self.owner.msg(str(e));return
        self.send(code,f"¿Ajustar {device['name']} al {self.brightness.value()}%? Confirma que esa salida corresponde a las luces.",True)
    def macros_page(self):
        w=W.QWidget();v=W.QVBoxLayout(w);self.macros=W.QListWidget();v.addWidget(self.macros,1);row=W.QHBoxLayout();row.addWidget(button('Ver contenido',self.preview_macro));row.addWidget(button('Ejecutar macro…',lambda:self.run_macro(self.macros.currentItem().data(C.Qt.UserRole) if self.macros.currentItem() else None),True));v.addLayout(row);self.macro_text=W.QPlainTextEdit();self.macro_text.setReadOnly(True);v.addWidget(self.macro_text,1);return w
    def run_macro(self,path):
        try:code=macro_command(path)
        except ValueError as e:self.owner.msg(str(e));return
        self.send(code,'¿Ejecutar la macro '+path+'?',True)
    def preview_macro(self):
        item=self.macros.currentItem()
        if not item or not self.connected():return
        path=macro_path(item.data(C.Qt.UserRole));duet=self.owner.duet
        self.owner.run_bg(lambda:duet.download(path,timeout=10).decode('utf-8','replace')[:60000],lambda text,e:self.macro_text.setPlainText(str(e) if e else text))
    def discover(self):
        if not self.connected() or self.busy:return
        self.busy=True;duet=self.owner.duet;self.owner.msg('Leyendo macros y configuración de luces en Duet…')
        def done(info,error):
            self.busy=False
            if self.owner.duet is not duet:return
            if error:self.owner.msg(str(error));return
            self.info=info;self.macros.clear();self.light_on.clear();self.light_off.clear();self.light_on.addItem('Seleccionar macro…',None);self.light_off.addItem('Seleccionar macro…',None)
            for path in info['macros']:
                name=path.removeprefix('0:/macros/');item=W.QListWidgetItem(name);item.setData(C.Qt.UserRole,path);self.macros.addItem(item);self.light_on.addItem(name,path);self.light_off.addItem(name,path)
            for selector,regex in [(self.light_on,r'\b(on|encender|encendido|activar)\b'),(self.light_off,r'\b(off|apagar|apagado|desactivar)\b')]:
                found=[p for p in info['macros'] if LIGHT_WORDS.search(p) and re.search(regex,p,re.I)]
                if len(found)==1:selector.setCurrentIndex(selector.findData(found[0]))
            self.light_device.clear();self.light_device.addItem('Seleccionar salida identificada…',None)
            for device in info['lights']:self.light_device.addItem(f"{device['name']} · {device['kind']} {device['index']}",device)
            self.light_info.setText(f"{len(info['macros'])} macros · {len(info['lights'])} salidas identificadas como luces. "+(' | '.join(info['warnings']) if info['warnings'] else ''))
            self.owner.msg('Lectura de macros y luces terminada');self.refresh_readings()
        self.owner.run_bg(lambda:inspect_machine(duet),done)
    def refresh_readings(self):
        s=server.STATUS;self.readout.setText(' · '.join(f"{a['axis']} {a.get('position','—')} mm" for a in s.get('axes',[]))+'\n'+' · '.join(f"T{t['number']}: "+', '.join(str(h.get('current','—'))+' °C' for h in t.get('heaters',[])) for t in s.get('tools',[])))
        desired=[(f"T{t['number']} · {t.get('name','')}",t['number']) for t in s.get('tools',[]) if isinstance(t.get('number'),int)]
        if [self.tool.itemData(i) for i in range(self.tool.count())]!=[v for _,v in desired]:
            selected=self.tool.currentData();self.tool.clear()
            for text,value in desired:self.tool.addItem(text,value)
            idx=self.tool.findData(selected)
            if idx>=0:self.tool.setCurrentIndex(idx)
        if [self.bed.itemData(i) for i in range(self.bed.count())]!=[bed.get('number',i) for i,bed in enumerate(s.get('beds',[]))]:
            self.bed.clear()
            for i,bed in enumerate(s.get('beds',[])):
                number=bed.get('number',i);self.bed.addItem(f'Zona de cama {number}',number)
