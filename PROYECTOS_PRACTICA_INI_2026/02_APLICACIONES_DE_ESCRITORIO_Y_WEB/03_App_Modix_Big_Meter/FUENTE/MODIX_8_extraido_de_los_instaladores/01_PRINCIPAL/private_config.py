"""Respaldo local cifrado por Windows DPAPI; nunca se envía al cliente."""
import ctypes,json,os
from ctypes import wintypes as T
from pathlib import Path

BACKUP=Path(__file__).with_name('estacion_privada.dat')
MAGIC=b'MODIX7-DPAPI\x00'
class Blob(ctypes.Structure):_fields_=[('size',T.DWORD),('data',ctypes.POINTER(ctypes.c_ubyte))]
def crypt(payload,decrypt=False):
    if os.name!='nt':raise RuntimeError('La configuración protegida requiere Windows')
    source=ctypes.create_string_buffer(payload);incoming=Blob(len(payload),ctypes.cast(source,ctypes.POINTER(ctypes.c_ubyte)));out=Blob();api=ctypes.WinDLL('crypt32',use_last_error=True);kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.LocalFree.argtypes=[ctypes.c_void_p];kernel.LocalFree.restype=ctypes.c_void_p
    function=api.CryptUnprotectData if decrypt else api.CryptProtectData
    function.argtypes=[ctypes.POINTER(Blob),ctypes.c_void_p,ctypes.POINTER(Blob),ctypes.c_void_p,ctypes.c_void_p,T.DWORD,ctypes.POINTER(Blob)];function.restype=T.BOOL
    if not function(ctypes.byref(incoming),None,None,None,None,1,ctypes.byref(out)):raise ctypes.WinError(ctypes.get_last_error())
    try:return ctypes.string_at(out.data,out.size)
    finally:kernel.LocalFree(out.data)
def save_backup(data):
    payload=json.dumps(data,ensure_ascii=False).encode('utf-8');BACKUP.write_bytes(MAGIC+crypt(payload));assert load_backup()==data
def load_backup():
    payload=BACKUP.read_bytes()
    if not payload.startswith(MAGIC):raise ValueError('Respaldo de estación inválido')
    data=json.loads(crypt(payload[len(MAGIC):],True).decode('utf-8'))
    if not isinstance(data,dict) or len(data.get('token',''))<32:raise ValueError('Respaldo de estación incompleto')
    return data
