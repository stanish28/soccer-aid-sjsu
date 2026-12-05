"""Per-founder state in the orchestrator's storage, keyed by their ASI:One address."""

from datetime import datetime, timezone

from uagents import Context

from launchkit import config


def load(ctx: Context, user: str) -> dict:
    value = ctx.storage.get(f"user:{user}")
    return value if isinstance(value, dict) else {"stage": "new", "log": []}


def save(ctx: Context, user: str, st: dict) -> None:
    ctx.storage.set(f"user:{user}", st)


def reset(ctx: Context, user: str) -> dict:
    st = {"stage": "new", "log": []}
    save(ctx, user, st)
    return st


def link_job(ctx: Context, job_id: str, user: str) -> None:
    ctx.storage.set(f"job:{job_id}", user)


def user_for_job(ctx: Context, job_id: str) -> str | None:
    return ctx.storage.get(f"job:{job_id}")


def _clock() -> str:
    """The time a founder reads in the action log, e.g. "10:30 PM PST". UTC if the zone data is missing."""
    try:
        from zoneinfo import ZoneInfo

        return datetime.now(ZoneInfo(config.DISPLAY_TZ)).strftime("%I:%M %p %Z").lstrip("0")
    except Exception:
        return datetime.now(timezone.utc).strftime("%H:%M UTC")


def log_action(st: dict, what: str, result: str, approved: bool | None = None) -> None:
    """Every action the agents take on the founder's behalf, for 'what have you done so far?'."""
    st.setdefault("log", []).append({
        "at": _clock(),
        "what": what,
        "approved": approved,
        "result": result,
    })


def format_log(st: dict) -> str:
    entries = st.get("log") or []
    if not entries:
        return "Nothing yet. I haven't taken any action for you."
    lines = []
    for e in entries:
        approval = {True: " (you approved)", False: " (you declined)"}.get(e.get("approved"), "")
        lines.append(f"- {e['at']}: {e['what']}{approval}. {e['result']}")
    return "Here's everything I've done so far:\n" + "\n".join(lines)
