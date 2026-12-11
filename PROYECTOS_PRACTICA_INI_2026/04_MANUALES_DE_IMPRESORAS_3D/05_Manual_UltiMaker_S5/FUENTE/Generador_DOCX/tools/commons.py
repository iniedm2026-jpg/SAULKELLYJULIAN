import sys, json, re, urllib.request, urllib.parse, os
UA = "ManualBuilder/1.0 (internal documentation script)"
out = sys.argv[1]; titles = sys.argv[2:]
meta = {}
if os.path.exists(os.path.join(out,"meta.json")): meta = json.load(open(os.path.join(out,"meta.json"),encoding="utf-8"))
for t in titles:
    q = urllib.parse.urlencode({"action":"query","titles":t,"prop":"imageinfo","iiprop":"url|size|extmetadata","iiurlwidth":"1600","format":"json"})
    d = json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+q, headers={"User-Agent":UA})))
    for p in d["query"]["pages"].values():
        ii = p["imageinfo"][0]; m = ii["extmetadata"]
        g = lambda k: re.sub("<[^>]+>","",m.get(k,{}).get("value","")).strip()
        fn = re.sub(r"[^A-Za-z0-9._-]+","_",t.replace("File:",""))
        url = ii.get("thumburl") or ii["url"]
        b = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":UA})).read()
        open(os.path.join(out,fn),"wb").write(b)
        meta[fn] = {"title":t,"page":ii["descriptionurl"],"license":g("LicenseShortName"),"licenseurl":g("LicenseUrl"),"artist":g("Artist"),"desc":g("ImageDescription")[:300],"w":ii["width"],"h":ii["height"]}
        print(fn, ii["width"], ii["height"], meta[fn]["license"], "|", meta[fn]["artist"][:60])
json.dump(meta, open(os.path.join(out,"meta.json"),"w",encoding="utf-8"), indent=1, ensure_ascii=False)
