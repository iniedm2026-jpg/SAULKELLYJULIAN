"""Screenshot local HTML pages with headless Chrome.
Usage: py -I shot.py <html_path> <out_dir> <WxH> route1 route2 ...   (route '' = home)"""
import os, subprocess, sys, tempfile
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
html, out, size = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
for r in sys.argv[4:] or ['']:
    name = (r.strip('#/').replace('/', '_') or 'home') + '_' + size + '.png'
    prof = tempfile.mkdtemp(prefix='shot_')
    url = 'file:///' + html.replace('\\', '/') + (('#' + r) if r and not r.startswith('#') else r)
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--user-data-dir=' + prof,
           '--allow-file-access-from-files', '--virtual-time-budget=4000', '--window-size=' + size.replace('x', ','),
           '--screenshot=' + os.path.join(out, name), url]
    subprocess.run(cmd, capture_output=True, timeout=120)
    print(name, os.path.exists(os.path.join(out, name)))
