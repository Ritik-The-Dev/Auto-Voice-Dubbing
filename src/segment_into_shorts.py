import json
import os

INPUT_TRANSCRIPT = "data/transcript.json"
OUTPUT_SHORTS = "data/shorts.json"

MAX_DURATION = 58.0  # seconds (safe for Shorts)

os.makedirs("data", exist_ok=True)

def segment_into_shorts():
    with open(INPUT_TRANSCRIPT, "r", encoding="utf-8") as f:
        transcript = json.load(f)

    shorts = []
    current_segments = []
    short_start = transcript[0]["start"]
    short_id = 1

    for seg in transcript:
        seg_start = seg["start"]
        seg_end = seg["end"]

        # If adding this segment exceeds max duration → close current short
        if current_segments and (seg_end - short_start) > MAX_DURATION:
            shorts.append({
                "short_id": short_id,
                "start": round(short_start, 2),
                "end": round(current_segments[-1]["end"], 2),
                "segments": current_segments
            })
            short_id += 1
            current_segments = []
            short_start = seg_start

        current_segments.append(seg)

    # Add last short
    if current_segments:
        shorts.append({
            "short_id": short_id,
            "start": round(short_start, 2),
            "end": round(current_segments[-1]["end"], 2),
            "segments": current_segments
        })

    with open(OUTPUT_SHORTS, "w", encoding="utf-8") as f:
        json.dump(shorts, f, indent=2, ensure_ascii=False)

    print(f"✅ Created {len(shorts)} short segments")

if __name__ == "__main__":
    segment_into_shorts()
