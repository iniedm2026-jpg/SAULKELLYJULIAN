import json, re, sys, urllib.request, urllib.parse
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
HDR = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+cb; SOCS=CAI"}
def walk(o, out):
    if isinstance(o, dict):
        if "videoRenderer" in o:
            v = o["videoRenderer"]
            title = "".join(r.get("text", "") for r in v.get("title", {}).get("runs", []))
            out.append((v.get("videoId"), v.get("lengthText", {}).get("simpleText", ""), v.get("publishedTimeText", {}).get("simpleText", ""), title))
        for val in o.values(): walk(val, out)
    elif isinstance(o, list):
        for val in o: walk(val, out)
sys.stdout.reconfigure(encoding="utf-8")
chan = sys.argv[1]
for q in sys.argv[2:]:
    url = f"https://www.youtube.com/{chan}/search?query=" + urllib.parse.quote_plus(q)
    html = urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=30).read().decode("utf-8", "replace")
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
    out = []
    if m: walk(json.loads(m.group(1)), out)
    print(f"### {chan} :: {q} ({len(out)})")
    for r in out: print(" | ".join(r))
