import time
import json
from faster_whisper import WhisperModel

print("Loading Whisper model (base.en)...")
t0 = time.time()
# Use 16 cpu threads (machine has 20 cores)
model = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=16)
print(f"Model loaded in {time.time() - t0:.2f}s")

print("Transcribing audio.wav...")
t1 = time.time()
segments, info = model.transcribe(
    "audio.wav",
    beam_size=5,
    language="en",
    vad_filter=True,
    vad_parameters=dict(min_silence_duration_ms=500),
)

results = []
with open("transcript.txt", "w", encoding="utf-8") as f_txt:
    for seg in segments:
        item = {
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text.strip()
        }
        results.append(item)
        line = f"[{int(seg.start // 60):02d}:{int(seg.start % 60):02d} -> {int(seg.end // 60):02d}:{int(seg.end % 60):02d}] {item['text']}\n"
        f_txt.write(line)
        f_txt.flush()
        if len(results) % 100 == 0:
            print(f"Processed {len(results)} segments, current time: {int(seg.end // 60)}m {int(seg.end % 60)}s (elapsed: {time.time() - t1:.1f}s)")

with open("transcript.json", "w", encoding="utf-8") as f_json:
    json.dump(results, f_json, ensure_ascii=False, indent=2)

print(f"Finished transcribing {len(results)} segments in {time.time() - t1:.2f}s")
