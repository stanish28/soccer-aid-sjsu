"""Brand agent: name, tagline, colors and which .com domains are free. Owner: lane C."""

import asyncio
import re

import aiohttp

from uagents import Context

from launchkit import llm
from launchkit.models import Brief
from launchkit.worker import make_worker

_SYSTEM = (
    "You name small consumer brands. Given a product and city, propose 3 distinct brand names. "
    'Return {"options": [{"name": str, "tagline": str}], "colors": [str, str, str]} where colors are '
    "hex codes for background, text and accent with good contrast. Names: 1 or 2 words, easy to spell, "
    "no existing famous brands. Taglines: at most 8 words, using only the product and city given; "
    "do not claim materials or methods (hand-fired, organic, handmade and so on) unless the product says so."
)
_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
DEFAULT_COLORS = ["#FAF7F2", "#1F2933", "#C2410C"]
RDAP = "https://rdap.verisign.com/com/v1/domain/"  # the .com registry itself: 404 means nobody holds it


def domain_ideas(name: str, product: str = "") -> list[str]:
    base = re.sub(r"[^a-z0-9]", "", name.lower())
    if not base:
        return []
    word = next((w for w in reversed(re.findall(r"[a-z]+", product.lower())) if len(w) > 2), "")
    ideas = [base, f"shop{base}", f"get{base}"] + ([f"{base}{word}"] if word and word not in base else [])
    return [f"{d[:63]}.com" for d in dict.fromkeys(ideas)]


async def check_domains(domains: list[str]) -> list[dict]:
    """[{"domain", "available"}]: True only when the registry says it isn't registered, None if unsure."""
    async def one(session, domain):
        try:
            async with session.get(RDAP + domain) as response:
                return {"domain": domain, "available": {404: True, 200: False}.get(response.status)}
        except (aiohttp.ClientError, asyncio.TimeoutError):
            return {"domain": domain, "available": None}
    timeout = aiohttp.ClientTimeout(total=3)  # a nice-to-have: never hold up the brand
    async with aiohttp.ClientSession(timeout=timeout, trust_env=True) as session:
        return list(await asyncio.gather(*(one(session, d) for d in domains)))


async def run(ctx: Context, brief: Brief, inputs: dict) -> tuple[str, dict]:
    reply = await llm.chat_json(_SYSTEM, f"Product: {brief.product}\nCity: {brief.location}", max_tokens=400)
    options = [o for o in (reply or {}).get("options", [])
               if isinstance(o, dict) and str(o.get("name") or "").strip()]
    if not options:
        raise RuntimeError("couldn't generate brand names (is ASI1_API_KEY set?)")
    colors = [c for c in (reply or {}).get("colors", []) if isinstance(c, str) and _HEX.match(c)]
    if len(colors) != 3:
        colors = DEFAULT_COLORS
    options = [{"name": str(o["name"]).strip(), "tagline": str(o.get("tagline") or "").strip()}
               for o in options[:3]]
    pick = options[0]
    others = ", ".join(o["name"] for o in options[1:])
    summary = f"**{pick['name']}**: {pick['tagline']}" + (f" Other options: {others}." if others else "")
    domains = await check_domains(domain_ideas(pick["name"], brief.product))
    free = [d["domain"] for d in domains if d["available"]]
    if free:
        summary += f" Unregistered right now: {', '.join(free[:2])}."
    elif any(d["available"] is False for d in domains):
        summary += " The obvious .com names are taken; your site works on its free Vercel address meanwhile."
    return summary, {"name": pick["name"], "tagline": pick["tagline"], "options": options, "colors": colors,
                     "domains": domains}


agent = make_worker("brand", run)

if __name__ == "__main__":
    agent.run()
