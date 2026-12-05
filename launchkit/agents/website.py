"""Website agent: writes a one-page site and deploys it. Owner: person 3."""

import html

from uagents import Context

from launchkit import llm
from launchkit.models import Brief
from launchkit.tools import vercel
from launchkit.worker import make_worker

_SYSTEM = (
    "Write landing page copy for a new small brand. Return "
    '{"headline": str, "subhead": str, "features": [{"title": str, "text": str}] (exactly 3), "about": str}. '
    "Plain, specific, no hype, no invented facts such as awards, reviews or customer counts."
)

_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name}</title>
<style>
:root {{ --bg: {bg}; --text: {text}; --accent: {accent}; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font: 17px/1.6 system-ui, sans-serif; background: var(--bg); color: var(--text); }}
main {{ max-width: 760px; margin: 0 auto; padding: 72px 24px; }}
.brand {{ font-weight: 700; letter-spacing: .04em; text-transform: uppercase; color: var(--accent); }}
h1 {{ font-size: clamp(2rem, 6vw, 3.2rem); line-height: 1.1; margin: 24px 0 16px; }}
.sub {{ font-size: 1.2rem; opacity: .85; }}
.grid {{ display: grid; gap: 24px; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); margin: 56px 0; }}
h2 {{ font-size: 1.05rem; margin: 0 0 6px; }}
.grid p {{ margin: 0; opacity: .85; }}
footer {{ margin-top: 56px; font-size: .9rem; opacity: .7; }}
</style></head>
<body><main>
<div class="brand">{name}</div>
<h1>{headline}</h1>
<p class="sub">{subhead}</p>
<section class="grid">{features}</section>
<section><h2>About</h2><p>{about}</p></section>
<footer>{name} · {location}</footer>
</main></body></html>
"""


def render(brief: Brief, brand: dict, copy: dict) -> str:
    e = html.escape
    colors = brand.get("colors") or ["#FAF7F2", "#1F2933", "#C2410C"]
    features = "".join(
        f"<div><h2>{e(str(f.get('title', '')))}</h2><p>{e(str(f.get('text', '')))}</p></div>"
        for f in (copy.get("features") or [])[:3] if isinstance(f, dict)
    )
    return _PAGE.format(
        name=e(brand.get("name") or brief.product.title()),
        bg=colors[0], text=colors[1], accent=colors[2],
        headline=e(copy.get("headline") or brand.get("tagline") or brief.product.capitalize()),
        subhead=e(copy.get("subhead") or f"{brief.product.capitalize()}, made in {brief.location}."),
        features=features,
        about=e(copy.get("about") or f"A new {brief.product} brand from {brief.location}."),
        location=e(brief.location),
    )


async def run(ctx: Context, brief: Brief, inputs: dict) -> tuple[str, dict]:
    brand = inputs.get("brand") or {}
    copy = await llm.chat_json(
        _SYSTEM,
        f"Brand: {brand.get('name', '')}\nTagline: {brand.get('tagline', '')}\n"
        f"Product: {brief.product}\nCity: {brief.location}",
        max_tokens=600,
    ) or {}
    page = render(brief, brand, copy)
    if not vercel.configured():
        return "Your site is written but not online yet (no VERCEL_TOKEN on this deployment).", {"url": "", "html": page}
    url = await vercel.deploy_site(brand.get("name") or brief.product, page)
    return f"Your site is live: {url}", {"url": url, "html": page}


agent = make_worker("website", run)

if __name__ == "__main__":
    agent.run()
