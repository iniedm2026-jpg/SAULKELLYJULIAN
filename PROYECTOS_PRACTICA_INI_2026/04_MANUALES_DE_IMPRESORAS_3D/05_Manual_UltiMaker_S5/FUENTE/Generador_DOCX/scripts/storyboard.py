"""Download YouTube storyboard sprite sheets for a video (to view frames).
Usage: python -I storyboard.py OUTDIR VIDEO_ID [level] [maxsheets]
"""
import json, re, sys, urllib.request, os

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
HDR = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+cb; SOCS=CAI"}


def main():
    out, vid = sys.argv[1], sys.argv[2]
    level = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    maxsheets = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    html = urllib.request.urlopen(urllib.request.Request("https://www.youtube.com/watch?v=" + vid, headers=HDR), timeout=30).read().decode("utf-8", "replace")
    m = re.search(r'"playerStoryboardSpecRenderer":\{"spec":"([^"]+)"', html)
    if not m:
        print("no storyboard")
        return
    spec = json.loads('"' + m.group(1) + '"')
    parts = spec.split("|")
    base = parts[0]
    levels = parts[1:]
    level = min(level, len(levels) - 1)
    w, h, count, cols, rows, interval, name, sigh = levels[level].split("#")
    per = int(cols) * int(rows)
    nsheets = (int(count) + per - 1) // per
    os.makedirs(out, exist_ok=True)
    for i in range(min(nsheets, maxsheets)):
        n = name.replace("$M", str(i))
        url = base.replace("$L", str(level)).replace("$N", n) + "&sigh=" + sigh
        data = urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=30).read()
        fn = os.path.join(out, f"{vid}_L{level}_{i}.jpg")
        with open(fn, "wb") as f:
            f.write(data)
        print(fn, w, h, cols, rows, "frames", count, "sheets", nsheets)


if __name__ == "__main__":
    main()
