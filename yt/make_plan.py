"""Build yt/plan.json (top N videos) with Amazon affiliate links matched to each video's topic."""
import json, re, sys, urllib.parse
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
US, JP = "kittenpaw23-20", "kittenpaw-22"
def us(q): return "https://www.amazon.com/s?k=" + urllib.parse.quote_plus(q) + "&tag=" + US
P = {
 "SSD": ("NVMe SSD 1TB (faster loading, fewer stutters)", us("nvme ssd 1tb gen4")),
 "RAM": ("32GB RAM kit (check DDR4 or DDR5 for your PC)", us("32gb ram kit desktop")),
 "PASTE": ("Thermal paste (helps with overheating crashes)", us("thermal paste cpu gpu")),
 "GPU": ("Graphics card with full DirectX 12 support", us("graphics card rtx 4060")),
 "GPU16": ("16GB graphics card (for running local AI models)", us("rtx 4060 ti 16gb")),
 "MIC": ("USB microphone for PC", us("usb microphone pc gaming")),
 "HEADSET": ("Gaming headset with mic", us("gaming headset with microphone pc")),
 "LINK": ("Quest Link cable (USB-C, 16 ft)", us("quest link cable 16ft usb c")),
 "USBCARD": ("USB 3.0 PCIe card (more stable VR connection)", us("usb 3.0 pcie expansion card")),
 "ETH": ("Cat 8 Ethernet cable (more stable than Wi-Fi)", us("cat 8 ethernet cable")),
 "WIFI": ("Wi-Fi 6E PCIe adapter", us("wifi 6e pcie adapter desktop")),
 "XPAD": ("Xbox Wireless Controller", us("xbox wireless controller")),
 "XADAPT": ("Xbox Wireless Adapter for Windows", us("xbox wireless adapter windows")),
 "WHEEL": ("Racing wheel and pedals", us("logitech g29 racing wheel")),
 "HOTAS": ("Flight stick (HOTAS)", us("thrustmaster t.flight hotas")),
 "WIN": ("Windows 11 Pro (genuine license)", us("windows 11 pro")),
 "USB": ("USB flash drive 64GB (for Windows install media)", us("usb flash drive 64gb")),
 "MOUSE": ("Gaming mouse", us("gaming mouse")),
 "PAD": ("Large mouse pad", us("large mouse pad")),
 "CAM": ("1080p webcam", us("1080p webcam streaming")),
}
RULES = [  # first match wins
 (r"lion vs|#wildlife|roblox|apple id|youtube video without|upload screenshots|can't trade|purchase modern warfare|valorant|error code 2503|does not have early access|your account does not", None),
 (r"discord.*(mic|3002)", ["MIC", "HEADSET"]),
 (r"steam ?vr", ["LINK", "USBCARD"]),
 (r"uncensored a\.?i|llm", ["GPU16", "RAM"]),
 (r"vtube|\bobs\b", ["CAM", "MIC"]),
 (r"assetto corsa", ["WHEEL", "SSD"]),
 (r"flight simulator", ["HOTAS", "GPU"]),
 (r"controller", ["XPAD", "XADAPT"]),
 (r"reverse mouse|mouse", ["MOUSE", "PAD"]),
 (r"0xc004f|0x803fa067|activation", ["WIN"]),
 (r"install error|0x80070306", ["USB", "WIN"]),
 (r"login|connect|connection|internet", ["ETH", "WIFI"]),
 (r"0x87e|content failed to load|download stopped|0x80073cfb|validation", ["SSD", "ETH"]),
 (r"directx|dx12|dxgi|graphics card|gpu crash|device_hung", ["GPU", "PASTE"]),
 (r"\blag\b|stutter|fps|shader|freez|loading screen", ["SSD", "RAM"]),
 (r"0xc00007b|0xc0000142|error 126|rune 64", ["XPAD", "SSD"]),
 (r"crash|fatal|access.violation|not launching|won't launch|black screen|error|0x", ["SSD", "PASTE"]),
]
DISC = "This description contains affiliate links. As an Amazon Associate I earn from qualifying purchases."
vids = [v for v in json.load(open("yt/out/videos.json")) if v["privacy"] == "public"][:N]
plan, review = [], []
for i, v in enumerate(vids, 1):
    keys = None; t = v["title"].lower()
    for pat, ks in RULES:
        if re.search(pat, t): keys = ks; break
    else: keys = None
    old = v["description"]
    if keys is None or "amazon.com" in old or "amazon.co.jp" in old or "link.amazon" in old:
        review.append([i, v["id"], v["views"], v["title"], "SKIP", "", "no good product match" if keys is None else "already has Amazon links"]); continue
    links = "\n".join(f"▼{P[k][0]}\n{P[k][1]}" for k in keys)
    new = f"{DISC}\n{links}\n\n{old}".rstrip()
    note = ""
    if "<" in new or ">" in new: note = "original contains < or >, will be skipped"
    if len(new) > 5000: note = "too long"
    if note: review.append([i, v["id"], v["views"], v["title"], "SKIP", "", note]); continue
    plan.append({"id": v["id"], "description": new})
    review.append([i, v["id"], v["views"], v["title"], "ADD", " / ".join(P[k][0] for k in keys), ""])
json.dump(plan, open("yt/plan.json", "w"), ensure_ascii=False, indent=1)
json.dump(review, open("yt/review.json", "w"), ensure_ascii=False, indent=1)
print("plan", len(plan), "skip", len(review) - len(plan))
