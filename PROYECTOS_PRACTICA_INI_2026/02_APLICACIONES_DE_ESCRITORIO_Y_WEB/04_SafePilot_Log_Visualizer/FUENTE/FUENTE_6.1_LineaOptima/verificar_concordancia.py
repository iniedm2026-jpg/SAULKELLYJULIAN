"""Comprobación de dibujo único y clic/tablas con la ventana real cargada."""
from pathlib import Path
from collections import Counter
from PySide6 import QtCore, QtGui, QtWidgets
from app.seleccion import clave_de
from mapview import render, suavizado
from mapview.movimiento import posicion
from mapview.representacion import pistas_unicas


def ejecutar(ventana, destino):
    w = ventana
    mapa = w.mapa
    mapa.detener()
    pista = mapa.pista_seguida()
    muestra = posicion(pista,suavizado.vista(pista,mapa.opciones.suavizado),mapa.t_actual)
    mapa.vista.mx,mapa.vista.my = muestra[1:3]
    mapa.vista.escala = max(mapa.vista.escala,.5)
    unicas = pistas_unicas(w.escena,mapa.opciones.series)
    assert len(unicas) == len({p.clave for p in w.escena.pistas})
    original_casco, original_rotulo = render._casco, render._texto_con_halo
    cascos, rotulos = Counter(), []
    def casco(*args,**kw):
        cascos[args[1].clave] += 1
        return original_casco(*args,**kw)
    def rotulo(*args,**kw):
        rotulos.append(args[-1])
        return original_rotulo(*args,**kw)
    render._casco, render._texto_con_halo = casco, rotulo
    try:
        imagen = QtGui.QImage(mapa.width(),mapa.height(),QtGui.QImage.Format_RGB32)
        pintor = QtGui.QPainter(imagen)
        render.dibujar(pintor,w.escena,mapa.vista,mapa.opciones,mapa.t_actual)
        pintor.end()
    finally:
        render._casco, render._texto_con_halo = original_casco, original_rotulo
    assert cascos[pista.clave] == 1, dict(cascos)
    assert sum(pista.nombre in texto for texto in rotulos) == 1, rotulos
    mapa.repaint()
    punto = QtCore.QPointF(mapa.width()/2,mapa.height()/2)
    for tipo, botones in ((QtCore.QEvent.MouseButtonPress,QtCore.Qt.LeftButton),
                           (QtCore.QEvent.MouseButtonRelease,QtCore.Qt.NoButton)):
        evento = QtGui.QMouseEvent(tipo,punto,punto,QtCore.Qt.LeftButton,botones,QtCore.Qt.NoModifier)
        QtWidgets.QApplication.sendEvent(mapa,evento)
    sel = w.seleccion
    assert sel is not None and sel.mmsi == pista.clave
    assert sel.clave == clave_de(pista.filas[muestra[0]])
    assert mapa.t_actual == mapa.seleccion_instante['momento']
    assert not mapa.reproduciendo()
    info = dict(physical_vessels=len(unicas),source_tracks=len(w.escena.pistas),
        hulls_per_mmsi=dict(cascos),selected_mmsi=sel.mmsi,selected_source=[sel.fuente,sel.feed],
        selected_key=sel.clave,selected_file=sel.fila.get('File_Name'),map_time=sel.instante_mapa,sample_time=sel.instante,
        interpolated=sel.estimada,snapshot_paused=True,tables={})
    principal = 'nav' if pista.origen == 'propio' else 'ais'
    for tab,nombre,tabla in ((1,'nav',w.tabla_nav),(3,'ais',w.tabla_ais),(2,'events',w.tabla_eventos)):
        w.pestanas.setCurrentIndex(tab)
        QtWidgets.QApplication.processEvents()
        row = tabla.fila_seleccionada()
        entrada = dict(page=tabla.pagina.value(),detail=tabla.lbl_seleccion.text(),found=row is not None)
        if row is not None:
            assert str(row.get('MMSI') or '') == sel.mmsi
            i = tabla.vista.selectionModel().selectedRows()[0]
            visible = tabla.vista.viewport().rect().contains(tabla.vista.visualRect(i).center())
            assert visible, (nombre,'Selected row is outside the viewport',tabla.pagina.value())
            entrada['row_visible'] = visible
            entrada.update(key=clave_de(row),line=row.get('Line_No'),row_index=row.get('Row_Index'),time=row.get('Timestamp_Local'))
        if nombre == principal:
            assert row is not None and clave_de(row) == sel.clave, dict(
                primary=principal,wanted=sel.clave,actual=clave_de(row),
                page=tabla.pagina.value(),detail=tabla.lbl_seleccion.text(),
                sample=dict(sel.fila),selected=dict(row) if row is not None else None)
            assert tabla.clave_resaltada() == sel.clave
        info['tables'][nombre] = entrada
        w.grab().save(str(Path(destino).with_name(Path(destino).stem+'_'+nombre+'.png')))
    w.pestanas.setCurrentIndex(0)
    mapa.repaint()
    w.grab().save(str(Path(destino).with_suffix('.png')))
    return info
