"""Query YouTube search results page and list videos (id | channel | length | title).
Usage: python -I ytsearch.py "query" ["query" ...]
"""
import json, re, sys, urllib.request, urllib.parse

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
HDR = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+cb; SOCS=CAI"}


def walk(o, out):
    if isinstance(o, dict):
        if "videoRenderer" in o:
            v = o["videoRenderer"]
            vid = v.get("videoId")
            title = "".join(r.get("text", "") for r in v.get("title", {}).get("runs", []))
            ch = "".join(r.get("text", "") for r in v.get("ownerText", {}).get("runs", []))
            ln = v.get("lengthText", {}).get("simpleText", "")
            pub = v.get("publishedTimeText", {}).get("simpleText", "")
            out.append((vid, ch, ln, pub, title))
        if "playlistRenderer" in o:
            p = o["playlistRenderer"]
            out.append((p.get("playlistId"), "".join(r.get("text", "") for r in p.get("shortBylineText", {}).get("runs", [])), "PL", p.get("videoCount", ""), p.get("title", {}).get("simpleText", "")))
        for val in o.values():
            walk(val, out)
    elif isinstance(o, list):
        for val in o:
            walk(val, out)


def search(q):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q)
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode("utf-8", "replace")
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
    if not m:
        return []
    data = json.loads(m.group(1))
    out = []
    walk(data, out)
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    seen = set()
    for q in sys.argv[1:]:
        print(f"### {q}")
        try:
            res = search(q)
        except Exception as e:
            print("ERR", e)
            continue
        for vid, ch, ln, pub, title in res:
            mark = "" if vid not in seen else "(dup) "
            seen.add(vid)
            print(f"{mark}{vid} | {ch} | {ln} | {pub} | {title}")


if __name__ == "__main__":
    main()
