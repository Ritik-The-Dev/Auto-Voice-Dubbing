import json
import os
from tqdm import tqdm
from google import genai

INPUT_SHORTS = "data/shorts.json"
OUTPUT_SHORTS_HI = "data/shorts_hi.json"

BATCH_SIZE = 60  # 👈 your requirement

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)

def extract_text(response):
    if response.text:
        return response.text

    # Fallback for structured responses
    try:
        return response.candidates[0].content.parts[0].text
    except Exception:
        return None


def extract_json_array(text):
    """
    Safely extract the first JSON array from text.
    Handles extra trailing garbage from LLMs.
    """
    start = text.find("[")
    end = text.rfind("]")

    if start == -1 or end == -1 or end <= start:
        raise RuntimeError("❌ No valid JSON array found")

    json_text = text[start:end + 1]
    return json.loads(json_text)


def translate_batch(texts):
    numbered_input = "\n".join(
        [f"{i+1}. {t}" for i, t in enumerate(texts)]
    )

    prompt = f"""
Translate the following English dialogues into SPOKEN Hindi.

Rules:
- Natural, conversational Hindi (YouTube dubbing style)
- Avoid formal or literary Hindi
- Keep length close to original
- Preserve order exactly
- Output ONLY a JSON array of strings
- Do NOT add explanations

English dialogues:
{numbered_input}
"""

    response = client.models.generate_content(
        model="models/gemini-flash-latest",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "temperature": 0.3
        }
    )

    raw_text = extract_text(response)

    if not raw_text:
        raise RuntimeError("❌ Gemini returned empty response")

    try:
        translations = extract_json_array(raw_text)
    except Exception as e:
        print("⚠️ RAW RESPONSE FROM GEMINI:")
        print(raw_text)
        raise RuntimeError("❌ Failed to extract valid JSON array") from e

    if not isinstance(translations, list):
        raise RuntimeError("❌ Gemini response is not a JSON array")

    if len(translations) != len(texts):
        raise RuntimeError(
            f"❌ Translation count mismatch: expected {len(texts)}, got {len(translations)}"
        )

    return translations

def translate():
    with open(INPUT_SHORTS, "r", encoding="utf-8") as f:
        shorts = json.load(f)

    # Flatten all segments but keep references
    all_segments = []
    for short in shorts:
        for seg in short["segments"]:
            all_segments.append(seg)

    print(f"🔢 Total segments: {len(all_segments)}")

    # Process in batches
    for i in tqdm(range(0, len(all_segments), BATCH_SIZE), desc="Translating"):
        batch = all_segments[i:i + BATCH_SIZE]
        texts = [seg["text"] for seg in batch]

        hindi_texts = translate_batch(texts)

        for seg, hi in zip(batch, hindi_texts):
            seg["hindi"] = hi.strip()

    with open(OUTPUT_SHORTS_HI, "w", encoding="utf-8") as f:
        json.dump(shorts, f, indent=2, ensure_ascii=False)

    print("✅ Batched Hindi translation completed")


if __name__ == "__main__":
    translate()
