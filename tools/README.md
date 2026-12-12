# Video tools (Kitten Paw Tutorials / Nature is Lit)

Themed error-fix videos: a fix-first long-form (16:9) plus a vertical Short and a thumbnail.

## Setup (fresh session)
    pip install --break-system-packages kokoro-onnx "misaki[ja]" pyopenjtalk-plus soundfile
    mkdir -p /home/claude/tts && cd /home/claude/tts
    for f in kokoro-v1.0.fp16.onnx voices-v1.0.bin; do curl -sSL -o $f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
    cp /home/claude/kittenpaw-uploads/tools/*.py /home/claude/tts/

The scripts expect to run from /home/claude/tts (model files there) and write to /home/claude/tts/<prefix>_<key>_<lang>/.

## Make a video
1. Write a spec (see cod_specs.py / gta_specs.py): game, hook.code (error code), hook.say (one short lead-in, then "Fix one."), steps (title, sub, card, cap, say), outro, short.
2. For a new game theme, copy cod_make.py, replace the `tactical()` background with one that fits the game (colors, motifs; never logos, characters or copyrighted art), adjust PINK/CYAN/ORANGE/NIGHT palette, point it at the new spec file.
3. `python3 -I <maker>.py <key> <EN|JA>` and check a few frames in tmp/ before publishing.

## Rules
- Fix 1 on screen from the first frame; narration says the code then goes straight into fix 1. No title card.
- Error code stays on screen; exact error code in the title.
- Japanese narration: write numbers/codes/PS5 as katakana readings (ピーエスファイブ, シーイー、イチゼロ...) so the G2P reads them right. English: spell codes digit by digit.
- Voice: jf_alpha (JA), af_heart (EN). No cat voice. Sam chose af_heart for ALL English videos on every channel on 2026-12-11 (am_michael sounded robotic to him). Do not vary the English voice. Older maker scripts still say am_michael: change it to af_heart in any script you copy from.

## Variety (required, to avoid "generic or repetitive / template-based" demonetization)
Every video must look and feel different from the last few on the channel, and its vibe must fit the topic:
- Theme: background, palette, motifs and fonts chosen for the subject (game genre, device, mood). Never reuse the exact look of the previous 5 videos; even for the same game, change at least the layout and accent colors.
- Layout: rotate between layouts (number + title left / card right; full-width step banner; checklist that fills in; big menu-path "breadcrumb" with highlighted step; split screen symptom vs fix). Change where the error code sits.
- Motion: vary how steps appear (fade, slide, typewriter path text, checkmark tick, zoom on the key menu item). Add light motion (slow pan/zoom, pulsing highlight) so it is not a static slideshow.
- Pacing and script: vary sentence structure and openings; never paste the same narration lines across videos. Explain WHY a fix works in one short phrase where useful.
- Merge near-duplicate errors (same fixes) into one stronger video instead of separate near-copies.
- Accuracy: official or widely confirmed fixes only; skip topics without a clear fix.
- Real footage: if clips exist in footage/ (Sam's own recordings of PS5/PC screens), cut the matching clip into the step it shows.

## Keyword research with vidIQ (required before every video, Sam's rule from 2026-12-12)
Before choosing a topic or writing a title, use the vidIQ connector (find its tools with ToolSearch, query "vidiq"):
- `vidiq_youtube_video_idea` (free, runs in the background, poll with `vidiq_job_poll`) for ideas and what is working on the channel. The Kitten Paw channel ID is UCmqBViCbHVO3VVQsvNC_8jw; for channels not linked in vidIQ, describe the niche in the prompt instead.
- `vidiq_keyword_research` (5 credits) on the 1 or 2 candidate topics: compare search volume and competition, and take the exact phrasing people search for.
- `vidiq_youtube_search` (5 credits) when you need to see how crowded a topic is and how recent the rival videos are.
Pick the topic with real search volume and the lowest competition that also has a confirmed fix, put the strongest keyword at the start of the title, and reuse the related keywords in the description and tags. Keep credit use to about 15 a run. If vidIQ is not available in the session, say so in the report and fall back to the Metricool data and web research.
