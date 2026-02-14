import json
import os
import asyncio
import subprocess
import edge_tts
from tqdm import tqdm

INPUT_JSON = "data/shorts_hi.json"
OUTPUT_DIR = "audio/hindi_segments"

VOICE = "hi-IN-SwaraNeural"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def match_duration_ffmpeg(audio_path, target_duration):
    """
    Stretch / compress audio using ffmpeg to match target_duration (seconds)
    """
    # Get current duration
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_path
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    current_duration = float(result.stdout.strip())

    if current_duration <= 0 or target_duration <= 0:
        return

    speed = current_duration / target_duration

    temp_out = audio_path.replace(".wav", "_tmp.wav")

    # atempo supports 0.5–2.0, chain if needed
    filters = []
    while speed > 2.0:
        filters.append("atempo=2.0")
        speed /= 2.0
    while speed < 0.5:
        filters.append("atempo=0.5")
        speed /= 0.5

    filters.append(f"atempo={speed}")
    filter_str = ",".join(filters)

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", audio_path,
            "-filter:a", filter_str,
            temp_out
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    os.replace(temp_out, audio_path)


async def generate_tts_async(text, out_path):
    communicate = edge_tts.Communicate(
        text=text,
        voice=VOICE
    )
    await communicate.save(out_path)


def generate_tts():
    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        shorts = json.load(f)

    seg_counter = 1

    for short in tqdm(shorts, desc="Generating Hindi TTS"):
        for seg in short["segments"]:
            text = seg["hindi"]
            target_duration = seg["end"] - seg["start"]

            out_path = os.path.join(
                OUTPUT_DIR,
                f"seg_{seg_counter:04d}.wav"
            )

            asyncio.run(generate_tts_async(text, out_path))

            match_duration_ffmpeg(out_path, target_duration)

            seg["audio"] = out_path
            seg_counter += 1

    with open(INPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(shorts, f, indent=2, ensure_ascii=False)

    print("✅ Hindi TTS generated (edge-tts + ffmpeg timing)")


if __name__ == "__main__":
    generate_tts()
