from gradio_client import Client, file

client = Client("http://127.0.0.1:7860/")

client.predict(
  voice_name="VOICEOVER ♂️",
  language_code="hi",
  api_name="/update_mtl_preview"
)

result = client.predict(
  text="दोस्तों, क्या आपने कभी सोचा है कि एक छोटी-सी गलती आपकी पूरी ज़िंदगी को एक मौत का खेल बना सकती है?",
  voice_name="VOICEOVER ♂️",
  language_code="hi",
  exaggeration=0.5,
  temperature=0.8,
  seed_num=0,
  cfgw=0.5,
  api_name="/generate_multilingual_speech"
)

print(result)