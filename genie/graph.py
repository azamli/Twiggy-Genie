"""Agent flow: confirmation check -> LLM -> tools (MCP) -> jawab.

place_order LLM ko diya hi nahi jata. Sirf user ke "yes" par code call karta hai.
"""
import json
import os
import re

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from backend.metrics import TOOL_CALLS

from . import agent
from .memory import get_session
from .prompts import SYSTEM

MCP_URL = os.getenv("MCP_URL", "http://127.0.0.1:8000/mcp")
MAX_STEPS = 8
YES = {"yes", "y", "yes please", "confirm", "ok", "okay", "haan", "ha", "han",
       "haan ji", "yes order", "order kar do", "kar do", "place order"}


def is_yes(text: str) -> bool:
    return re.sub(r"[^a-z ]", "", text.lower()).strip() in YES


def preview_text(p: dict) -> str:
    """Preview code banata hai, taaki price aur total LLM na badle."""
    lines = [f"- {i['quantity']} x {i['name']} = ₹{i['price'] * i['quantity']}" for i in p["items"]]
    note = "\nNote: this is above your default budget." if p["over_budget"] else ""
    return "Your order:\n" + "\n".join(lines) + f"\nTotal: ₹{p['total']}{note}\nType 'yes' to place the order."


def compact(name: str, result) -> str:
    """Small tool results keep us under free-tier token limits."""
    data = result.structuredContent
    if result.isError or not data:
        return result_text(result)
    if name == "get_menu":
        keep = ("id", "name", "price", "veg_type", "spice_level", "eta_minutes", "allergens")
        data = {**data, "dishes": [{k: d[k] for k in keep} for d in data["dishes"] if not d["blocked_reason"]]}
    return json.dumps(data, separators=(",", ":"))


def cards(name: str, result, max_price) -> list:
    """Dishes to show as picture cards. Data comes from the tool, not from the LLM."""
    data = result.structuredContent
    if result.isError or not data or name not in ("search_restaurants", "get_menu"):
        return []
    found, seen = [], set()
    rows = data.get("dishes")
    if not rows and data.get("cheapest_over_budget"):
        rows, max_price = data["cheapest_over_budget"], None
    for d in rows or []:
        key = (d["name"], d["price"])
        if d.get("blocked_reason") or key in seen or (max_price and d["price"] > max_price):
            continue
        seen.add(key)
        found.append({"id": d["id"], "name": d["name"], "price": d["price"], "veg_type": d["veg_type"],
                      "restaurant": d.get("restaurant") or data.get("name")})
    return found[:8]


def result_text(result) -> str:
    return "\n".join(c.text for c in result.content if c.type == "text")


async def run(user, token: str, message: str):
    """Events deta hai: {"type": "tool" | "reply", ...}"""
    state = get_session(user.id)
    async with streamablehttp_client(MCP_URL, headers={"Authorization": f"Bearer {token}"}) as (read, write, _):
        async with ClientSession(read, write) as mcp:
            await mcp.initialize()
            state.history.append({"role": "user", "content": message})

            def reply(text):
                state.history.append({"role": "assistant", "content": text})
                return {"type": "reply", "text": text}

            if state.pending and is_yes(message):
                pending = state.pending
                if pending["needs_extra_confirmation"] and not state.large_ok:
                    state.large_ok = True
                    yield reply(f"Total ₹{pending['total']} is above ₹2,000. Are you sure? Type 'yes' again.")
                    return
                args = {"confirmation_id": pending["confirmation_id"], "confirm_large": state.large_ok}
                yield {"type": "tool", "name": "place_order", "args": args}
                result = await mcp.call_tool("place_order", args)
                TOOL_CALLS.labels("place_order", str(not result.isError).lower()).inc()
                state.pending, state.large_ok = None, False
                if result.isError:
                    yield reply(f"Order failed: {result_text(result)}")
                else:
                    order = result.structuredContent
                    yield reply(f"Order #{order['order_id']} placed. Status: {order['status']}")
                return
            state.pending, state.large_ok = None, False  # "yes" ke alawa kuch bhi = purana preview cancel

            tools = [{"type": "function", "function": {
                        "name": t.name, "description": t.description, "parameters": t.inputSchema}}
                     for t in (await mcp.list_tools()).tools if t.name != "place_order"]
            allowed = {t["function"]["name"] for t in tools}
            system = SYSTEM.format(diet=user.diet, allergens=user.allergens,
                                   city=user.city, budget=user.budget)
            # sirf text history: tool messages agle turn mein nahi jate, cart server par hai
            messages = [{"role": "system", "content": system}, *state.history[-12:]]

            dishes, max_price = [], None
            for _ in range(MAX_STEPS):
                answer = await agent.call_llm(messages, tools)
                yield {"type": "usage", **answer.pop("usage", {})}
                calls = answer.get("tool_calls")
                if not calls:
                    if dishes:
                        yield {"type": "dishes", "items": dishes}
                    yield reply(answer.get("content") or "Could you tell me a bit more?")
                    return
                messages.append({"role": "assistant", "content": answer.get("content"), "tool_calls": calls})
                for call in calls:
                    name = call["function"]["name"]
                    try:
                        args = json.loads(call["function"]["arguments"] or "{}")
                        if name not in allowed:
                            raise ValueError("Tool not allowed")
                        yield {"type": "tool", "name": name, "args": args}
                        result = await mcp.call_tool(name, args)
                        TOOL_CALLS.labels(name, str(not result.isError).lower()).inc()
                        content = compact(name, result)
                        max_price = args.get("max_price", max_price)
                        dishes = cards(name, result, max_price) or dishes
                        if name == "preview_order" and not result.isError:
                            state.pending = result.structuredContent
                            yield reply(preview_text(state.pending))
                            return
                    except ValueError as exc:
                        content = f"Error: {exc}"
                    messages.append({"role": "tool", "tool_call_id": call["id"], "content": content})
            yield reply("I could not finish that. Could you say it more simply?")
