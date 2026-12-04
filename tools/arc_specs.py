SPECS = {
    "arc30005": {
        "EN": {
            "voice": "am_michael", "speed": 1.05,
            "game": "ARC RAIDERS",
            "ui": {"fix": "FIX {}", "why": "WHY IT WORKS", "tip": "STILL STUCK?", "of": "STEP {} / {}"},
            "hook": {
                "line": "EASY ANTI-CHEAT", "code": "ERROR CODE 30005",
                "say": "ARC Raiders, error code three, zero, zero, zero, five. Fix one.",
            },
            "steps": [
                {"title": "Restart, don't Shut down", "short": "Restart",
                 "rows": [["Ctrl + Shift + Esc", "ARC Raiders", "End task"],
                          ["Start", "Power", "Restart"]],
                 "key": (1, 2), "note": None,
                 "why": "30005 means another process is holding the anti-cheat file. A true restart lets it go.",
                 "say": "End ARC Raiders in Task Manager, then choose Restart from the power menu, not Shut down. "
                        "Fast startup keeps old processes alive, and a real restart frees the locked anti-cheat file."},
                {"title": "Exclude Easy Anti-Cheat from antivirus", "short": "Exclude EAC",
                 "rows": [["Windows Security", "Virus & threat protection", "Manage settings"],
                          ["Add or remove exclusions", "Add an exclusion", "Folder"]],
                 "key": (1, 2), "note": "C:\\Program Files (x86)\\EasyAntiCheat_EOS",
                 "why": "Your antivirus can lock the file while scanning it, right when the game needs it.",
                 "say": "Still there? Your antivirus may be scanning the anti-cheat as it loads. "
                        "In Windows Security, open Virus and threat protection, Manage settings, Exclusions, "
                        "and add the Easy Anti-Cheat E O S folder. Different antivirus? Same folder."},
                {"title": "Verify the game files in Steam", "short": "Verify files",
                 "rows": [["Library", "ARC Raiders", "Properties"],
                          ["Installed Files", "Verify integrity of game files"]],
                 "key": (1, 1), "note": None,
                 "why": "Steam checks every file and re-downloads only the damaged ones.",
                 "say": "Fix three. In Steam, right click ARC Raiders, Properties, Installed Files, "
                        "Verify integrity of game files. Broken files get replaced."},
            ],
            "outro": {
                "title": "RESTART  /  EXCLUDE  /  VERIFY",
                "tip": "Close overlays and extra background apps, then launch again.",
                "say": "Restart, exclude, verify. Still stuck? Close overlays and try again. "
                       "Which fix got you back in? Tell me below.",
            },
            "thumb": {"top": "ARC RAIDERS", "code": "30005", "label": "ERROR CODE",
                      "chip": "EASY ANTI-CHEAT", "stamp": "3 FIXES", "sub": "Steam / PC"},
            "short": {
                "intro": "ARC Raiders error three zero zero zero five? Fix one.",
                "items": [
                    ("Restart, not Shut down", "Restart your PC. Use Restart, not Shut down, so the locked file is released.",
                     "Start  ›  Power  ›  Restart"),
                    ("Exclude EasyAntiCheat_EOS", "Next, add the Easy Anti-Cheat E O S folder to your antivirus exclusions.",
                     "Windows Security  ›  Exclusions  ›  Folder"),
                    ("Verify game files", "Last, verify the game files in Steam.",
                     "Properties  ›  Installed Files  ›  Verify"),
                ],
                "end": "Exact menu paths are in the full video on the channel.",
                "cta": ["FULL GUIDE ON THE CHANNEL", "every menu path, step by step"],
            },
        },
    },
}
