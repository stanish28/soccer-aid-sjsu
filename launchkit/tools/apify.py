"""Run an Apify actor and get its dataset items, with a small disk cache. Owner: lane B.

Plain HTTP through aiohttp (already a dependency, and allowed on Agentverse hosted agents),
so there's no apify-client package to install.

    items = await run_actor("piotrv1001/alibaba-listings-scraper", {"search": "tote bag", "limit": 12})

Credit is the scarce thing (the free plan is $5 a month, about $0.13 per new founder), so:
  - Results are cached for 72 hours, keyed by actor and input. The key ignores case and extra
    spaces, so "Handmade Tote Bags " and "handmade tote bags" share one entry.
  - Each run can carry a spending cap (max_charge_usd) that Apify enforces.
  - A run that comes back empty is run again while the time box allows: that's usually the site
    turning the scraper away for a moment, not a real empty search. Empty results are never cached.
  - If a live run fails (out of credit, Apify down), an older cached result for the same search is
    used instead, up to 30 days old. It's still real data, only older.
The cache lives in the temp dir (or LAUNCHKIT_CACHE_DIR), never in the repo.
LAUNCHKIT_CACHE_HOURS=0 turns it off.

How much credit is left:  python -m launchkit.tools.apify
"""

import asyncio
import hashlib
import json
import os
import re
import tempfile
import time
from pathlib import Path

import aiohttp

from launchkit import config  # loads .env

API = "https://api.apify.com/v2"
CACHE_HOURS = float(os.getenv("LAUNCHKIT_CACHE_HOURS", "72"))
STALE_DAYS = 30            # how old a cached result may be when the live run fails
COST_PER_FOUNDER = 0.13    # market + supplier for one new product and city, measured Dec 4


class ApifyError(RuntimeError):
    """The actor couldn't give us data. The message is safe to show the founder."""


class EmptyResult(ApifyError):
    """The run ended with no items.

    Usually the site turned the scraper away, not a real empty search: on Dec 4 the Etsy actor logged
    "0 listings" after 3.8s and exited as SUCCEEDED (cost $0.0005), and the same search returned 10
    listings 30 seconds later. So run_actor runs it again while the time box allows.
    """


MAX_TRIES = 3       # one run plus up to two more when a run comes back empty
RETRY_MIN_SECS = 8  # a fresh run needs at least this long; less left and we give up


def token() -> str:
    return getattr(config, "APIFY_TOKEN", "") or os.getenv("APIFY_TOKEN", "")


def _normalize(value):
    """Lowercase and trim search text so near-identical requests hit the same cache entry."""
    if isinstance(value, str):
        return re.sub(r"\s+", " ", value).strip().lower()
    if isinstance(value, list):
        return [_normalize(v) for v in value]
    if isinstance(value, dict):
        return {k: _normalize(v) for k, v in value.items()}
    return value


def _cache_file(actor: str, run_input: dict) -> Path:
    folder = Path(os.getenv("LAUNCHKIT_CACHE_DIR") or Path(tempfile.gettempdir()) / "launchkit-cache")
    key = hashlib.sha256(json.dumps([actor, run_input], sort_keys=True).encode()).hexdigest()[:24]
    return folder / f"apify-{key}.json"


def _read_cache(path: Path, max_hours: float) -> list | None:
    if CACHE_HOURS <= 0 or not path.exists():
        return None
    if time.time() - path.stat().st_mtime > max_hours * 3600:
        return None
    try:
        items = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    return items if isinstance(items, list) and items else None


def _write_cache(path: Path, items: list) -> None:
    if CACHE_HOURS <= 0 or not items:
        return
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(items))
        tmp.replace(path)
    except OSError:
        pass  # a cache we can't write is only slower, never wrong


async def _call(session: aiohttp.ClientSession, method: str, path: str, **kw):
    async with session.request(method, f"{API}{path}", **kw) as resp:
        if resp.status in (401, 403):
            raise ApifyError("Apify refused the token (check APIFY_TOKEN)")
        if resp.status == 402:
            raise ApifyError("the Apify account is out of credit")
        if resp.status >= 400:
            raise ApifyError(f"Apify answered {resp.status}: {(await resp.text())[:200]}")
        return await resp.json(content_type=None)


async def run_actor(actor: str, run_input: dict, timeout_secs: float = 90, max_items: int = 100,
                    max_charge_usd: float | None = None, logger=None) -> list[dict]:
    """Start the actor, wait up to timeout_secs, and return its dataset items.

    `actor` is "user/name" as shown in the Apify Store. If the run is still going at the deadline
    we stop it and return what it has found so far, so a slow scrape costs time, not the result.
    Only finished runs are cached. Raises ApifyError on a missing token, an HTTP error, or no items,
    unless an older cached result for the same search exists.
    """
    cache = _cache_file(actor, _normalize(run_input))  # the key ignores case; the actor gets the input as is
    cached = _read_cache(cache, CACHE_HOURS)
    if cached is not None:
        if logger:
            logger.info(f"apify {actor}: {len(cached)} items from cache")
        return cached
    try:
        items, finished = await _run_with_retries(actor, run_input, timeout_secs, max_items, max_charge_usd, logger)
    except ApifyError as exc:
        stale = _read_cache(cache, STALE_DAYS * 24)
        if stale is None:
            raise
        age = (time.time() - cache.stat().st_mtime) / 3600
        if logger:
            logger.warning(f"apify {actor}: live run failed ({exc}); using the cached result from {age:.0f}h ago")
        return stale
    if finished:
        _write_cache(cache, items)
    return items


