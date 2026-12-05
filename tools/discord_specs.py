SPECS = {
    "noroute": {
        "EN": {
            "voice": "am_michael", "speed": 1.08,
            "app": "DISCORD VOICE",
            "ui": {"fix": "FIX", "why": "WHY", "tip": "STILL STUCK?", "status": "VOICE STATUS", "ok": "VOICE CONNECTED"},
            "nodes": ["YOUR PC", "FIREWALL", "ROUTER", "VPN", "VOICE SERVER"],
            "hook": {
                "code": "NO ROUTE  /  RTC CONNECTING",
                "say": "Discord stuck on R T C Connecting, or showing No Route? Fix one.",
            },
            "steps": [
                {"title": "Restart your modem, router and PC", "short": "Restart",
                 "focus": [2, 0], "link": 1,
                 "rows": [["Unplug modem + router", "wait 30 seconds", "plug back in"],
                          ["Start", "Power", "Restart"]],
                 "key": (0, 0),
                 "why": "A fresh boot gives your PC a new connection and a clean route to the voice server.",
                 "say": "Unplug your modem and router for thirty seconds, then restart your PC. "
                        "Everything reconnects fresh, with a clean path to the voice server."},
                {"title": "Turn off your VPN (or use one with UDP)", "short": "VPN",
                 "focus": [3], "link": 2,
                 "rows": [["VPN app", "Disconnect"],
                          ["or VPN settings", "Protocol", "UDP"]],
                 "key": (0, 1),
                 "why": "Discord voice travels over UDP. A VPN without UDP support can't carry the call.",
                 "say": "On a VPN? Disconnect and rejoin the call. Discord voice runs on U D P, "
                        "and a VPN without it can't carry the call."},
                {"title": "Allow Discord through your firewall", "short": "Firewall",
                 "focus": [1], "link": 0,
                 "rows": [["Windows Security", "Firewall & network protection"],
                          ["Allow an app through firewall", "Change settings", "Discord"]],
                 "key": (1, 2),
                 "why": "A blocked app can still load your servers, yet never reach the voice server.",
                 "say": "Fix three. Windows Security, Firewall and network protection, Allow an app through firewall. "
                        "Hit Change settings and tick Discord for Private and Public."},
                {"title": "Change the voice region", "short": "Region",
                 "focus": [4], "link": 3,
                 "rows": [["Voice channel", "Edit Channel", "Overview"],
                          ["Region Override", "pick a nearby region"]],
                 "key": (1, 0),
                 "why": "A different region means a different voice server, and a different route to it.",
                 "say": "Last, if you manage the server, open the voice channel's Overview "
                        "and set Region Override to a nearby region. New server, new route."},
            ],
            "outro": {
                "title": "Router, VPN, firewall, region",
                "tip": "On school or work Wi-Fi, Discord voice may be blocked. Ask the network admin.",
                "say": "On school or work Wi-Fi, Discord voice may be blocked, so ask the admin. "
                       "Which fix brought your voice back? Tell me below.",
            },
            "thumb": {"big": "NO ROUTE", "second": "RTC CONNECTING", "chip": "DISCORD VOICE FIX", "stamp": "4 FIXES",
                      "sub": "Windows PC"},
            "short": {
                "intro": "Discord stuck on R T C Connecting or No Route? Fix one.",
                "items": [
                    ("Restart router + PC", "Unplug your router for thirty seconds, then restart your PC.",
                     "Router: unplug 30 s  ›  PC: Restart"),
                    ("Turn off your VPN", "On a VPN? Turn it off. Discord voice needs U D P.",
                     "VPN app  ›  Disconnect"),
                    ("Allow Discord in firewall", "Then let Discord through your firewall.",
                     "Allow an app  ›  Discord  ›  Private + Public"),
                ],
                "end": "Region Override and the rest are in the full video.",
                "cta": ["FULL FIX ON THE CHANNEL", "4 fixes, every menu path"],
            },
        },
    },
}
