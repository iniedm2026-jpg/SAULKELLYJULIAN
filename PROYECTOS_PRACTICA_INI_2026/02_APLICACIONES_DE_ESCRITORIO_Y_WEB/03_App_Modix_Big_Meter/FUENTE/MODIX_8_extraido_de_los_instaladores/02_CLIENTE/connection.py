"""Enlaces privados LAN/HTTPS; la clave se envía en Authorization."""
import ipaddress,socket
from urllib.parse import urlsplit,urlunsplit,parse_qs,urlencode

def validate_url(text):
    text=text.strip()
    if any(ord(c)<32 for c in text):raise ValueError('Enlace inválido')
    u=urlsplit(text)
    if u.scheme not in ('http','https') or not u.hostname or u.username or u.password or u.path not in ('','/','/index.html'):raise ValueError('Pega el enlace privado HTTP local o HTTPS de la principal')
    port=u.port or (443 if u.scheme=='https' else 80)
    if not 1<=port<=65535:raise ValueError('Puerto inválido')
    query=parse_qs(u.query);fragment=parse_qs(u.fragment)
    key=(fragment.get('key') or query.get('key') or [''])[0]
    if len(key)<8:raise ValueError('Falta la clave privada del visor')
    if u.scheme=='http':
        addresses=socket.getaddrinfo(u.hostname,port,type=socket.SOCK_STREAM)
        if not addresses or any(not (ipaddress.ip_address(x[4][0]).is_private or ipaddress.ip_address(x[4][0]).is_loopback) for x in addresses):raise ValueError('Fuera de la red local el enlace debe usar HTTPS')
    return urlunsplit((u.scheme,u.netloc,'/',u.query,urlencode({'key':key})))

def connection_parts(text):
    u=urlsplit(validate_url(text));q=parse_qs(u.query);key=parse_qs(u.fragment)['key'][0];q.pop('key',None)
    query=urlencode({k:v[0] for k,v in q.items()})
    return lambda path:urlunsplit((u.scheme,u.netloc,path,query,'')),{'Authorization':'Bearer '+key}

