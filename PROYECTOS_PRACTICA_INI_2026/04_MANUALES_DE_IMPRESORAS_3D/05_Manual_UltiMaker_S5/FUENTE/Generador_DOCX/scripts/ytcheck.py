"""Check YouTube videos: oEmbed availability + watch-page metadata.
Usage: python -I ytcheck.py OUT.json ID [ID ...]
IDs starting with PL are treated as playlists.
"""
import json, re, sys, urllib.request, urllib.parse, urllib.error

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
HDR = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+cb; SOCS=CAI"}


def get(url):
    req = urllib.request.Request(url, headers=HDR)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # noqa
        return -1, str(e)


def check(vid):
    is_pl = vid.startswith("PL")
    url = ("https://www.youtube.com/playlist?list=" + vid) if is_pl else ("https://www.youtube.com/watch?v=" + vid)
    res = {"id": vid, "url": url}
    st, body = get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url, safe=""))
    res["oembed_status"] = st
    if st == 200:
        try:
            j = json.loads(body)
            res["oembed_title"] = j.get("title")
            res["oembed_author"] = j.get("author_name")
        except Exception:
            pass
    st2, html = get(url)
    res["page_status"] = st2
    if not is_pl and html:
        m = re.search(r'"lengthSeconds":"(\d+)"', html)
        if m:
            s = int(m.group(1))
            res["lengthSeconds"] = s
            res["duration"] = f"{s // 60}:{s % 60:02d}"
        m = re.search(r'"playabilityStatus":\{"status":"([A-Z_]+)"', html)
        if m:
            res["playability"] = m.group(1)
        m = re.search(r'"ownerChannelName":"([^"]*)"', html)
        if m:
            res["channel"] = json.loads('"' + m.group(1) + '"')
        m = re.search(r'"publishDate":"([^"]*)"', html)
        if m:
            res["publishDate"] = m.group(1)
        m = re.search(r'"shortDescription":"((?:[^"\\]|\\.)*)"', html)
        if m:
            try:
                d = json.loads('"' + m.group(1) + '"')
            except Exception:
                d = m.group(1)
            res["desc"] = d[:600]
        m = re.search(r'"defaultAudioLanguage":"([^"]*)"', html)
        if m:
            res["audioLang"] = m.group(1)
    elif is_pl and html:
        ids = re.findall(r'"playlistVideoRenderer":\{"videoId":"([\w-]{11})"', html)
        res["playlist_video_ids"] = ids
        titles = re.findall(r'"playlistVideoRenderer":\{"videoId":"[\w-]{11}".*?"title":\{"runs":\[\{"text":"((?:[^"\\]|\\.)*)"', html)
        res["playlist_titles"] = titles
        m = re.search(r'"numVideosText":\{"runs":\[\{"text":"(\d+)"', html)
        if m:
            res["numVideos"] = m.group(1)
    return res


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = sys.argv[1]
    ids = sys.argv[2:]
    results = []
    for v in ids:
        r = check(v)
        results.append(r)
        print(json.dumps({k: r.get(k) for k in ("id", "oembed_status", "oembed_title", "oembed_author", "duration", "playability", "publishDate", "audioLang")}, ensure_ascii=False))
    try:
        with open(out, encoding="utf-8") as f:
            prev = json.load(f)
    except Exception:
        prev = {}
    for r in results:
        prev[r["id"]] = r
    with open(out, "w", encoding="utf-8") as f:
        json.dump(prev, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
