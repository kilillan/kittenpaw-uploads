"""Build yt/playlists_plan.json: fill existing game playlists and create a few missing ones."""
import json, re
v = [x for x in json.load(open("yt/out/videos.json")) if x["privacy"] == "public"]
ex = {p["title"]: p["id"] for p in json.load(open("yt/out/playlists.json"))}
G = [  # (regex, language, playlist title, description for new ones)
 (r"path of exile|poe ?2", "en", "Path of Exile 2", ""),
 (r"black ops|call of duty|\bcod\b|warzone|mw3|mw2|modern warfare", "en", "Call of Duty", ""),
 (r"marvel rivals|\brivals\b", "en", "Marvel Rivals", ""),
 (r"steam ?vr", "en", "SteamVR", ""),
 (r"delta force", "en", "deltaforce", ""),
 (r"clair obscur", "en", "Clair Obscur Expedition 33", ""),
 (r"spider-man", "en", "Spider-man 2", ""),
 (r"inzoi", "en", "inZOI", ""),
 (r"wuthering", "en", "Wuthering Waves", ""),
 (r"indiana jones", "en", "Indiana Jones and the Great Circle", ""),
 (r"schedule 1", "en", "Schedule 1", ""),
 (r"game ?pass|xbox app", "en", "XBOX GAMEPASS", ""),
 (r"0xc00007b", "en", "0xc00007b Error Fixes", "Step-by-step fixes for the 0xc00007b application error in PC games on Windows 10/11."),
 (r"gta|grand theft", "ja", "GTA6 エラー・不具合の直し方", "GTA6（グラセフ6）のエラーコード、不具合、アップデート情報をまとめた再生リストです。"),
 (r"ray-?ban", "ja", "Japanese RayBan Meta", ""),
 (r"stalker", "en", "Stalker 2", "Fixes for crashes and errors in S.T.A.L.K.E.R. 2 on PC."),
 (r"\bsteam\b", "en", "Steam", ""),
 (r"roblox", "en", "Roblox", ""),
 (r"windows 1[01]|0x8|0xc004|error code \d", "en", "Windows 10/11 Fixes & Guides", "Quick fixes and how-to guides for Windows 10 and Windows 11: error codes, updates, activation, installs and everyday settings."),
]
plan = {}
for x in v:
    t = x["title"].lower(); lang = "ja" if x["lang"].startswith("ja") else "en"
    for pat, gl, title, desc in G:
        if re.search(pat, t) and gl == lang:
            plan.setdefault(title, {"title": title, "id": ex.get(title), "lang": gl, "description": desc, "videos": []})["videos"].append(x["id"])
            break
out = [p for p in plan.values() if p["id"] or len(p["videos"]) >= 4]
for p in out:
    if not p["id"]: del p["id"]
json.dump(out, open("yt/playlists_plan.json", "w"), ensure_ascii=False, indent=1)
for p in out: print(len(p["videos"]), "new" if "id" not in p else "existing", p["title"])
print("total", sum(len(p["videos"]) for p in out))
