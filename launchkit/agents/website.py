"""Website agent: writes a one-page site from the brand and deploys it. Owner: lane C."""

import datetime
import hashlib
import html
import re
from pathlib import Path
from string import Template
from urllib.parse import quote

from uagents import Context

from launchkit import llm
from launchkit.models import Brief
from launchkit.tools import vercel
from launchkit.worker import make_worker

_SYSTEM = (
    "Write landing page copy for a new small brand. Return "
    '{"headline": str, "subhead": str, "features": [{"title": str, "text": str}] (exactly 3), "product": str, "about": str}. '
    "Headline: at most 8 words. Subhead: one sentence. Feature titles: 2 to 4 words; feature text: one sentence. "
    "Product: one sentence for the shop card saying what the product is and who it is for. "
    "About: two or three sentences. Plain, warm, specific, no hype. "
    "Use only facts given here. Do not invent materials, production methods, staff, a workshop, shipping terms, "
    "awards, reviews, customer counts or prices. When unsure, write about who the product is for and how it is used."
)

_TEMPLATE = Template((Path(__file__).resolve().parent.parent / "templates" / "site.html").read_text(encoding="utf-8"))
_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
DEFAULT_COLORS = ["#FAF7F2", "#1F2933", "#C2410C"]


# --- Colour helpers: every colour that reaches the page is a checked #rrggbb ---

def _rgb(hex_color: str) -> tuple[int, int, int]:
    return tuple(int(hex_color[i:i + 2], 16) for i in (1, 3, 5))


def _hex(rgb) -> str:
    return "#" + "".join(f"{max(0, min(255, round(c))):02x}" for c in rgb)


def _mix(a: str, b: str, amount: float) -> str:
    """`amount` of b blended into a."""
    return _hex([x + (y - x) * amount for x, y in zip(_rgb(a), _rgb(b))])


