import subprocess
import os

INPUT_VIDEO = "input/long.mp4"
OUTPUT_AUDIO = "audio/extracted.wav"

os.makedirs("audio", exist_ok=True)

def extract_audio():
    cmd = [
        "ffmpeg",
        "-y",
        "-i", INPUT_VIDEO,
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        OUTPUT_AUDIO
    ]
    subprocess.run(cmd, check=True)
    print("✅ Audio extracted:", OUTPUT_AUDIO)

if __name__ == "__main__":
    extract_audio()
