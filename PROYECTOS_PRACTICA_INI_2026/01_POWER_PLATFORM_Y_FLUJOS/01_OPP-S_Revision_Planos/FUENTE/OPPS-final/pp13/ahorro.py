import re, sys
t = open("D:/ClaudeTemp/OPPS-final/app_actual/20261126T171441Z/Src/scrEditorImagenFinal_2.pa.yaml", encoding="utf-8").read()
lines = t.split("\n")
ctrl = None; res = []
i = 0
while i < len(lines):
    ln = lines[i]
    m = re.match(r"^\s*- ([A-Za-z0-9_]+):$", ln)
    if m: ctrl = m.group(1)
    m = re.match(r"^(\s*)([A-Za-z]+): \|-?$", ln)
    if m:
        prop = m.group(2); j = i + 1
        base = None; ahorro = 0; impar = False; n = 0
        while j < len(lines) and (not lines[j].strip() or len(lines[j]) - len(lines[j].lstrip(" ")) > len(m.group(1))):
            l = lines[j]
            if l.strip():
                ind = len(l) - len(l.lstrip(" "))
                if base is None: base = ind
                ahorro += (ind - base) - (ind - base) // 2
                if l.count('"') % 2: impar = True
                n += 1
            j += 1
        res.append((ahorro, ctrl, prop, n, impar))
        i = j; continue
    i += 1
res.sort(reverse=True)
for r in res[:25]: print(r)
