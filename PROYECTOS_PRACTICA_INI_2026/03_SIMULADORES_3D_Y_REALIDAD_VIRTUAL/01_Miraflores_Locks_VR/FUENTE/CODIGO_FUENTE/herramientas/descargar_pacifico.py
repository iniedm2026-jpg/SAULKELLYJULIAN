# V5.0 · Descarga de datos abiertos del Sector Pacífico (de las esclusas al Puente de las Américas y la bahía).
#   · Relieve: AWS Terrain Tiles «terrarium» z14 (mismas fuentes que datos_sitio.py; incluye batimetría GEBCO en el mar).
#   · OpenStreetMap (Overpass API, ODbL): agua, costa, calles principales, puentes, edificios, puerto y muelles.
# Uso: python herramientas/descargar_pacifico.py      (guarda en herramientas/fuentes/pacifico/)
import os, math, json, urllib.request, urllib.parse, time
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'fuentes', 'pacifico'); os.makedirs(OUT, exist_ok=True)
DEMDIR = os.path.join(HERE, 'fuentes', 'dem_terrarium_z14')
LAT0, LON0 = 8.9966, -79.5915
OX, OY, BEAR = -16.69, 2.20, -44.1
cb, sb = math.cos(math.radians(BEAR)), math.sin(math.radians(BEAR))
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574.0
def model2ll(x, z):
    e = OX + x * cb + (-z) * sb; n = OY - x * sb + (-z) * cb
    return LAT0 + n / KY, LON0 + e / KX
# región del sector (marco del juego): x −4600..3600, z 1800..9600
REG = (-4600, 1800, 3600, 9600)
corners = [model2ll(x, z) for x in (REG[0], REG[2]) for z in (REG[1], REG[3])]
S, N = min(c[0] for c in corners), max(c[0] for c in corners)
W, E = min(c[1] for c in corners), max(c[1] for c in corners)
print('bbox', S, W, N, E)
UA = {'User-Agent': 'simulador-esclusas-educativo/5.0 (descarga de datos abiertos)'}
def get(url, data=None, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            with urllib.request.urlopen(req, timeout=180) as r: return r.read()
        except Exception as ex:
            print('  reintento', k + 1, ex); time.sleep(5 + 10 * k)
    raise SystemExit('fallo ' + url)
# relieve
def tile(lat, lon, z=14):
    n = 2 ** z; x = (lon + 180) / 360 * n; la = math.radians(lat); y = (1 - math.log(math.tan(la) + 1 / math.cos(la)) / math.pi) / 2 * n
    return int(x), int(y)
tx0, ty1 = tile(S, W); tx1, ty0 = tile(N, E)
nt = 0
for tx in range(min(tx0, tx1), max(tx0, tx1) + 1):
    for ty in range(min(ty0, ty1), max(ty0, ty1) + 1):
        f = os.path.join(DEMDIR, f'14_{tx}_{ty}.png')
        if os.path.exists(f): continue
        open(f, 'wb').write(get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/14/{tx}/{ty}.png')); nt += 1
print('teselas nuevas', nt)
# OpenStreetMap
bb = f'{S:.5f},{W:.5f},{N:.5f},{E:.5f}'
q = f"""[out:xml][timeout:170];
(
  way["natural"="water"]({bb}); relation["natural"="water"]({bb});
  way["waterway"~"riverbank|canal|dock"]({bb}); way["natural"="coastline"]({bb});
  way["natural"~"bay|strait|wetland"]({bb});
  way["highway"~"^(motorway|motorway_link|trunk|trunk_link|primary|primary_link|secondary|secondary_link|tertiary|tertiary_link|residential|unclassified|service)$"]({bb});
  way["railway"="rail"]({bb});
  way["building"]({bb});
  way["landuse"~"port|harbour|industrial|railway"]({bb}); way["man_made"~"pier|quay|breakwater|crane|bridge|tower"]({bb});
  node["man_made"="crane"]({bb}); way["bridge"]({bb}); way["harbour"]({bb});
  node["place"]({bb});
);
(._;>;);
out body;"""
data = get('https://overpass-api.de/api/interpreter', urllib.parse.urlencode({'data': q}).encode())
fn = os.path.join(OUT, f'osm_pacifico_{time.strftime("%Y-%m-%d")}.osm'); open(fn, 'wb').write(data)
print('OSM', fn, len(data) // 1024, 'KB')
json.dump({'region_juego': REG, 'bbox': [S, W, N, E], 'fecha': time.strftime('%Y-%m-%d')}, open(os.path.join(OUT, 'region.json'), 'w'))
