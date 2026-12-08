# Count Stock briefing video

HyperFrames project (Apache 2.0). The screens are real app screenshots, captured in a disposable database.

1. Screens: run `tests/http/briefing-capture.mjs` with `VIDEO_DIR` on a disposable Supabase. Then copy `shots/*` to `assets/shots/` and crop `card-counter.png` from `05-signin-admin-print-cards.png`.
2. Voice: run `voice.py` (bm_lewis, Kokoro) into `assets/vo/`, then write `vo-durations.json`.
3. Build: `python3 -I build.py` writes `index.html`.
4. Render: `npx hyperframes render`, with `HYPERFRAMES_NO_TELEMETRY=1`.

The narration text is in `narration.json`. Change it there, then repeat steps 2 to 4.
