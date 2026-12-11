"""Revisa la copia unificada antes de subirla a GitHub.

- Archivos de más de 100 MB: GitHub los rechaza. Se agregan a .gitignore (quedan solo en la copia local).
- Archivos de 50 a 100 MB: se suben, pero GitHub avisa. Se informan.
- Posibles secretos (llaves, contraseñas, tokens): se informan y se agregan a .gitignore por si acaso.
- Carpetas .git anidadas: se informan (git las trataría como submódulos vacíos).

Uso:  py -I revisar_repo.py            (solo informa)
      py -I revisar_repo.py --aplicar  (además reescribe la sección automática de .gitignore)
"""
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = '\\\\?\\' + RAIZ          # prefijo de Windows para rutas de más de 260 caracteres
LIMITE = 100 * 1024 * 1024          # GitHub rechaza archivos de más de 100 MB
AVISO = 50 * 1024 * 1024
MARCA_INI = '# >>> AUTOMÁTICO: archivos grandes y posibles secretos (no editar a mano) >>>'
MARCA_FIN = '# <<< AUTOMÁTICO <<<'

NOMBRES_SECRETOS = re.compile(r'(\.jks|\.keystore|\.pem|\.key|^\.env(\..*)?|^adbkey(\.pub)?|^credentials.*|^estacion_privada\..*|^bridge\.json|^settings\.local\.json|^clave\.txt|^id_rsa.*|^id_ed25519.*|cookies(\.sqlite)?|^Login Data.*)$', re.I)
CONTENIDO_SECRETO = [
    (re.compile(rb'-----BEGIN (RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----'), 'llave privada'),
    (re.compile(rb'gh[pousr]_[A-Za-z0-9]{36,}'), 'token de GitHub'),
    (re.compile(rb'AKIA[0-9A-Z]{16}'), 'llave de AWS'),
    (re.compile(rb'xox[baprs]-[A-Za-z0-9-]{10,}'), 'token de Slack'),
    (re.compile(rb'(?i)(client_secret|secret|api[_-]?key|access[_-]?token|refresh[_-]?token|password|contrase(n|\xc3\xb1)a)\s*["\']?\s*[:=]\s*["\'][^"\'\s]{8,}["\']'), 'posible contraseña o token'),
    (re.compile(rb'[?&]sig=[A-Za-z0-9%+/=]{20,}'), 'URL firmada (SAS)'),
    (re.compile(rb'eyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}'), 'token JWT'),
]
EXT_TEXTO = {'.py', '.js', '.mjs', '.cjs', '.ts', '.json', '.txt', '.md', '.ps1', '.bat', '.cmd', '.cfg', '.ini', '.yaml', '.yml',
             '.xml', '.cs', '.java', '.sh', '.env', '.toml', '.properties', '.html', '.htm', '.g', '.csv', '.config'}


def relativa(p):
    return os.path.relpath(p, BASE).replace('\\', '/')


def recorrer():
    grandes, medianos, secretos, gits = [], [], [], []
    for d, subdirs, archivos in os.walk(BASE):
        if d == BASE and '.git' in subdirs:
            subdirs.remove('.git')                       # el .git del propio repositorio
        for s in list(subdirs):
            if s == '.git':
                gits.append(relativa(os.path.join(d, s))); subdirs.remove(s)
        for a in archivos:
            p = os.path.join(d, a)
            try: t = os.path.getsize(p)
            except OSError: continue
            r = relativa(p)
            if t > LIMITE: grandes.append((r, t))
            elif t > AVISO: medianos.append((r, t))
            if a.lower().endswith(('.pfx', '.p12')):     # certificado PKCS#12 (binario ASN.1) o fórmula de Power Fx (texto)
                try:
                    with open(p, 'rb') as f: ini = f.read(2)
                except OSError: ini = b''
                if len(ini) == 2 and ini[0] == 0x30 and ini[1] in (0x80, 0x81, 0x82, 0x83):
                    secretos.append((r, 'certificado PKCS#12')); continue
            if NOMBRES_SECRETOS.search(a):
                secretos.append((r, 'nombre de archivo sensible')); continue
            if os.path.splitext(a)[1].lower() in EXT_TEXTO and t < 5 * 1024 * 1024:
                try:
                    with open(p, 'rb') as f: b = f.read()
                except OSError: continue
                for rx, que in CONTENIDO_SECRETO:
                    m = rx.search(b)
                    if m:
                        clave = re.match(rb'[^:=]*', m.group(0)).group(0).decode('utf-8', 'replace').strip('"\' ')[:24]
                        secretos.append((r, f'{que} ({clave}…, valor oculto)')); break
    return grandes, medianos, secretos, gits


def escapar(r):
    return '/' + re.sub(r'([*?\[\]!# ])', r'\\\1', r)


def main():
    grandes, medianos, secretos, gits = recorrer()
    mb = lambda t: f'{t / 1048576:,.1f} MB'
    print(f'Raíz: {RAIZ}\n')
    print(f'Archivos de más de 100 MB (solo en la copia local): {len(grandes)}')
    for r, t in sorted(grandes): print(f'  {mb(t):>11}  {r}')
    print(f'\nArchivos de 50 a 100 MB (se suben con aviso de GitHub): {len(medianos)}')
    for r, t in sorted(medianos): print(f'  {mb(t):>11}  {r}')
    print(f'\nPosibles secretos (revisar; no se suben): {len(secretos)}')
    for r, q in secretos: print(f'  {r}  ·  {q}')
    print(f'\nCarpetas .git anidadas (no se suben): {len(gits)}')
    for r in gits: print(f'  {r}')
    if '--aplicar' in sys.argv:
        gi = os.path.join(RAIZ, '.gitignore')
        base = open(gi, encoding='utf-8').read() if os.path.exists(gi) else ''
        if MARCA_INI in base: base = base[:base.index(MARCA_INI)].rstrip() + '\n'
        lineas = [MARCA_INI]
        lineas += ['# más de 100 MB'] + [escapar(r) for r, _ in sorted(grandes)]
        lineas += ['# posibles secretos'] + [escapar(r) for r, _ in secretos]
        lineas += ['# repositorios anidados'] + [escapar(r) + '/' for r in gits]
        lineas.append(MARCA_FIN)
        with open(gi, 'w', encoding='utf-8', newline='\n') as f: f.write(base + '\n' + '\n'.join(lineas) + '\n')
        print(f'\n.gitignore actualizado ({len(grandes) + len(secretos) + len(gits)} entradas automáticas).')


if __name__ == '__main__':
    main()
