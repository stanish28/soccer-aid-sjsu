"""Brand agent: name, tagline and colors. Owner: person 3 (domain checks still to add)."""

import re

from uagents import Context

from launchkit import llm
from launchkit.models import Brief
from launchkit.worker import make_worker

_SYSTEM = (
    "You name small consumer brands. Given a product and city, propose 3 distinct brand names. "
    'Return {"options": [{"name": str, "tagline": str}], "colors": [str, str, str]} where colors are '
    "hex codes for background, text and accent with good contrast. Names: 1 or 2 words, easy to spell, "
    "no existing famous brands."
)
_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
DEFAULT_COLORS = ["#FAF7F2", "#1F2933", "#C2410C"]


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
    return summary, {"name": pick["name"], "tagline": pick["tagline"], "options": options, "colors": colors}


agent = make_worker("brand", run)

if __name__ == "__main__":
    agent.run()
