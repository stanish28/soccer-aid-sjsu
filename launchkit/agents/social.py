"""Social agent: a profile bio, three launch posts and a sign-up link per platform. Owner: lane C.

It never signs up or logs in anywhere (the platforms forbid bot sign-ups), and it never says a handle
is free: it hasn't checked, so every handle comes back with "available": None and the founder tries it
on the sign-up page.
"""

import re

from uagents import Context

from launchkit import llm
from launchkit.models import Brief
from launchkit.worker import make_worker

_SYSTEM = (
    "Write social media launch copy for a new small brand. Return "
    '{"bio": str, "posts": [str, str, str]}. '
    "Bio: at most 140 characters, says what the brand sells and where, no hashtags, and does not say people can buy or shop yet. "
    "Posts, in order: 1) the brand is launching, 2) what the product is and who it is for, "
    "3) an invitation to follow and to see the new website through the link in the bio (do not say they can buy there yet). Each post at most 60 words, "
    "plain and warm, at most one emoji, then 3 to 5 relevant hashtags on the last line. "
    "Use only facts given here; the tagline may overstate, so trust the product wording over it. Do not invent prices, discounts, dates, materials, staff, a workshop, "
    "shipping terms, awards, reviews or customer counts."
)

# Sign-up pages and each platform's handle rules (max length; allowed characters are letters, digits, _).
PLATFORMS = [
    {"platform": "Instagram", "signup_url": "https://www.instagram.com/accounts/emailsignup/", "max": 30},
    {"platform": "TikTok", "signup_url": "https://www.tiktok.com/signup", "max": 24},
    {"platform": "X", "signup_url": "https://x.com/i/flow/signup", "max": 15},
]


def handle_ideas(name: str, location: str = "") -> list[str]:
    """Handles to try, best first: the brand name, then with 'shop', then with the city's initials."""
    base = re.sub(r"[^a-z0-9]", "", name.lower()) or "newbrand"
    city = re.sub(r"[^a-z]", "", "".join(w[0] for w in re.findall(r"[A-Za-z]+", location.split(",")[0])).lower())
    ideas = [base, f"shop{base}", f"{base}{city}" if city else f"{base}co", f"{base}_official"]
    return list(dict.fromkeys(ideas))


def handles_for(name: str, location: str = "") -> list[dict]:
    ideas = handle_ideas(name, location)
    rows = []
    for p in PLATFORMS:
        fits = [h[:p["max"]] for h in ideas]
        fits = list(dict.fromkeys(fits))
        rows.append({"platform": p["platform"], "handle": "@" + fits[0], "alternatives": ["@" + h for h in fits[1:3]],
                     "available": None, "signup_url": p["signup_url"]})
    return rows


def _clean(text) -> str:
    return "\n".join(" ".join(line.split()) for line in str(text or "").strip().splitlines()).strip()


async def run(ctx: Context, brief: Brief, inputs: dict) -> tuple[str, dict]:
    brand = inputs.get("brand") or {}
    name = str(brand.get("name") or "").strip()
    if not name:
        raise RuntimeError("needs a brand name first")
    reply = await llm.chat_json(
        _SYSTEM,
        f"Brand: {name}\nTagline: {brand.get('tagline', '')}\nProduct: {brief.product}\n"
        f"City: {brief.location}\nWhere it sells: {brief.sales_channel}",
        max_tokens=1500,  # its many rules make the model think longer; 700 got cut off now and then
    ) or {}
    bio = _clean(reply.get("bio")) if isinstance(reply, dict) else ""
    posts = [_clean(p) for p in (reply.get("posts") or [] if isinstance(reply, dict) else []) if _clean(p)]
    if not bio or len(posts) < 3:
        raise RuntimeError("the model didn't write the bio and posts")
    if len(bio) > 150:  # Instagram's limit
        bio = bio[:149].rsplit(" ", 1)[0] + "…"
    handles = handles_for(name, brief.location)
    tries = ", ".join(f"{h['platform']} {h['handle']}" for h in handles)
    summary = (f"Bio and 3 launch posts are ready. Handles to try: {tries}. "
               "I haven't checked whether they're free; sign up with the links and pick an alternative if one is taken.")
    return summary, {"handles": handles, "bio": bio, "posts": posts[:3]}


agent = make_worker("social", run)

if __name__ == "__main__":
    agent.run()
