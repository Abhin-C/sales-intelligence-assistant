import json

import httpx

from .. import config

PROMPT = """You are a senior sales analyst. Using ONLY the JSON data below (currency: INR), write a concise
business report in plain text with these sections:
1. Executive summary (2-3 sentences)
2. Sales trend (month-over-month growth and what it means)
3. Customer insights (who contributes most, concentration risk)
4. Product insights (best sellers, fast-moving products)
5. Recommended actions (3-5 bullet points, specific and practical)
6. Forecast outlook (1-2 sentences)
Keep it under 300 words. Do not invent numbers that are not in the data.

DATA:
{data}
"""


def build_context(dash: dict, forecast: dict) -> dict:
    return {
        "overview": dash["overview"],
        "month_over_month": dash["growth"],
        "monthly_revenue": dash["monthly"],
        "top_customers": dash["top_customers"],
        "top_products": dash["top_products"],
        "fast_moving_products": dash["fast_moving_products"],
        "forecast": forecast,
    }


def generate_insights(ctx: dict) -> dict:
    provider = config.AI_PROVIDER
    prompt = PROMPT.format(data=json.dumps(ctx, indent=2, default=str))
    try:
        if provider == "gemini" and config.GEMINI_API_KEY:
            return {"provider": f"Gemini ({config.GEMINI_MODEL})", "summary": _gemini(prompt)}
        if provider == "openai" and config.OPENAI_API_KEY:
            return {"provider": f"OpenAI ({config.OPENAI_MODEL})", "summary": _openai(prompt)}
        note = None if provider == "mock" else f"{provider} API key not set - showing rule-based summary."
    except httpx.HTTPStatusError as exc:
        note = f"AI error {exc.response.status_code}: {exc.response.text[:250]}"
    except Exception as exc:  # network / quota / bad key -> graceful fallback
        note = f"AI service unavailable ({type(exc).__name__}) - showing rule-based summary."
    return {"provider": "Rule-based (no LLM)", "summary": _rule_based(ctx), "note": note}


def _gemini(prompt: str) -> str:
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
           f"{config.GEMINI_MODEL}:generateContent")
    r = httpx.post(url, params={"key": config.GEMINI_API_KEY}, timeout=45,
                   json={"contents": [{"parts": [{"text": prompt}]}]})
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()


def _openai(prompt: str) -> str:
    r = httpx.post("https://api.openai.com/v1/chat/completions", timeout=45,
                   headers={"Authorization": f"Bearer {config.OPENAI_API_KEY}"},
                   json={"model": config.OPENAI_MODEL, "temperature": 0.3,
                         "messages": [{"role": "user", "content": prompt}]})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


def _rule_based(ctx: dict) -> str:
    ov, g = ctx["overview"], ctx["month_over_month"]
    tc, tp, fm, fc = ctx["top_customers"], ctx["top_products"], ctx["fast_moving_products"], ctx["forecast"]
    lines = [f"Executive summary: Total revenue is INR {ov['total_revenue']:,.0f} from "
             f"{ov['total_orders']} orders and {ov['unique_customers']} customers "
             f"(average order INR {ov['avg_order_value']:,.0f})."]
    if g.get("growth_pct") is not None:
        d = "grew" if g["growth_pct"] >= 0 else "declined"
        lines.append(f"Sales trend: Revenue {d} {abs(g['growth_pct']):.1f}% from {g['previous_month']} "
                     f"to {g['current_month']}.")
    if tc:
        top3 = sum(c["share_pct"] for c in tc[:3])
        lines.append(f"Customer insights: {tc[0]['name']} is the largest customer "
                     f"({tc[0]['share_pct']:.1f}% of revenue); the top 3 account for {top3:.1f}%.")
    if tp:
        fast = f" Fastest-moving by units: {fm[0]['name']} ({fm[0]['units']} units)." if fm else ""
        lines.append(f"Product insights: {tp[0]['name']} leads revenue at INR {tp[0]['revenue']:,.0f}.{fast}")
    acts = ["Reward and retain the top customers with loyalty pricing or account reviews."]
    if tc and sum(c["share_pct"] for c in tc[:3]) > 50:
        acts.append("Revenue is concentrated in few customers - acquire new accounts to reduce risk.")
    if fm:
        acts.append(f"Keep {fm[0]['name']} well stocked and consider bundling it with slower products.")
    if g.get("growth_pct") is not None and g["growth_pct"] < 0:
        acts.append("Investigate the latest month's decline (pricing, stock-outs, lost customers).")
    lines.append("Recommended actions:\n" + "\n".join(f"- {a}" for a in acts))
    if fc.get("available"):
        lines.append(f"Forecast outlook: Next month ({fc['next_month']}) is projected at "
                     f"INR {fc['predicted_revenue']:,.0f} (range {fc['lower_bound']:,.0f} - {fc['upper_bound']:,.0f}).")
    return "\n\n".join(lines)
