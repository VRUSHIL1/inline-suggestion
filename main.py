# main.py
import os
import logging
from typing import Optional, Any

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Load .env (if present)
load_dotenv()

# Logging for debugging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Use LiteLLM completion
from litellm import completion

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not GEMINI_API_KEY and not OPENAI_API_KEY:
    raise RuntimeError(
        "Set GEMINI_API_KEY (preferred) or OPENAI_API_KEY in environment or .env "
        "(example: GEMINI_API_KEY=ya29... )"
    )

if GEMINI_API_KEY and not OPENAI_API_KEY:
    logger.info("Using GEMINI_API_KEY for Gemini provider via LiteLLM.")
elif GEMINI_API_KEY and OPENAI_API_KEY:
    logger.info("GEMINI_API_KEY found. Both GEMINI_API_KEY and OPENAI_API_KEY are present; GEMINI will be used.")
else:
    logger.warning(
        "GEMINI_API_KEY not found — falling back to OPENAI_API_KEY. "
        "Ensure GEMINI_API_KEY is set if you want to call Gemini models."
    )

app = FastAPI()

# Adjust for your frontend origin(s) in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000", "http://localhost:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return FileResponse("static/index.html")


class SuggestRequest(BaseModel):
    text: str
    cursor: Optional[int] = 0


# helper: get last N words from substring before cursor
def get_n_words_of(text: str, n: int, position: str = "last") -> str:
    words = text.split()
    if len(words) <= n:
        return text
    if position == "first":
        return " ".join(words[:n])
    else:  # position == "last"
        return " ".join(words[-n:])


def extract_text(resp):
    try:
        if isinstance(resp, dict):
            c = resp.get("choices", [{}])[0]
            return c.get("text") or c.get("message", {}).get("content", "") or ""
        if hasattr(resp, "choices") and resp.choices:
            first = resp.choices[0]
            return getattr(first, "text", None) or \
                   getattr(getattr(first, "message", None), "content", "") or ""
    except:
        pass
    return ""


@app.post("/suggest")
async def suggest(payload: SuggestRequest, request: Request):
    full_text = (payload.text or "")
    cursor = max(0, min(len(full_text), int(payload.cursor or 0)))

    # Split around cursor
    before = full_text[:cursor]
    after = full_text[cursor:]

    # take last 80 words before cursor, and first 50 words after cursor for context
    ctx_before = get_n_words_of(before, 80, "last")
    ctx_after = get_n_words_of(after, 50, "first")

    # Compose prompt for Completions API (marker ▮ shows cursor location)
    completions_prompt = (
        "You are an inline autocomplete engine.\n"
        "Your ONLY task is to insert the minimal text at the cursor (▮) to naturally continue the user's text.\n"
        "\n"
        "RULES:\n"
        "- Only output the text to insert at ▮.\n"
        "- Do NOT repeat any existing text before or after the cursor.\n"
        "- Do NOT change or rewrite existing text.\n"
        "- Continue ONLY the current sentence or word; no new ideas, no new topics.\n"
        "- If the user is typing a word, finish only that word.\n"
        "- If a full word is already complete, suggest the next 1–3 natural words.\n"
        "- Keep the suggestion SHORT and NATURAL.\n"
        "- Preserve spacing and punctuation.\n"
        "- if the very first word before cursor is not space then always add a space in the beggining of the generated suggestions."
        "- No code fences, no explanations, no quotation marks.\n"
        "Context before cursor:\n"
        f"{ctx_before}\n\n"
        "CURSOR▮\n\n"
        "Context after cursor:\n"
        f"{ctx_after}\n\n"
        "Return the minimal continuation that should be inserted at ▮ (no code fences, no commentary).\n"
    )

    try:
        # Use LiteLLM's completion helper with Gemini model name.
        # LiteLLM picks up GEMINI_API_KEY from environment if configured.
        resp = completion(
            model="gemini/gemini-2.0-flash",
            messages=[{"role": "user", "content": completions_prompt}],
            max_tokens=30,          
            temperature=0.3,
            # stream=False          
        )

    except Exception:
        logger.exception("Gemini/LiteLLM request failed")
        raise HTTPException(status_code=502, detail="Upstream API error")

    # Extract text - be defensive about response shape (Gemini may return candidates/output)
    suggestion = ""
    try:
        suggestion = extract_text(resp) or ""
    except Exception:
        logger.exception("Failed extracting completion text")
        suggestion = ""

    # Clean up the suggestion text
    suggestion = (suggestion or "").strip()

    return PlainTextResponse(suggestion)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