async def _run_with_retries(actor: str, run_input: dict, timeout_secs: float, max_items: int,
                            max_charge_usd: float | None, logger) -> tuple[list[dict], bool]:
    """Run the actor; if it comes back empty, run it again while the time box leaves room for a fresh run.
    Other errors (bad token, out of credit, Apify down) aren't retried: a second try wouldn't help."""
    deadline = time.monotonic() + timeout_secs
    for attempt in range(1, MAX_TRIES + 1):
        try:
            return await _run_live(actor, run_input, deadline - time.monotonic(), max_items, max_charge_usd, logger)
        except EmptyResult:
            left = deadline - time.monotonic()
            if attempt == MAX_TRIES or left < RETRY_MIN_SECS:
                raise
            if logger:
                logger.warning(f"apify {actor}: run {attempt} came back empty, trying again ({left:.0f}s left)")
    raise AssertionError("unreachable")


async def _run_live(actor: str, run_input: dict, timeout_secs: float, max_items: int,
                    max_charge_usd: float | None, logger) -> tuple[list[dict], bool]:
    if not token():
        raise ApifyError("APIFY_TOKEN isn't set, so there's no live data source")
    params = {"waitForFinish": str(int(max(1, min(60, timeout_secs))))}
    if max_charge_usd:
        params["maxTotalChargeUsd"] = f"{max_charge_usd:.2f}"  # Apify stops charging past this
    started = time.monotonic()
    deadline = started + timeout_secs
    try:
        async with aiohttp.ClientSession(headers={"Authorization": f"Bearer {token()}"}, trust_env=True,
                                         timeout=aiohttp.ClientTimeout(total=timeout_secs + 15)) as session:
            run = (await _call(session, "POST", f"/acts/{actor.replace('/', '~')}/runs", json=run_input,
                               params=params))["data"]
            # Apify holds each status call open up to 60s, returning as soon as the run ends.
            while run["status"] in ("READY", "RUNNING") and (left := deadline - time.monotonic()) > 1:
                run = (await _call(session, "GET", f"/actor-runs/{run['id']}",
                                   params={"waitForFinish": str(int(min(60, left)))}))["data"]
            finished = run["status"] == "SUCCEEDED"
            if run["status"] in ("READY", "RUNNING"):
                await _call(session, "POST", f"/actor-runs/{run['id']}/abort")  # stop paying for it
            items = await _call(session, "GET", f"/datasets/{run['defaultDatasetId']}/items",
                                params={"clean": "true", "format": "json", "limit": str(max_items)})
    except aiohttp.ClientError as exc:
        raise ApifyError(f"couldn't reach Apify ({type(exc).__name__})") from exc
    except asyncio.TimeoutError as exc:  # the builtin TimeoutError only covers this from Python 3.11
        raise ApifyError(f"Apify didn't answer within {timeout_secs:.0f}s") from exc

    if not isinstance(items, list):
        raise ApifyError("Apify sent back something that isn't a list of results")
    items = [i for i in items if isinstance(i, dict) and not i.get("error")]
    if logger:
        how = "" if finished else f" (stopped early, run was {run['status']})"
        logger.info(f"apify {actor}: {len(items)} items in {time.monotonic() - started:.1f}s{how}")
    if not items:
        raise EmptyResult(f"the {actor.split('/')[-1]} search came back empty"
                         + ("" if finished else f" within {timeout_secs:.0f}s"))
    return items, finished


async def usage() -> dict:
    """This month's Apify spend and limit, from the account the token belongs to."""
    if not token():
        raise ApifyError("APIFY_TOKEN isn't set")
    async with aiohttp.ClientSession(headers={"Authorization": f"Bearer {token()}"}, trust_env=True,
                                     timeout=aiohttp.ClientTimeout(total=15)) as session:
        data = (await _call(session, "GET", "/users/me/limits"))["data"]
    used = float(data["current"]["monthlyUsageUsd"])
    limit = float(data["limits"]["maxMonthlyUsageUsd"])
    return {"used_usd": round(used, 2), "limit_usd": limit, "left_usd": round(max(limit - used, 0), 2),
            "founders_left": int(max(limit - used, 0) // COST_PER_FOUNDER)}


if __name__ == "__main__":
    u = asyncio.run(usage())
    print(f"Apify this month: ${u['used_usd']:.2f} of ${u['limit_usd']:.2f} used, ${u['left_usd']:.2f} left, "
          f"about {u['founders_left']} new founders at ${COST_PER_FOUNDER:.2f} each (repeats are free from cache).")
