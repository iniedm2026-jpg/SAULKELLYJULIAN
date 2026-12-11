import sys, os, re, shutil, zipfile
stage, out = sys.argv[1], sys.argv[2]
var = out + ".stage"
if os.path.exists(var): shutil.rmtree(var)
shutil.copytree(stage, var)
md = os.path.join(var, "Metadata")
for f in os.listdir(md):
    if re.match(r"(plate|plate_no_light|top|pick)_\d+(_small)?\.png$", f):
        os.remove(os.path.join(md, f))
p = os.path.join(md, "model_settings.config")
s = open(p, encoding="utf-8").read()
s = re.sub(r'\s*<metadata key="(thumbnail_file|thumbnail_no_light_file|top_file|pick_file)" value="[^"]*"/>', "", s)
open(p, "w", encoding="utf-8", newline="\n").write(s)
order = ["[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model", "3D/_rels/3dmodel.model.rels"]
allf = []
for dp, dn, fn in os.walk(var):
    for f in fn: allf.append(os.path.relpath(os.path.join(dp, f), var).replace("\\", "/"))
allf = order + sorted(f for f in allf if f not in order)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in allf: z.write(os.path.join(var, f), f)
print("ok", out)
