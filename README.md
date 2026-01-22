# Inline Suggestion API

A FastAPI-based inline text completion service powered by multiple AI models including Google's Gemini and OpenAI models via LiteLLM.

## Features

- Real-time text completion suggestions
- Context-aware completions based on cursor position
- Minimal, natural text continuations
- CORS-enabled for web frontend integration
- Support for multiple AI models (Gemini, OpenAI) through LiteLLM

## Setup

1. **Install dependencies:**
   ```bash
   pip install fastapi uvicorn google-generativeai python-dotenv litellm
   ```

2. **Set up environment variables:**
   Create a `.env` file:
   ```
   # For Gemini
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=models/gemini-2.5-flash
   
   # For OpenAI
   OPENAI_API_KEY=your_openai_api_key_here
   OPENAI_MODEL=gpt-4o-mini
   ```

3. **Run the server:**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## API Endpoints

### POST /suggest

Generates text completion suggestions based on input text and cursor position.

**Request:**
```json
{
  "text": "The quick brown fox",
  "cursor": 19
}
```

**Response:**
Plain text suggestion to insert at cursor position.

### GET /

Serves the static HTML frontend (if available in `static/index.html`).

## Configuration

- **GEMINI_API_KEY**: Your Google AI API key
- **GEMINI_MODEL**: Gemini model to use (default: `models/gemini-2.5-flash`)
- **OPENAI_API_KEY**: Your OpenAI API key
- **OPENAI_MODEL**: OpenAI model to use (default: `gpt-4o-mini`)
- **Port**: 8000 (configurable in main.py)
- **CORS Origins**: Configured for localhost development

## Supported Models

Thanks to LiteLLM integration, this API supports:
- **Google Gemini**: `models/gemini-2.5-flash`, `models/gemini-pro`
- **OpenAI**: `gpt-4o-mini`, `gpt-4`, `gpt-3.5-turbo`
- **And many more** through LiteLLM's unified interface

## How It Works

1. Takes input text and cursor position
2. Extracts context before and after cursor (80 words before, 50 after)
3. Sends context to the configured AI model with specific completion instructions
4. Returns minimal, natural text continuation
5. Focuses on completing current word/sentence only