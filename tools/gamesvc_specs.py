SPECS = {
    "xgameruntime126": {
        "EN": {
            "voice": "am_michael", "speed": 1.05,
            "ui": {"fix": "FIX {}", "why": "WHY", "list": "THE FIXES", "warn": "AVOID", "of": "of {}"},
            "hook": {
                "line": "Failed to load xgameruntime.dll", "code": "Error code: 126",
                "say": "Failed to load X game runtime dot D L L, error code one, two, six. Here's fix one.",
            },
            "steps": [
                {"title": "Repair Gaming Services", "short": "Repair", "wtitle": "Settings",
                 "path": ["Settings  >  Apps  >  Installed apps", "Gaming Services  >  ...  >  Advanced options"],
                 "buttons": ["Terminate", "Repair", "Reset"], "key": 1,
                 "why": "This DLL ships inside Gaming Services, so a repair puts it back",
                 "say": "Open Settings, Apps, Installed apps, and find Gaming Services. "
                        "Three dots, Advanced options, Repair. If that fails, press Reset right below it. "
                        "The file lives inside Gaming Services, so this puts it back."},
                {"title": "Reinstall Gaming Services", "short": "Reinstall", "wtitle": "Terminal (Admin)", "kind": "term",
                 "path": ["Get-AppxPackage Microsoft.GamingServices |",
                          "  Remove-AppxPackage -AllUsers",
                          "start ms-windows-store://pdp/?productid=9MWPM2CQNLHN"],
                 "buttons": ["Microsoft Store: Get", "Restart PC"], "key": 0,
                 "why": "A clean install replaces a corrupted runtime instead of patching it",
                 "say": "Still stuck? Reinstall it clean. Open Terminal as admin and run the remove command on screen. "
                        "The last line opens the Store page. Click Get, then restart your PC."},
                {"title": "Update Windows, then verify the game", "short": "Update + verify", "wtitle": "Steam  >  Properties",
                 "path": ["Settings  >  Windows Update  >  Check for updates",
                          "Steam  >  game  >  Properties  >  Installed Files"],
                 "buttons": ["Browse", "Verify integrity"], "key": 1,
                 "why": "Updates bring the newest runtime, verify repairs the game's own files",
                 "say": "Fix three. Install every pending Windows update, then verify the game. "
                        "In Steam that's Properties, Installed Files, Verify integrity. "
                        "In the Xbox app, Manage, Files, Verify and repair."},
            ],
            "outro": {
                "title": "REPAIR. REINSTALL. UPDATE + VERIFY.",
                "warn": "Never download xgameruntime.dll from DLL download sites. Those copies can be outdated or unsafe.",
                "say": "Repair, reinstall, update and verify. Skip the DLL download sites, those copies can be unsafe. "
                       "Which fix worked for you? Tell me in the comments.",
            },
            "thumb": {"top": "GAME WON'T LAUNCH?", "codes": ["xgameruntime.dll", "ERROR 126"],
                      "stamp": "FIXED IN 3 STEPS", "sub": "Windows 10 / 11"},
            "short": {
                "intro": "Error one, two, six, failed to load X game runtime? Fix one.",
                "items": [
                    ("Repair Gaming Services", "Settings, Apps, Gaming Services, Advanced options, Repair.",
                     "Settings > Apps > Gaming Services > Advanced options > Repair"),
                    ("Reinstall it", "Still failing? Remove it in an admin Terminal and reinstall it from the Microsoft Store.",
                     "Remove in admin Terminal, reinstall from the Store"),
                    ("Update + verify", "Then update Windows and verify your game files.",
                     "Windows Update, then Verify integrity of game files"),
                ],
                "end": "Exact commands are in the full video on the channel.",
                "cta": ["FULL STEPS ON THE CHANNEL", "commands + menu paths"],
            },
        },
    },
}
