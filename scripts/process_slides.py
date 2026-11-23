import os
import glob
import numpy as np
from PIL import Image

def get_frame_fingerprint(img_path):
    # Open image, crop out bottom-left (speaker) and bottom-right (watermark)
    img = Image.open(img_path).convert('L')
    w, h = img.size
    
    # Crop content area: top 40px down to h - 150px
    # Exclude top browser chrome bar a bit or keep it for tab title
    content = img.crop((0, 30, w, h - 140))
    # Resize to small thumbnail for fast comparison
    thumb = content.resize((160, 90), Image.Resampling.BILINEAR)
    return np.array(thumb, dtype=np.float32)

def find_unique_slides(frames_dir, output_dir, threshold=12.0, min_duration_sec=16, frame_interval_sec=8):
    os.makedirs(output_dir, exist_ok=True)
    frame_files = sorted(glob.glob(os.path.join(frames_dir, "frame_*.jpg")))
    if not frame_files:
        print("No frames found!")
        return []

    print(f"Total sampled frames: {len(frame_files)}")
    
    # Process frames and group into scene segments
    segments = [] # list of (start_idx, end_idx)
    current_start = 0
    prev_fp = get_frame_fingerprint(frame_files[0])
    
    for i in range(1, len(frame_files)):
        curr_fp = get_frame_fingerprint(frame_files[i])
        diff = np.mean(np.abs(curr_fp - prev_fp))
        
        # If difference exceeds threshold, previous segment ended
        if diff > threshold:
            segments.append((current_start, i - 1))
            current_start = i
            prev_fp = curr_fp
        else:
            # Gradually update background/prev_fp to track slow changes
            prev_fp = 0.8 * prev_fp + 0.2 * curr_fp
            
    segments.append((current_start, len(frame_files) - 1))
    print(f"Identified {len(segments)} candidate segments.")

    # Filter out very short transitory segments (< min_duration_sec)
    min_frames = max(1, int(min_duration_sec / frame_interval_sec))
    valid_segments = [s for s in segments if (s[1] - s[0] + 1) >= min_frames]
    print(f"Filtered to {len(valid_segments)} stable segments (duration >= {min_duration_sec}s).")

    # For each valid segment, choose the best representative frame
    # Usually the frame near the end (80% into the segment) has the complete slide drawing/notes
    selected_slides = []
    slide_num = 1
    
    # Also check similarity between chosen frames of consecutive segments to avoid duplicates
    prev_chosen_fp = None
    
    for seg_idx, (start, end) in enumerate(valid_segments):
        # Pick frame at 80% into the segment
        chosen_idx = start + int((end - start) * 0.8)
        chosen_file = frame_files[chosen_idx]
        chosen_fp = get_frame_fingerprint(chosen_file)
        
        if prev_chosen_fp is not None:
            diff_from_last = np.mean(np.abs(chosen_fp - prev_chosen_fp))
            if diff_from_last < threshold * 0.9:
                # Too similar to previous saved slide, skip
                continue
                
        # Timestamp calculation
        timestamp_sec = chosen_idx * frame_interval_sec
        mins = int(timestamp_sec // 60)
        secs = int(timestamp_sec % 60)
        time_str = f"{mins:02d}m{secs:02d}s"
        
        out_name = f"slide_{slide_num:03d}_{time_str}.jpg"
        out_path = os.path.join(output_dir, out_name)
        
        # Copy high-res original
        img = Image.open(chosen_file)
        img.save(out_path, quality=95)
        
        selected_slides.append({
            "slide_num": slide_num,
            "filename": out_name,
            "path": out_path,
            "timestamp_sec": timestamp_sec,
            "timestamp_str": f"{mins:02d}:{secs:02d}",
            "frame_idx": chosen_idx
        })
        slide_num += 1
        prev_chosen_fp = chosen_fp

    print(f"Successfully selected {len(selected_slides)} unique slides!")
    return selected_slides

if __name__ == "__main__":
    import sys
    frames_dir = sys.argv[1] if len(sys.argv) > 1 else "frames_sampled"
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "slides"
    find_unique_slides(frames_dir, output_dir)
