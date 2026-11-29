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
- Voice: jf_alpha (JA), am_michael (EN). No cat voice.
