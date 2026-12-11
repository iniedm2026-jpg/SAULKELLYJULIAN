"""Configuración de la estación distribuida solo con la aplicación principal.

El archivo portable contiene la credencial privada de esta estación. Nunca debe
incluirse en el cliente, publicarse en GitHub ni registrarse en los logs.
"""
import json,os,secrets
from pathlib import Path
from urllib.parse import urlsplit

PORTABLE=Path(__file__).with_name('estacion_privada.json')
DEFAULT_URL='https://modix-puente-saul.onrender.com'

def valid(data):
    if not isinstance(data,dict):return None
    token=data.get('token');url=data.get('url',DEFAULT_URL)
    if not isinstance(token,str) or not 32<=len(token)<=512 or any(ord(c)<33 or ord(c)>126 for c in token):return None
    if not isinstance(url,str):return None
    try:
        parsed=urlsplit(url.strip());port=parsed.port
        if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ('','/'):return None
        if port is not None and not 1<=port<=65535:return None
    except ValueError:return None
    return {'url':url.strip().rstrip('/'),'token':token}

def read(path):
    try:return valid(json.loads(Path(path).read_text(encoding='utf-8-sig')))
    except (OSError,ValueError,TypeError):return None

def cache(data,path):
    path=Path(path);temp=None
    try:
        if read(path)==data:return
        path.parent.mkdir(parents=True,exist_ok=True);temp=path.with_name('.modix-estacion-'+secrets.token_hex(6)+'.tmp')
        descriptor=os.open(str(temp),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(descriptor,'w',encoding='utf-8') as stream:json.dump(data,stream,ensure_ascii=False)
        os.replace(temp,path)
    except OSError:pass # Un perfil sin permisos de escritura no impide compartir.
    finally:
        if temp is not None:
            try:temp.unlink(missing_ok=True)
            except OSError:pass

def resolve(local_path):
    # La copia incluida corresponde a la versión de esta estación, incluso si
    # AppData contiene una credencial antigua de una entrega anterior.
    data=read(PORTABLE) or read(local_path)
    if data is None:
        try:
            from private_config import load_backup
            data=valid(load_backup())
        except Exception:pass
    if data is None:raise RuntimeError('Falta un archivo de la aplicación principal. Extrae de nuevo la carpeta 01_PRINCIPAL completa del paquete actualizado; no necesitas escribir direcciones ni claves.')
    cache(data,local_path);return data
