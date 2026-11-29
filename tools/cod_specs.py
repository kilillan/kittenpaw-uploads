SPECS = {
 "mw4_0x00001338": {
  "EN": {"voice": "am_michael", "speed": 1.06, "game": "MW4", "header": "MW4 Error 0x00001338 Fix",
   "hook": {"code": "0x00001338", "sub": "KERNELBASE.dll crash on PC", "stamp": "4 FIXES",
            "say": "Modern Warfare 4 crashing with error zero x one three three eight? Fix one."},
   "steps": [
    {"title": "Verify game files", "sub": "Most common fix", "card": ("How to", "Steam: Properties › Installed Files", "Verify integrity"), "cap": ("Battle.net: ", "Scan and Repair", ""),
     "say": "Verify your game files. On Steam, right click the game, Properties, Installed Files, Verify integrity of game files. On Battle dot net, click the gear next to Play, then Scan and Repair."},
    {"title": "Delete the shader cache", "sub": "Don't reinstall first", "card": ("How to", "Documents › Call of Duty › players", "Delete the s.1.0 files"), "cap": ("The game ", "rebuilds them", " on launch"),
     "say": "Still crashing? Close the game and launcher, open Documents, Call of Duty, players, and delete the shader cache files that start with s dot one dot zero. The game rebuilds them on the next launch, so let it finish."},
    {"title": "Overlays and drivers", "sub": "Remove conflicts", "card": ("How to", "Turn off Discord, Steam, Afterburner overlays", "Update your GPU driver"), "cap": ("Try ", "Borderless Windowed", " mode"),
     "say": "Next, turn off overlays like Discord, Steam, and MSI Afterburner, update your graphics driver, and switch to Borderless Windowed."},
    {"title": "Intel 13th / 14th gen", "sub": "Last resort", "card": ("If you have one", "Update your motherboard BIOS", "Remove any CPU overclock"), "cap": ("Unstable ", "boost clocks", " can cause it"),
     "say": "Last, if you have an Intel thirteenth or fourteenth gen CPU, update your motherboard BIOS and remove any overclock. Unstable boost clocks can trigger this crash."}],
   "outro": {"title": "Which fix worked?", "say": "Which one worked? Comment below."},
   "short": {"intro": "Modern Warfare 4 crashing with zero x one three three eight? Here's the fix.",
             "items": [("Verify game files", "Verify your game files."), ("Delete the shader cache", "Delete the shader cache."), ("Overlays off, update driver", "Overlays off, update your driver."), ("Intel 13/14th gen: BIOS", "Intel thirteenth or fourteenth gen? Update your BIOS.")],
             "cta": ("Don't reinstall", "first", "Full video on the channel"), "end": "Don't reinstall first. Full video on the channel."}}},
}
