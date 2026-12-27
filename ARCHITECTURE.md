# Architecture

```
React app ── REST ──► FastAPI ──► services ──► database
    │                    ▲            ▲
    └── /api/chat ──► Genie ── MCP ── /mcp ◄── Claude, Cursor, Inspector
```

API and MCP tools call the same `backend/services`, so both get the same safety checks.

## Why the confirmation id lives in code

A prompt can be ignored or injected. `ordering.place_order` checks that the id belongs to the
user, is unused, is under 5 minutes old and still matches the cart. It is claimed atomically,
so one id places one order.

## How Genie decides to ask or act

The prompt asks for one short question when a request is vague. Ordering is not the LLM's
decision: it never receives `place_order`. The code calls it only when the next message is a
clear yes to a preview, and asks twice above ₹2,000.

## Guardrails

- Allergen and diet checks run on add, preview and place.
- Restaurant descriptions are never sent through the API or MCP.
- Restaurant and dish names are still untrusted text; the code checks above do not depend on them.
- Owner-added restaurants stay hidden until an admin approves them.
