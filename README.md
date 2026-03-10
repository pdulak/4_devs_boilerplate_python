# AI Devs 4 - Python Boilerplate

Python equivalent of the 4_boiler_js boilerplate for the AI Devs 4 course. Demonstrates three patterns: structured output, function calling (agentic loop), and an HTTP server with session memory.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
```

## Running examples

```bash
# From project root, with venv activated:
python 01_structured_output/main.py
python 02_function_calling/main.py
```

## 03-http-server - exposing the server publicly

The server needs a public URL so the Hub can reach it. Use [pinggy](https://pinggy.io) (no install needed):

**Step 1 - start the tunnel** (in a separate terminal):

```bash
ssh -p 443 -R0:127.0.0.1:3000 free.pinggy.io
```

Copy the HTTPS URL printed in the output, e.g. `https://xyz.a.pinggy.io`.

**Step 2 - start the server** with that URL:

```bash                           
SERVER_URL=https://xyz.a.pinggy.io python 03_http_server/main.py
```

**OR without Hub registration, for local testing:**

```bash
python 03_http_server/main.py
```

## Testing HTTP server

```bash
curl -X POST http://127.0.0.1:3000 \
  -H "Content-Type: application/json" \
  -d '{"sessionID":"test-001","msg":"What is the current date and time?"}'
```

## Project structure

- `shared/` - Shared utilities (logger, LLM client, session logger, types)
- `01_structured_output/` - Extract structured data from text using Pydantic + instructor
- `02_function_calling/` - Agentic loop with tool calls (datetime, calculator, weather)
- `03_http_server/` - HTTP server with per-session conversation memory and hub registration
- `logs/` - Auto-created, gitignored session JSON logs

## Library mapping (JS -> Python)

| JS | Python |
|----|--------|
| `openai` | `openai` |
| `@instructor-ai/instructor` | `instructor` |
| `zod` | `pydantic` |
| `chalk` | `rich` |
| `dotenv` | `python-dotenv` |
| Node `http` | `http.server` |
| `fetch` | `httpx` |
