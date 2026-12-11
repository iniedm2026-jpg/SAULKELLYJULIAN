import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
old_out = "OUT = os.path.join(sys.argv[1], 'work', 'fig')"
new_out = r'''OUT = os.environ.get('SCHEM_OUT') or os.path.join(sys.argv[1], 'work', 'fig')
from matplotlib.axes import Axes
K = float(os.environ.get('SCHEM_K', '1.0'))
_orig_text = Axes.text
def _k_text(self, x, y, s, *a, **kw):
    fs = kw.pop('fontsize', None) or kw.pop('size', None) or plt.rcParams['font.size']
    kw['fontsize'] = fs * K
    return _orig_text(self, x, y, s, *a, **kw)
Axes.text = _k_text
_orig_ann = Axes.annotate
def _k_ann(self, text, *a, **kw):
    fs = kw.pop('fontsize', None) or plt.rcParams['font.size']
    kw['fontsize'] = fs * K
    return _orig_ann(self, text, *a, **kw)
Axes.annotate = _k_ann'''
assert old_out in s
s = s.replace(old_out, new_out)
old_run = "for fn in (rear, path, collet, cores, plate, card, xy, lift, feeder, ground, head, lube, first_layer, defects, flow, menus):\n    fn()"
new_run = '''ALL = (rear, path, collet, cores, plate, card, xy, lift, feeder, ground, head, lube, first_layer, defects, flow, menus)
ONLY = sys.argv[2:]
for fn in ALL:
    if not ONLY or fn.__name__ in ONLY:
        fn()'''
assert old_run in s
s = s.replace(old_run, new_run)
open(p, 'w', encoding='utf-8').write(s)
print('patched')
