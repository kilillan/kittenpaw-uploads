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
        msg = e.read().decode()[:500]
        if "quotaExceeded" in msg or "rateLimitExceeded" in msg:
            raise Quota()
        raise SystemExit(f"{method} {path} failed {e.code}: {msg}")


class Quota(Exception):
    pass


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


def test_upload():
    """One-time check: does YouTube lock videos uploaded through this (unverified) project to private?"""
    out = "yt/out/test_upload.json"
    if os.path.exists(out): print("Test upload already done."); return
    import subprocess
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=gray:s=1280x720:d=5", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-shortest", "-c:v", "libx264", "-c:a", "aac", "-y", "/tmp/test.mp4"], check=True)
    meta = {"snippet": {"title": "API upload test (please ignore)", "description": "Test upload. This video will be deleted.", "categoryId": "20"},
            "status": {"privacyStatus": "unlisted", "selfDeclaredMadeForKids": False}}
    b = "kp_boundary_123"
    body = (f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(meta)}\r\n--{b}\r\nContent-Type: video/mp4\r\n\r\n").encode() + open("/tmp/test.mp4", "rb").read() + f"\r\n--{b}--\r\n".encode()
    url = "https://www.googleapis.com/upload/youtube/v3/videos?" + urllib.parse.urlencode({"uploadType": "multipart", "part": "snippet,status", "notifySubscribers": "false"})
    req = urllib.request.Request(url, data=body, method="POST", headers={"Authorization": "Bearer " + TOK, "Content-Type": f"multipart/related; boundary={b}"})
    try:
        r = json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        msg = e.read().decode()[:600]
        if "quotaExceeded" in msg: raise Quota()
        save(out, {"error": msg}); print("Upload failed:", msg); return
    vid = r["id"]; print("Uploaded test video:", vid, "requested unlisted, got", r["status"]["privacyStatus"])
    checks = []
    for wait in (30, 60, 120):
        time.sleep(wait)
        st = call("GET", "videos", {"part": "status", "id": vid})["items"][0]["status"]
        checks.append(st); print("Status after wait:", st)
    save(out, {"id": vid, "first": r["status"], "checks": checks})


def localize(path):
    plan = json.load(open(path))
    done_path = "yt/out/localized.json"
    done = json.load(open(done_path)) if os.path.exists(done_path) else []
    for item in plan:
        vid = item["id"]
        if vid in done: continue
        cur = call("GET", "videos", {"part": "snippet,localizations", "id": vid})["items"]
        if not cur: print("SKIP (not found):", vid); continue
        sn = cur[0]["snippet"]
        locs = cur[0].get("localizations", {})
        bk = f"yt/backup/loc_{vid}.json"
        if not os.path.exists(bk): save(bk, {"snippet": sn, "localizations": locs})
        base = sn.get("defaultLanguage") or "en"
        if base in item["localizations"]: print("SKIP (default language clash):", vid); continue
        locs.update(item["localizations"])
        body = {"id": vid, "snippet": {"title": sn["title"], "categoryId": sn["categoryId"], "description": sn.get("description", ""),
                                       "defaultLanguage": base, **{k: sn[k] for k in ("tags", "defaultAudioLanguage") if k in sn}},
                "localizations": locs}
        call("PUT", "videos", {"part": "snippet,localizations"}, body)
        done.append(vid); save(done_path, done)
        print("Localized:", vid, sn["title"][:60])
    print("Localized total:", len(done))


def list_playlists():
    out, page = [], None
    while True:
        p = {"part": "snippet,contentDetails,status", "mine": "true", "maxResults": 50}
        if page: p["pageToken"] = page
        r = call("GET", "playlists", p)
        out += [{"id": x["id"], "title": x["snippet"]["title"], "count": x["contentDetails"]["itemCount"], "privacy": x["status"]["privacyStatus"]} for x in r["items"]]
        page = r.get("nextPageToken")
        if not page: break
    save("yt/out/playlists.json", out)
    print("Playlists:", len(out))


def playlists(path):
    plan = json.load(open(path))
    existing = {}
    page = None
    while True:
        p = {"part": "snippet", "mine": "true", "maxResults": 50}
        if page: p["pageToken"] = page
        r = call("GET", "playlists", p)
        for x in r["items"]: existing[x["snippet"]["title"]] = x["id"]
        page = r.get("nextPageToken")
        if not page: break
    for pl in plan:
        pid = pl.get("id") or existing.get(pl["title"])
        if not pid:
            r = call("POST", "playlists", {"part": "snippet,status"}, {"snippet": {"title": pl["title"], "description": pl.get("description", ""),
                     **({"defaultLanguage": pl["lang"]} if pl.get("lang") else {})}, "status": {"privacyStatus": "public"}})
            pid = r["id"]; existing[pl["title"]] = pid
            print("Created playlist:", pl["title"])
            fresh = True
        else:
            fresh = False
        have, page = set(), None
        while not fresh:
            p = {"part": "contentDetails", "playlistId": pid, "maxResults": 50}
            if page: p["pageToken"] = page
            r = call("GET", "playlistItems", p)
            have |= {i["contentDetails"]["videoId"] for i in r["items"]}
            page = r.get("nextPageToken")
            if not page: break
        n = 0
        for vid in pl["videos"]:
            if vid in have: continue
            call("POST", "playlistItems", {"part": "snippet"}, {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
            have.add(vid); n += 1
        print(f"{pl['title']}: +{n} (now {len(have)})")


if __name__ == "__main__":
    TOK = token()
    job = json.load(open("yt/job.json"))
    acts = job.get("actions") or [job]
    try:
        for a in acts:
            if a["action"] == "export": export()
            elif a["action"] == "test_upload": test_upload()
            elif a["action"] == "apply": apply(a["plan"])
            elif a["action"] == "localize": localize(a["plan"])
            elif a["action"] == "list_playlists": list_playlists()
            elif a["action"] == "playlists": playlists(a["plan"])
            else: sys.exit("unknown action")
    except Quota:
        print("YouTube daily quota used up. The daily scheduled run will continue where this stopped.")
