"""Filas mutables compactas durante el parseo; mantienen claves y valores.

El parser devuelve la referencia almacenada al colapsar ráfagas MQTT.
AIS y bitácora comparten un layout de claves sin perder mutabilidad.
"""
from collections.abc import MutableMapping

STATIC={'Transit_ID','File_Name','MMSI','Vessel','Vessel_Name','IMO','Call_Sign',
        'Vessel_Type','Fuente','Feed','Category','Sentence','Nav_Status',
        'Message_Type_Desc','Source_IP','Source_Port','Channel'}

class FilaCompacta(MutableMapping):
    __slots__=('_layout','_values')
    def __init__(self,layout,values):self._layout,self._values=layout,values
    def __getitem__(self,key):return self._values[self._layout[1][key]]
    def __iter__(self):return iter(self._layout[0])
    def __len__(self):return len(self._values)
    def get(self,key,default=None):
        i=self._layout[1].get(key)
        return default if i is None else self._values[i]
    def __setitem__(self,key,value):
        index=self._layout[1].get(key)
        if index is None:
            keys=(*self._layout[0],key)
            self._layout=keys,{k:i for i,k in enumerate(keys)}
            self._values.append(value)
        else:self._values[index]=value
    def __delitem__(self,key):
        data=dict(self);del data[key]
        self._layout=tuple(data),{k:i for i,k in enumerate(data)}
        self._values=list(data.values())
    def values(self):return self._values
    def keys(self):return self._layout[0]

class FilasCompactas(list):
    def __init__(self):
        super().__init__();self.layouts={};self.textos={}
    def append(self,row):
        keys=tuple(row)
        layout=self.layouts.get(keys)
        if layout is None:
            layout=keys,{k:i for i,k in enumerate(keys)};self.layouts[keys]=layout
        values=[]
        for key,value in row.items():
            if key in STATIC and isinstance(value,str):value=self.textos.setdefault(value,value)
            values.append(value)
        super().append(FilaCompacta(layout,values))
