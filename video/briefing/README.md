# Count Stock briefing video and PDFs

The screens are real app screenshots, captured in a disposable database with fictitious data.

1. Screens: run `tests/http/briefing-capture.mjs` with `VIDEO_DIR` on a disposable Supabase, then copy `shots/*` to `assets/shots/`.
2. Voice: `voice.py` (Kokoro, voice bm_lewis, speed 1.3) into `assets/vo/`, then write `vo-durations.json` (seconds per scene).
3. Music: Yuri's track "Efficiency Briefing" goes in `assets/music/source.mp3` (not in git).
4. Build: `python3 -I v5.py` writes `v5.html` from `narration.json` and `scenes5.py` (24 scenes; style in `v5.css`). Then `node overlap.mjs 0.1` must print "no overlaps": no text or picture may cover another one.
5. Render: `node render.mjs video <from> <to> <part.mp4> 30` (Playwright + ffmpeg, no network; run parts in parallel), join the parts, then `python3 -I mix.py <silent.mp4> <final.mp4>` adds voice and the looped, ducked music.
6. PDFs for email: `python3 -I pdf.py` then `node pdf-print.mjs` (one per role: Counters 1 and 2, Independent Counter, Administrator).

The narration text is in `narration.json`. Change it there, then repeat steps 2, 4 and 5.
