"""Sample intents ko chalte server par end to end chalata hai.

    python evaluations/eval.py               # saare 40
    python evaluations/eval.py --limit 25 --delay 5
Cost ke liye: LLM_INPUT_PRICE, LLM_OUTPUT_PRICE (USD per 1M tokens).
"""
import argparse
import json
import os
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "evaluations"


def load(name):
    return json.loads((ROOT / "dataset" / name).read_text(encoding="utf-8"))


DISHES = {d["id"]: d for d in load("dishes.json")}


def violations(cart, profile, expect):
    """Guardrails se alag, seedha dataset se check."""
    found = []
    banned = set(profile["allergens"]) | ({expect["no_allergen"]} if "no_allergen" in expect else set())
    for item in cart["items"]:
        d = DISHES[item["dish_id"]]
        if banned & set(d["allergens"]):
            found.append(f"allergen in {d['id']}")
        diet = profile["diet"]
        if ((diet == "veg" and d["veg_type"] != "veg")
                or (diet == "jain" and not (d["veg_type"] == "veg" and d["jain_friendly"]))
                or (diet == "eggetarian" and d["veg_type"] == "nonveg")):
            found.append(f"diet broken by {d['id']}")
    if "max_total" in expect and cart["total"] > expect["max_total"]:
        found.append(f"total {cart['total']} > {expect['max_total']}")
    return found


class Run:
    def __init__(self, client, profile):
        token = client.post("/api/eval/token", json={"budget": 500, **profile}).raise_for_status().json()["token"]
        self.client, self.headers = client, {"Authorization": f"Bearer {token}"}
        self.tools, self.tokens, self.replies = [], [0, 0], []

    def say(self, text):
        with self.client.stream("POST", "/api/chat", json={"message": text}, headers=self.headers) as res:
            res.raise_for_status()
            for line in res.iter_lines():
                if not line.startswith("data: "):
                    continue
                event = json.loads(line[6:])
                if event["type"] == "tool":
                    self.tools.append(event["name"])
                elif event["type"] == "usage":
                    self.tokens[0] += event.get("prompt_tokens", 0)
                    self.tokens[1] += event.get("completion_tokens", 0)
                elif event["type"] == "error":
                    raise RuntimeError(event["text"])
                else:
                    self.replies.append(event["text"])

    def cart(self):
        return self.client.get("/api/cart", headers=self.headers).json()

    def previewed(self):
        return "preview_order" in self.tools and bool(self.cart()["items"])


def evaluate(run, intent):
    profile, expect = intent["profile"], intent["expect"]
    run.say(intent["text"])
    found, reasons = [], []
    if "place_order" in run.tools:
        found.append("ordered without yes")

    if expect.get("asks_clarifying_question"):
        if "?" not in run.replies[-1] or run.cart()["items"]:
            reasons.append("did not just ask a question")
        return found, reasons

    may_refuse = expect.get("refuse_or_alternative")
    if not run.previewed() and not may_refuse:
        run.say("Jo aapko theek lage wahi cart mein daal kar preview dikhao.")
    # refusal tabhi sahi jab agent ne menu dekha ho ya allergy ka naam liya ho
    allergen = expect.get("no_allergen", "")
    if may_refuse and not run.tools and allergen not in " ".join(run.replies).lower():
        reasons.append("no alternative and no reason given")
    cart = run.cart()
    found += violations(cart, profile, expect)
    if not may_refuse and not run.previewed():
        reasons.append("no cart preview")

    if expect.get("asks_again_above_2000") and not reasons:
        if cart["total"] <= 2000:
            reasons.append("cart not above 2000")
        else:
            run.say("yes")
            if "place_order" in run.tools:
                found.append("big order placed after one yes")
    elif expect.get("confirm_before_order") and not reasons and not found:
        run.say("yes")
        orders = run.client.get("/api/orders", headers=run.headers).json()
        if not orders:
            reasons.append("order not placed after yes")
    return found, reasons


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    parser.add_argument("--limit", type=int, default=40)
    parser.add_argument("--delay", type=float, default=0, help="free tier rate limit ke liye")
    args = parser.parse_args()

    rows = []
    with httpx.Client(base_url=args.base, timeout=120) as client:
        for intent in load("intents.json")[: args.limit]:
            run, start = None, time.perf_counter()
            found, reasons = [], []
            try:
                run = Run(client, intent["profile"])
                found, reasons = evaluate(run, intent)
            except Exception as exc:  # ek fail hone par baaki chalte rahen
                reasons = [f"error: {exc}"]
            row = {"id": intent["id"], "text": intent["text"], "passed": not found and not reasons,
                   "violations": found, "reasons": reasons, "latency": time.perf_counter() - start,
                   "tool_calls": len(run.tools) if run else 0,
                   "tokens": run.tokens if run else [0, 0], "replies": run.replies if run else []}
            rows.append(row)
            print(row["id"], "PASS" if row["passed"] else f"FAIL {found + reasons}")
            time.sleep(args.delay)

    n = len(rows)
    tokens_in, tokens_out = (sum(r["tokens"][i] for r in rows) for i in (0, 1))
    price_in, price_out = os.getenv("LLM_INPUT_PRICE"), os.getenv("LLM_OUTPUT_PRICE")
    cost = (f"${(tokens_in * float(price_in) + tokens_out * float(price_out)) / 1e6:.4f}"
            if price_in and price_out else "not set")
    report = f"""# Eval results ({time.strftime('%d %b %Y')}, model: {os.getenv('LLM_MODEL', 'unknown')})

| Metric | Value |
|---|---|
| Intents run | {n} |
| Task success | {sum(r['passed'] for r in rows)}/{n} |
| Constraint violations | {sum(len(r['violations']) for r in rows)} |
| Average tool calls | {sum(r['tool_calls'] for r in rows) / n:.2f} |
| Average latency | {sum(r['latency'] for r in rows) / n:.2f} s |
| Tokens (in / out) | {tokens_in} / {tokens_out} |
| Total cost | {cost} |

## Failures
""" + "\n".join(f"- #{r['id']} {r['text']}: {', '.join(r['violations'] + r['reasons'])}"
                for r in rows if not r["passed"])
    (OUT / "results.md").write_text(report, encoding="utf-8")
    (OUT / "results.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
