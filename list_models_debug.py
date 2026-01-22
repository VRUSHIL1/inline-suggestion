# list_models_debug.py
import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()

# quick_test_generate.py
import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model_name = os.getenv("GEMINI_MODEL", "models/gemini-2.5-flash")
if not model_name.startswith("models/"):
    model_name = "models/" + model_name

print("Using model:", model_name)
m = genai.GenerativeModel(model_name)

resp = m.generate_content(
    contents=[{"text": "Finish this sentence: The quick brown fox"}],
    generation_config={"max_output_tokens": 200, "temperature": 0.2}
)

# defensive print
print("Response object:", resp)
try:
    print("Text:", getattr(resp, "text", None) or resp.get("text") if isinstance(resp, dict) else None)
except Exception:
    pass
