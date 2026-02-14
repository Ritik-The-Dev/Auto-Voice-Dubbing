import os
import json
import subprocess
from tqdm import tqdm

VIDEO_DIR = "output/shorts"
HINDI_AUDIO_DIR = "audio/shorts_hi"
OUTPUT_DIR = "output/dubbed"
SHORTS_JSON = "data/shorts_hi.json"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load shorts metadata (timestamps)
with open(SHORTS_JSON, "r", encoding="utf-8") as f:
    shorts = json.load(f)

short_map = {f"{s['short_id']:02d}": s for s in shorts}

videos = sorted(f for f in os.listdir(VIDEO_DIR) if f.endswith(".mp4"))

for video in tqdm(videos, desc="Muxing videos (mute original during dialogue)"):
    idx = video.split("_")[1].split(".")[0]  # short_01.mp4 → 01

    if idx not in short_map:
        print(f"⚠️ No metadata for {video}")
        continue

    short = short_map[idx]

    video_path = os.path.join(VIDEO_DIR, video)
    hindi_audio = os.path.join(HINDI_AUDIO_DIR, f"short_{idx}.wav")
    out_path = os.path.join(OUTPUT_DIR, f"short_{idx}_hi.mp4")

    if not os.path.exists(hindi_audio):
        print(f"⚠️ Missing Hindi audio for {video}")
        continue

    # Build volume-mute expressions for original audio
    mute_filters = []
    for seg in short["segments"]:
        start = seg["start"] - short["start"]
        end = seg["end"] - short["start"]
        mute_filters.append(
            f"between(t,{start:.3f},{end:.3f})"
        )

    # Combine all mute windows
    mute_expr = "+".join(mute_filters)

    filter_complex = (
        # Mute original audio during dialogue windows
        f"[0:a]volume=enable='{mute_expr}':volume=0[bg_muted];"
        # Mix muted background + Hindi dialogue
        f"[bg_muted][1:a]amix=inputs=2:dropout_transition=0[finala]"
    )

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", video_path,
            "-i", hindi_audio,
            "-filter_complex", filter_complex,
            "-map", "0:v:0",
            "-map", "[finala]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            out_path
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

print("✅ Original voice muted during dialogue using exact timestamps")
