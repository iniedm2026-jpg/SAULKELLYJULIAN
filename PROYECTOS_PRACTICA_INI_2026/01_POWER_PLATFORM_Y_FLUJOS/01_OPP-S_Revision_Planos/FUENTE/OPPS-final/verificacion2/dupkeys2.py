"""Detecta claves duplicadas en documentos YAML (solo lectura)."""
import sys

import yaml


class L(yaml.SafeLoader):
    pass


def construct_mapping(loader, node, deep=False):
    keys = set()
    for k, v in node.value:
        key = loader.construct_object(k, deep=deep)
        if key in keys:
            print("CLAVE DUPLICADA:", key, "linea", k.start_mark.line + 1)
        keys.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


L.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)
L.add_constructor("tag:yaml.org,2002:value", lambda l, n: l.construct_scalar(n))
for ruta in sys.argv[1:]:
    yaml.load(open(ruta, encoding="utf-8").read(), Loader=L)
    print("revisado", ruta)