def _luminance(hex_color: str) -> float:
    def channel(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in _rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def palette(colors) -> dict:
    """Background, text and accent from the brand, made safe to show: valid hex only and readable contrast."""
    picked = [c for c in (colors or []) if isinstance(c, str) and _HEX.match(c)]
    bg, ink, accent = picked if len(picked) == 3 else DEFAULT_COLORS
    if contrast(bg, ink) < 4.5:  # body text must be readable (WCAG AA)
        ink = "#111111" if contrast(bg, "#111111") >= contrast(bg, "#ffffff") else "#ffffff"
        if contrast(bg, ink) < 4.5:
            bg, ink, accent = DEFAULT_COLORS
    on_accent = max((ink, bg, "#ffffff", "#111111"), key=lambda c: contrast(accent, c))
    return {
        "bg": bg, "ink": ink, "accent": accent, "on_accent": on_accent,
        "accent_text": accent if contrast(bg, accent) >= 3 else ink,  # small coloured labels
        "soft": _mix(bg, ink, 0.06), "line": _mix(bg, ink, 0.14),
    }


def _art(name: str, colors: dict) -> str:
    """Brand-coloured circles, each on its own depth layer, the same every time for the same name."""
    seed = hashlib.sha256(name.encode()).digest()
    layers = []
    for i in range(6):
        x, y = 8 + seed[i * 3] % 84, 8 + seed[i * 3 + 1] % 84
        r = 14 + seed[i * 3 + 2] % 24
        fill = colors["accent"] if i % 2 == 0 else colors["ink"]
        opacity = (0.85, 0.12, 0.6, 0.1, 0.35, 0.2)[i]
        z = (-40, 0, 40, 70, 110, 140)[i]
        layers.append(f'<div class="layer" style="--z:{z}px;--d:{i}"><svg viewBox="0 0 100 100" aria-hidden="true">'
                      f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" fill-opacity="{opacity}"/></svg></div>')
    arc = seed[20] % 50 + 25
    layers.append(f'<div class="layer" style="--z:90px;--d:6"><svg viewBox="0 0 100 100" preserveAspectRatio="none" '
                  f'aria-hidden="true"><path d="M -4 {arc} Q 50 {arc - 40} 104 {arc + 10}" fill="none" '
                  f'stroke="{colors["ink"]}" stroke-opacity=".3" stroke-width="1" vector-effect="non-scaling-stroke"/>'
                  '</svg></div>')
    return "".join(layers)


def _ring(name: str) -> tuple[str, str]:
    """Eight copies of the name around a cylinder, and the cylinder's radius to fit them."""
    text = name if len(name) <= 24 else name[:23].rstrip() + "…"
    items = "".join(f'<span style="--i:{i}">{html.escape(text)}</span>' for i in range(8))
    radius = (len(text) * 0.58 + 0.8) * 8 / 6.283 * 1.08  # in em: the circumference holds 8 names
    return items, f"{radius:.2f}em"


def _initials(name: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", name)
    return "".join(w[0] for w in words[:2]).upper() or "•"


def _favicon(initials: str, colors: dict) -> str:
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" '
           f'fill="{colors["accent"]}"/><text x="32" y="42" font-family="Arial" font-weight="700" font-size="26" '
           f'text-anchor="middle" fill="{colors["on_accent"]}">{html.escape(initials)}</text></svg>')
    return quote(svg, safe="")


def _text(value, fallback: str) -> str:
    value = " ".join(str(value or "").split())
    return value or fallback


_CRAFTS = (("print", "print"), ("embroider", "embroider"), ("engrav", "engrave"))


def _price(value) -> str:
    """'$12.99' for a real positive price, '' for anything else."""
    try:
        amount = float(value)
    except (TypeError, ValueError):
        return ""
    return f"${amount:,.2f}" if 0 < amount < 100_000 else ""


def _steps(product: str) -> str:
    """How a custom order works, only for products the founder personalises (printed, embroidered, engraved)."""
    verb = next((v for key, v in _CRAFTS if key in product.lower()), "")
    if not verb:
        return ""
    steps = [("Choose your design", "Pick the artwork, words or logo you want on it."),
             (f"We {verb} it", f"Your design is {verb}{'d' if verb.endswith('e') else 'ed'} onto your {_noun(product)}."),
             ("Carry it everywhere", "Yours to use every day.")]
    items = "".join(f"<li><b>{i}</b><h3>{html.escape(t)}</h3><p>{html.escape(x)}</p></li>"
                    for i, (t, x) in enumerate(steps, 1))
    return ('<section class="how" aria-labelledby="how"><h2 id="how" data-p>How it works</h2>'
            f'<ol class="cards steps">{items}</ol></section>')


def _noun(product: str) -> str:
    """'custom printed tote bags' -> 'tote bag'."""
    words = re.findall(r"[A-Za-z]+", product.lower())[-2:] or ["order"]
    if words[-1].endswith("s") and not words[-1].endswith("ss") and len(words[-1]) > 3:
        words[-1] = words[-1][:-1]
    return " ".join(words)


# Simple drawings for common product types, in the brand's colours, on a 200x200 canvas.
# Each takes (accent, ink) and leaves a free area around (100, 128) for the initials.
_DRAWINGS = [
    (r"\b(tote|bag|handbag|purse)", lambda a, k: (
        f'<path d="M70 70 C70 22 130 22 130 70" fill="none" stroke="{k}" stroke-width="9" stroke-linecap="round"/>'
        f'<path d="M84 70 C84 40 116 40 116 70" fill="none" stroke="{k}" stroke-opacity=".35" stroke-width="5"/>'
        f'<path d="M42 66 H158 L170 180 H30 Z" fill="{a}"/><path d="M42 66 H158 L160 84 H40 Z" fill="{k}" fill-opacity=".12"/>')),
    (r"\b(mug|cup)", lambda a, k: (
        f'<path d="M150 88 C186 88 186 150 146 150" fill="none" stroke="{a}" stroke-width="14"/>'
        f'<rect x="40" y="62" width="114" height="122" rx="18" fill="{a}"/>'
        f'<ellipse cx="97" cy="66" rx="57" ry="9" fill="{k}" fill-opacity=".2"/>'
        f'<path d="M80 44 C72 32 90 26 82 12 M108 44 C100 32 118 26 110 12" fill="none" stroke="{k}" stroke-opacity=".35" stroke-width="5" stroke-linecap="round"/>')),
    (r"\bcandle", lambda a, k: (
        f'<path d="M100 18 C116 38 112 56 100 60 C88 56 84 38 100 18 Z" fill="{a}" fill-opacity=".75"/>'
        f'<path d="M100 60 V76" stroke="{k}" stroke-width="4"/>'
        f'<rect x="48" y="76" width="104" height="112" rx="14" fill="{a}"/>'
        f'<rect x="48" y="76" width="104" height="18" rx="9" fill="{k}" fill-opacity=".15"/>')),
    (r"\b(shirt|tee|t-shirt|hoodie|sweatshirt|sweater|jacket)", lambda a, k: (
        f'<path d="M72 30 L30 54 L46 92 L62 84 V186 H138 V84 L154 92 L170 54 L128 30 C122 46 78 46 72 30 Z" fill="{a}"/>'
        f'<path d="M72 30 C78 46 122 46 128 30" fill="none" stroke="{k}" stroke-opacity=".35" stroke-width="5"/>')),
    (r"\bsticker", lambda a, k: (
        f'<path d="M30 40 H170 V128 L118 180 H30 Z" fill="{a}"/>'
        f'<path d="M170 128 L118 180 V140 Q118 128 130 128 Z" fill="{k}" fill-opacity=".25"/>')),
]
_BOX = lambda a, k: (f'<path d="M100 22 L174 56 V150 L100 184 L26 150 V56 Z" fill="{a}"/>'
                     f'<path d="M26 56 L100 90 L174 56 M100 90 V184" fill="none" stroke="{k}" stroke-opacity=".25" stroke-width="5"/>')


def _thumb(product: str, initials: str, colors: dict) -> str:
    """A drawing of the product type in the brand's colours with the initials printed on it."""
    draw = next((d for pattern, d in _DRAWINGS if re.search(pattern, product.lower())), _BOX)
    text = (f'<text x="100" y="142" text-anchor="middle" font-family="ui-sans-serif, system-ui, Arial" font-weight="800" '
            f'font-size="40" letter-spacing="-2" fill="{colors["on_accent"]}">{html.escape(initials)}</text>')
    return (f'<div class="thumb bag" aria-hidden="true"><svg viewBox="0 0 200 200">'
            f'{draw(colors["accent"], colors["ink"])}{text}</svg></div>')


def _shop(brief: Brief, name: str, copy: dict, buy_url: str, price: str, product_name: str, colors: dict) -> str:
    e = html.escape
    title = _text(product_name, brief.product.capitalize())
    text = _text(copy.get("product"), f"{brief.product.capitalize()} from {brief.location}.")
    if buy_url.startswith("https://") and price:
        action = (f'<span class="price">{e(price)}</span>'
                  f'<a class="cta" href="{e(buy_url)}" rel="noopener">Buy now <span aria-hidden="true">→</span></a>')
    elif buy_url.startswith("https://"):
        action = f'<a class="cta" href="{e(buy_url)}" rel="noopener">Buy now <span aria-hidden="true">→</span></a>'
    else:
        action = '<span class="price soon-price">Price coming soon</span>'
    return ('<section class="shop" aria-labelledby="shop"><h2 id="shop" data-p>Shop</h2>'
            f'<article class="product" data-p>{_thumb(brief.product, _initials(name), colors)}'
            f'<div class="info"><p class="kicker">{e(brief.product)}</p><h3>{e(title)}</h3><p>{e(text)}</p>'
            f'<div class="buy">{action}</div></div></article></section>')


def render(brief: Brief, brand: dict, copy: dict, buy_url: str = "", price_usd=None, product_name: str = "") -> str:
    """The finished page. Every value from a model, another agent or the founder is escaped."""
    e = html.escape
    colors = palette(brand.get("colors"))
    name = _text(brand.get("name"), brief.product.title())
    tagline = _text(brand.get("tagline"), f"{brief.product.capitalize()} from {brief.location}.")
    features = []
    for i, f in enumerate([f for f in (copy.get("features") or []) if isinstance(f, dict)][:3], 1):
        title, text = _text(f.get("title"), ""), _text(f.get("text"), "")
        if title or text:
            features.append(f"<li><b>0{i}</b><h3>{e(title)}</h3><p>{e(text)}</p></li>")
    if not features:
        features.append(f"<li><b>01</b><h3>{e(brief.product.capitalize())}</h3><p>{e(tagline)}</p></li>")
    if buy_url.startswith("https://"):
        cta = f'<a class="cta" href="{e(buy_url)}" rel="noopener">Shop {e(name)} <span aria-hidden="true">→</span></a>'
    else:
        cta = f'<p class="soon">Launching soon in {e(brief.location)}</p>'
    initials = _initials(name)
    ring, ring_radius = _ring(name)
    subhead = _text(copy.get("subhead"), tagline)
    return _TEMPLATE.substitute(
        name=e(name), tagline=e(tagline), product=e(brief.product), location=e(brief.location),
        headline=e(_text(copy.get("headline"), tagline)), subhead=e(subhead),
        about=e(_text(copy.get("about"), f"{name} is a new {brief.product} brand from {brief.location}.")),
        description=e(subhead), features="".join(features), cta=cta, initials=e(initials),
        shop=_shop(brief, name, copy, buy_url, _price(price_usd), str(product_name or ""), colors),
        steps=_steps(brief.product), art=_art(name, colors), ring=ring, ring_radius=ring_radius, favicon=_favicon(initials, colors), year=datetime.date.today().year, **colors,
    )


async def run(ctx: Context, brief: Brief, inputs: dict) -> tuple[str, dict]:
    brand = inputs.get("brand") or {}
    copy = await llm.chat_json(
        _SYSTEM,
        f"Brand: {brand.get('name', '')}\nTagline: {brand.get('tagline', '')}\n"
        f"Product: {brief.product}\nCity: {brief.location}\nWhere it sells: {brief.sales_channel}",
        max_tokens=600,
    ) or {}
    if not isinstance(copy, dict) or not copy.get("headline") or not any(
            isinstance(f, dict) and f.get("title") for f in copy.get("features") or []):
        raise RuntimeError("the model didn't write the page copy, so no site was published")
    page = render(brief, brand, copy, buy_url=str(inputs.get("buy_url") or ""),
                  price_usd=inputs.get("buy_price_usd"), product_name=str(inputs.get("buy_name") or ""))
    if not vercel.configured():
        return "Your site is written but not online yet (no VERCEL_TOKEN on this deployment).", {"url": "", "html": page}
    url = await vercel.deploy_site(brand.get("name") or brief.product, page)
    return f"Your site is live: {url}", {"url": url, "html": page}


agent = make_worker("website", run)

if __name__ == "__main__":
    agent.run()
