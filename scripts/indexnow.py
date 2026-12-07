"""Submit jobydooagency.com URLs to IndexNow (Bing, Yandex, Seznam, Naver...).

Usage:
  python scripts/indexnow.py                 # every URL in sitemap.xml
  python scripts/indexnow.py URL [URL ...]   # only these URLs

The key file <key>.txt must be live at the site root before submitting.
"""
import glob, json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "www.jobydooagency.com"
keys = [os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, "*.txt"))
        if re.fullmatch(r"[0-9a-f]{32}\.txt", os.path.basename(p))]
if len(keys) != 1:
    sys.exit("expected exactly one <32-hex>.txt key file at the repo root")
KEY = keys[0]

urls = sys.argv[1:]
if not urls:
    with open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8") as f:
        urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", f.read())
urls = [u for u in dict.fromkeys(urls) if u.startswith("https://" + HOST)]

body = json.dumps({"host": HOST, "key": KEY,
                   "keyLocation": f"https://{HOST}/{KEY}.txt",
                   "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(r.status, f"submitted {len(urls)} URLs")
except urllib.error.HTTPError as e:
    print(e.code, e.read().decode(errors="replace")[:300])
    sys.exit(1)
