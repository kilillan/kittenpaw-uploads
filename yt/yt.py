"""YouTube description tool for Kitten Paw Tutorials.

Runs in GitHub Actions with secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
Job is read from yt/job.json:
  {"action": "export"}                      -> writes yt/out/channel.json, yt/out/videos.json
  {"action": "apply", "plan": "yt/plan.json"} -> updates descriptions listed in the plan
Plan format: [{"id": "VIDEO_ID", "description": "new full description"}, ...]
Every apply backs up the old description to yt/backup/<id>.json first and skips
videos already done (yt/out/applied.json), so it can be re-run daily within quota.
"""
import json, os, sys, time, urllib.parse, urllib.request

API = "https://www.googleapis.com/youtube/v3/"
MAX_UPDATES = 180  # videos.update costs 50 units; default quota is 10,000/day


def token():
    data = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data))["access_token"]


TOK = None


def call(method, path, params, body=None):
    url = API + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, method=method, headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"},
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {path} failed {e.code}: {e.read().decode()[:500]}")


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, "w"), ensure_ascii=False, indent=1)


def export():
    ch = call("GET", "channels", {"part": "snippet,contentDetails,statistics", "mine": "true"})["items"][0]
    save("yt/out/channel.json", {"id": ch["id"], "title": ch["snippet"]["title"], "stats": ch["statistics"]})
    print("Channel:", ch["snippet"]["title"], ch["id"])
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while True:
        p = {"part": "contentDetails", "playlistId": uploads, "maxResults": 50}
        if page: p["pageToken"] = page
        r = call("GET", "playlistItems", p)
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        page = r.get("nextPageToken")
        if not page: break
    vids = []
    for i in range(0, len(ids), 50):
        r = call("GET", "videos", {"part": "snippet,statistics,contentDetails,status", "id": ",".join(ids[i:i + 50])})
        for v in r["items"]:
            s = v["snippet"]
            vids.append({"id": v["id"], "title": s["title"], "published": s["publishedAt"], "views": int(v["statistics"].get("viewCount", 0)),
                         "lang": s.get("defaultAudioLanguage") or s.get("defaultLanguage") or "", "duration": v["contentDetails"]["duration"],
                         "privacy": v["status"]["privacyStatus"], "description": s.get("description", "")})
    vids.sort(key=lambda v: -v["views"])
    save("yt/out/videos.json", vids)
    print("Videos exported:", len(vids))


def apply(plan_path):
    plan = json.load(open(plan_path))
    done_path = "yt/out/applied.json"
    done = json.load(open(done_path)) if os.path.exists(done_path) else []
    n = 0
    for item in plan:
        vid = item["id"]
        if vid in done: continue
        if n >= MAX_UPDATES: print("Daily limit reached; re-run tomorrow."); break
        desc = item["description"]
        if "<" in desc or ">" in desc: print("SKIP (contains < or >):", vid); continue
        cur = call("GET", "videos", {"part": "snippet", "id": vid})["items"]
        if not cur: print("SKIP (not found):", vid); continue
        sn = cur[0]["snippet"]
        bk = f"yt/backup/{vid}.json"
        if not os.path.exists(bk): save(bk, {"id": vid, "title": sn["title"], "description": sn.get("description", "")})
        body = {"id": vid, "snippet": {"title": sn["title"], "categoryId": sn["categoryId"], "description": desc,
                                       **{k: sn[k] for k in ("tags", "defaultLanguage", "defaultAudioLanguage") if k in sn}}}
        call("PUT", "videos", {"part": "snippet"}, body)
        done.append(vid); save(done_path, done); n += 1
        print("Updated:", vid, sn["title"][:60])
        time.sleep(0.5)
    print("Updated this run:", n, "Total done:", len(done))


if __name__ == "__main__":
    TOK = token()
    job = json.load(open("yt/job.json"))
    if job["action"] == "export": export()
    elif job["action"] == "apply": apply(job["plan"])
    else: sys.exit("unknown action")
