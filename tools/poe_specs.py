SPECS = {
 "poe2_portal_crash": {
  "EN": {"voice": "af_heart", "speed": 1.04, "game": "PoE 2", "header": "Path of Exile 2 Portal Crash Fix",
   "hook": {"code": "PORTAL CRASH", "sub": "Game crashes when you open a portal", "stamp": "4 FIXES",
            "say": "Path of Exile 2 crashing the moment you open a portal? Fix one."},
   "steps": [
    {"title": "Remove your portal skin", "sub": "Confirmed by players on the official forum", "card": ("How to", "Cosmetics › Portal effect", "Switch back to default"), "cap": ("Any ", "custom portal skin", " can trigger it"),
     "say": "Take off your portal skin. Open your cosmetics, find the portal effect, and set it back to the default look. Players on the official forum traced this crash to custom portal effects, and removing the skin stopped it for them."},
    {"title": "Stuck in a crash loop?", "sub": "Load into town instead", "card": ("At character select", "PC: hold Ctrl and click your character", "PS5: hold L2, press X"), "cap": ("Then ", "remove the skin", " in town"),
     "say": "Can't even get in? At character select on PC, hold Control while you click your character. On PlayStation five, hold L two and press X. Players report that this loads you into town instead of the area that crashes, so you can remove the skin there."},
    {"title": "Travel without portals", "sub": "If it still crashes", "card": ("Until a patch", "Use waypoints and checkpoints", "Swap out Orb of Storms"), "cap": ("The developers are ", "investigating", " that skill"),
     "say": "Still crashing? Use a waypoint or a checkpoint instead of opening a portal for now. And if Orb of Storms is on your bar, swap it out. The developers say they are investigating crashes with that skill."},
    {"title": "Install the latest hotfix", "sub": "About 30 crash fixes so far", "card": ("How to", "Close the game, restart Steam or the launcher", "Let the update finish"), "cap": ("No luck? ", "Verify game files", " on Steam"),
     "say": "Last, close the game completely and restart Steam or the launcher, so the newest hotfix installs. The first five hotfixes fixed about thirty crashes, and more are on the way."}],
   "outro": {"title": "Which fix worked?", "say": "Which one got you back in? Tell me in the comments."},
   "short": {"intro": "Path of Exile 2 crashing when you open a portal? Do this.",
             "items": [("Remove your portal skin", "Set your portal effect back to default in cosmetics."), ("PC: Ctrl + click character", "Stuck in a crash loop? On PC, hold Control and click your character."), ("PS5: hold L2, press X", "On PlayStation five, hold L two and press X to load into town."), ("Use waypoints for now", "And use waypoints until it's patched.")],
             "cta": ("Don't reinstall", "first", "Full video on the channel"), "end": "Don't reinstall. Full video on the channel."}}},
}
