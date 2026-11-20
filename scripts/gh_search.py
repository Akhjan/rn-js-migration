#!/usr/bin/env python3
"""Search GitHub commits/PRs for candidate migrations (unauthenticated REST API).

Usage:
  python3 scripts/gh_search.py commits "replace moment with dayjs" [--pages N]
  python3 scripts/gh_search.py issues  "moment dayjs is:pr is:merged"

Responses are cached under .cache/ (gitignored) so reruns don't spend rate limit.
Uses GITHUB_TOKEN if set (higher limits), else unauthenticated.
"""
import hashlib, json, os, sys, time, urllib.parse, urllib.request

CACHE = os.path.join(os.path.dirname(__file__), "..", ".cache")
os.makedirs(CACHE, exist_ok=True)


def get(url, accept="application/vnd.github+json"):
    key = hashlib.sha1(url.encode()).hexdigest()
    path = os.path.join(CACHE, key + ".json")
    if os.path.exists(path):
        return json.load(open(path))
    headers = {"Accept": accept, "User-Agent": "migration-pilot-research"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as r:
                data = json.load(r)
            json.dump(data, open(path, "w"))
            return data
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                reset = int(e.headers.get("X-RateLimit-Reset", time.time() + 60))
                wait = max(5, reset - int(time.time()) + 2)
                print(f"rate limited, sleeping {wait}s", file=sys.stderr)
                time.sleep(min(wait, 120))
                continue
            raise
    raise RuntimeError("gave up: " + url)


def search(kind, q, pages=1):
    out = []
    for p in range(1, pages + 1):
        url = f"https://api.github.com/search/{kind}?" + urllib.parse.urlencode(
            {"q": q, "per_page": 100, "page": p})
        d = get(url)
        out += d.get("items", [])
        if len(d.get("items", [])) < 100:
            break
        time.sleep(7)
    return out


if __name__ == "__main__":
    kind, q = sys.argv[1], sys.argv[2]
    pages = int(sys.argv[sys.argv.index("--pages") + 1]) if "--pages" in sys.argv else 1
    items = search(kind, q, pages)
    for it in items:
        if kind == "commits":
            print("\t".join([it["repository"]["full_name"], it["sha"],
                             it["commit"]["committer"]["date"][:10],
                             it["commit"]["message"].splitlines()[0][:100]]))
        else:
            print("\t".join([it["repository_url"].split("repos/")[1], str(it["number"]),
                             it["created_at"][:10], it["title"][:100]]))
    print(f"# {len(items)} results", file=sys.stderr)
