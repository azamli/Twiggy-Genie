# Twiggy Genie
Live Link--https://twiggy-genie-qirc.onrender.com

Order food from any AI assistant over MCP, or from the Genie web app.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env          # fill in the LLM values
python -m backend.seed
uvicorn backend.main:app --reload --env-file .env
```

Frontend, in a second terminal:

```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

## Get a test token

```bash
curl -X POST http://127.0.0.1:8000/api/eval/token \
  -H "Content-Type: application/json" \
  -d '{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}'
```

## MCP

Endpoint: `/mcp` (Streamable HTTP), header `Authorization: Bearer <token>`.
Try it with `npx @modelcontextprotocol/inspector`.

Tools: `search_restaurants`, `get_menu`, `add_to_cart`, `view_cart`, `preview_order`,
`place_order`, `track_order`, `cancel_order`.

`add_to_cart` sets the final quantity of a dish (0 removes it).

## Tests and evals

```bash
python -m pytest
python evaluations/eval.py --delay 5    # server must be running
```

### Eval results

Not run with a real model yet. Paste `evaluations/results.md` here.

## Known limitations

- Spoken budget and time limits (“under ₹300”, “in 30 minutes”) rely on the LLM and are not enforced in code.
- External MCP clients are trusted to ask the user before `place_order` and before setting `confirm_large`.
- Chat memory is in process memory and is lost on restart.
- Open or closed comes from `is_open`; `open_hours` is not checked.
- Order status is polled, not pushed into the chat.
