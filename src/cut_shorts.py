import json
import os
import subprocess
from tqdm import tqdm

INPUT_VIDEO = "input/long.mp4"
SHORTS_JSON = "data/shorts_hi.json"
OUTPUT_DIR = "output/shorts"

os.makedirs(OUTPUT_DIR, exist_ok=True)

with open(SHORTS_JSON, "r", encoding="utf-8") as f:
    shorts = json.load(f)

for short in tqdm(shorts, desc="Cutting video shorts"):
    short_id = short["short_id"]
    start = short["start"]
    end = short["end"]
    duration = end - start

    out_path = os.path.join(
        OUTPUT_DIR,
        f"short_{short_id:02d}.mp4"
    )

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-ss", str(start),
            "-i", INPUT_VIDEO,
            "-t", str(duration),
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "23",
            "-c:a", "aac",
            out_path
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

print("✅ All short videos created")
