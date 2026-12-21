# Narration for the briefing video: Kokoro (Apache 2.0, runs locally, no account), voice bm_lewis, speed 1.3 (Yuri, 21/12).
# Run: python voice.py kokoro-v1.0.onnx voices-v1.0.bin narration.json assets/vo  (model files from the kokoro-onnx releases on GitHub)
import sys, json, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1], sys.argv[2])
out = sys.argv[4]; total = 0
for s in json.load(open(sys.argv[3])):
    samples, sr = k.create(s["text"], voice="bm_lewis", speed=1.3, lang="en-gb")
    sf.write(f"{out}/{s['id']}.wav", samples, sr)
    d = len(samples) / sr; total += d
    print(f"{s['id']}\t{d:.1f}s")
print(f"TOTAL\t{total:.1f}s")
