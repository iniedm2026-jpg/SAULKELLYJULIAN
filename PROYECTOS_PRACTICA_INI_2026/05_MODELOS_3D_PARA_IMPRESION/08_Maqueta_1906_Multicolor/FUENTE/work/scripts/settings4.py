# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Convierte la configuracion de proyecto H2S del usuario (5 filamentos) a la paleta del proyecto (4 filamentos fijos).
import json, copy
from colormodel import PALETTE
OLD_FOR_NEW = [4, 2, 1, 3]   # ranura (0-based) del perfil original del usuario usada para F1..F4


def make_settings(tpl_path='tpl/bd/Metadata/project_settings.config', overrides=None):
    d = json.load(open(tpl_path, encoding='utf-8'))
    n_old = len(d['filament_colour'])
    out = copy.deepcopy(d)
    for k, v in d.items():
        if not isinstance(v, list) or k == 'flush_volumes_matrix':
            continue
        if len(v) == n_old:
            out[k] = [v[i] for i in OLD_FOR_NEW]
        elif len(v) == 2 * n_old:
            out[k] = [x for i in OLD_FOR_NEW for x in v[2 * i:2 * i + 2]]
        elif len(v) == 4 * n_old:
            out[k] = [x for i in OLD_FOR_NEW for x in v[4 * i:4 * i + 4]]
    m = d['flush_volumes_matrix']
    out['flush_volumes_matrix'] = [m[a * n_old + b] for a in OLD_FOR_NEW for b in OLD_FOR_NEW]
    out['filament_self_index'] = [str(i + 1) for i in range(4) for _ in range(2)]
    cols = [PALETTE[i][1] for i in (1, 2, 3, 4)]
    out['filament_colour'] = cols
    out['filament_multi_colour'] = cols
    out['filament_map'] = ['1'] * 4
    out['default_filament_colour'] = [''] * 4
    if overrides:
        out.update(overrides)
    return out
