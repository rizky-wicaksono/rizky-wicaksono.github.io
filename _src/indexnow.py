"""Tell IndexNow (Bing, Yandex and others; not Google) which pages a deploy changed.

  python _src/indexnow.py changed _site   # run BEFORE deploy: print changed URLs as JSON
  python _src/indexnow.py send            # run AFTER deploy: submit the URLs in $URLS
"""
import json, os, re, sys, urllib.error, urllib.request

from data import BASE

KEY = "b0a48b5ee92f43a395b3c53a75abb291"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "site-indexnow", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None  # new page
        raise


def changed(out):
    urls = []
    with open(os.path.join(out, "sitemap.xml"), encoding="utf-8") as f:
        for url in re.findall(r"<loc>(.*?)</loc>", f.read()):
            path = url[len(BASE):].lstrip("/")
            if not path or path.endswith("/"):
                path += "index.html"
            local = os.path.join(out, path)
            if not os.path.isfile(local):
                continue  # served by another repo (File Shrinker)
            with open(local, "rb") as page:
                if page.read() != fetch(url):
                    urls.append(url)
    return urls


def send(urls):
    if not urls:
        print("No changed pages, nothing to send.")
        return
    body = {"host": BASE.split("//")[1], "key": KEY, "keyLocation": f"{BASE}/{KEY}.txt", "urlList": urls}
    req = urllib.request.Request("https://api.indexnow.org/indexnow", json.dumps(body).encode(),
                                 {"Content-Type": "application/json; charset=utf-8", "User-Agent": "site-indexnow"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"IndexNow: HTTP {r.status} for {len(urls)} URL(s)")
    print("\n".join(urls))


if __name__ == "__main__":
    if sys.argv[1] == "changed":
        print(json.dumps(changed(sys.argv[2])))
    else:
        send(json.loads(os.environ.get("URLS") or "[]"))
