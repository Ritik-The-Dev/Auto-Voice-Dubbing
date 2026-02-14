import json
import os
import subprocess
from tqdm import tqdm

INPUT_JSON = "data/shorts_hi.json"
SEG_AUDIO_DIR = "audio/hindi_segments"
OUTPUT_DIR = "audio/shorts_hi"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def get_duration(path):
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            path
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    return float(result.stdout.strip())


def build_short_audio(short):
    short_id = short["short_id"]
    short_start = short["start"]
    short_end = short["end"]
    duration = short_end - short_start

    out_path = os.path.join(
        OUTPUT_DIR,
        f"short_{short_id:02d}.wav"
    )

    # Build ffmpeg inputs and filters
    inputs = [
        "-f", "lavfi",
        "-i", f"anullsrc=channel_layout=mono:sample_rate=16000:d={duration}"
    ]

    filter_parts = []
    amix_inputs = ["[0:a]"]

    idx = 1
    for seg in short["segments"]:
        seg_audio = seg["audio"]
        offset_ms = int((seg["start"] - short_start) * 1000)

        inputs.extend(["-i", seg_audio])

        filter_parts.append(
            f"[{idx}:a]adelay={offset_ms}|{offset_ms}[a{idx}]"
        )
        amix_inputs.append(f"[a{idx}]")
        idx += 1

    filter_complex = ";".join(filter_parts) + ";" + "".join(amix_inputs) + \
                     f"amix=inputs={len(amix_inputs)}:dropout_transition=0"

    subprocess.run(
        [
            "ffmpeg", "-y",
            *inputs,
            "-filter_complex", filter_complex,
            out_path
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )


def build_all():
    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        shorts = json.load(f)

    for short in tqdm(shorts, desc="Building short audios"):
        build_short_audio(short)

    print("✅ All Hindi short audios built")


if __name__ == "__main__":
    build_all()
