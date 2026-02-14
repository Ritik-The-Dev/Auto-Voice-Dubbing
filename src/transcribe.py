from faster_whisper import WhisperModel
import json
import os

AUDIO_PATH = "audio/extracted.wav"
OUTPUT_JSON = "data/transcript.json"

os.makedirs("data", exist_ok=True)

def transcribe():
    print("🔄 Loading model...")
    model = WhisperModel(
        "small",
        device="cpu",
        compute_type="int8"
    )

    print("🎙️ Transcribing...")
    segments, info = model.transcribe(AUDIO_PATH)

    results = []
    seg_id = 1

    for seg in segments:
        text = seg.text.strip()
        if not text:
            continue

        results.append({
            "id": seg_id,
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": text
        })
        seg_id += 1

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"✅ Done. Segments: {len(results)}")

if __name__ == "__main__":
    transcribe()
