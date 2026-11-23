import os
import sys
import json
import time
from concurrent.futures import ProcessPoolExecutor
from faster_whisper import WhisperModel
import soundfile as sf
import numpy as np

# Load audio metadata
audio_path = "audio.wav"

def transcribe_chunk(args):
    chunk_id, start_sec, end_sec, total_chunks = args
    print(f"[Worker {chunk_id}] Starting chunk {start_sec:.1f}s -> {end_sec:.1f}s ({end_sec - start_sec:.1f}s)")
    t0 = time.time()
    
    # Read slice directly using soundfile
    with sf.SoundFile(audio_path) as f:
        sr = f.samplerate
        start_frame = int(start_sec * sr)
        num_frames = int((end_sec - start_sec) * sr)
        f.seek(start_frame)
        audio_data = f.read(num_frames, dtype='float32')
        
    model = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=3)
    
    # beam_size=1 (greedy), temperature=0.0, condition_on_previous_text=False for fast chunk transcription
    segments, _ = model.transcribe(
        audio_data,
        beam_size=1,
        language="en",
        condition_on_previous_text=False,
        vad_filter=False
    )
    
    results = []
    for s in segments:
        results.append({
            "start": round(start_sec + s.start, 2),
            "end": round(start_sec + s.end, 2),
            "text": s.text.strip()
        })
        
    print(f"[Worker {chunk_id}] Finished {len(results)} segments in {time.time() - t0:.1f}s")
    return results

def main():
    print("Preparing chunks...")
    with sf.SoundFile(audio_path) as f:
        total_duration = len(f) / f.samplerate
    print(f"Total audio duration: {total_duration:.2f}s ({total_duration/60:.2f}m)")
    
    num_chunks = 6
    chunk_duration = total_duration / num_chunks
    
    chunk_tasks = []
    for i in range(num_chunks):
        s = i * chunk_duration
        e = min((i + 1) * chunk_duration, total_duration)
        chunk_tasks.append((i, s, e, num_chunks))
        
    t_start = time.time()
    with ProcessPoolExecutor(max_workers=num_chunks) as executor:
        all_chunk_results = list(executor.map(transcribe_chunk, chunk_tasks))
        
    # Merge results
    all_segments = []
    for chunk_res in all_chunk_results:
        all_segments.extend(chunk_res)
        
    # Sort by start time
    all_segments.sort(key=lambda x: x["start"])
    
    print(f"Total transcribed segments: {len(all_segments)} in {time.time() - t_start:.2f}s")
    
    with open("transcript.json", "w", encoding="utf-8") as f_json:
        json.dump(all_segments, f_json, ensure_ascii=False, indent=2)
        
    with open("transcript.txt", "w", encoding="utf-8") as f_txt:
        for s in all_segments:
            start_m, start_s = int(s["start"] // 60), int(s["start"] % 60)
            end_m, end_s = int(s["end"] // 60), int(s["end"] % 60)
            f_txt.write(f"[{start_m:02d}:{start_s:02d} -> {end_m:02d}:{end_s:02d}] {s['text']}\n")
            
    print("Transcript written to transcript.txt and transcript.json")

if __name__ == "__main__":
    main()
