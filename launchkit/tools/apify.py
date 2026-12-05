"""Run an Apify actor and get its dataset items, with a small disk cache. Owner: lane B.

Plain HTTP through aiohttp (already a dependency, and allowed on Agentverse hosted agents),
so there's no apify-client package to install.

    items = await run_actor("piotrv1001/alibaba-listings-scraper", {"search": "tote bag", "limit": 20})

The cache is keyed by actor and input, so a demo rerun of the same product and city is instant
and costs nothing. It lives in the temp dir (or LAUNCHKIT_CACHE_DIR), never in the repo.
Set LAUNCHKIT_CACHE_HOURS=0 to turn it off.
"""

import asyncio
import hashlib
import json
import os
import tempfile
import time
from pathlib import Path

import aiohttp

from launchkit import config  # loads .env

API = "https://api.apify.com/v2"
CACHE_HOURS = float(os.getenv("LAUNCHKIT_CACHE_HOURS", "24"))


class ApifyError(RuntimeError):
    """The actor couldn't give us data. The message is safe to show the founder."""


def token() -> str:
    # config.APIFY_TOKEN once lane A adds it; the env var until then.
    return getattr(config, "APIFY_TOKEN", "") or os.getenv("APIFY_TOKEN", "")


def _cache_file(actor: str, run_input: dict) -> Path:
    folder = Path(os.getenv("LAUNCHKIT_CACHE_DIR") or Path(tempfile.gettempdir()) / "launchkit-cache")
    key = hashlib.sha256(json.dumps([actor, run_input], sort_keys=True).encode()).hexdigest()[:24]
    return folder / f"apify-{key}.json"


def _read_cache(path: Path) -> list | None:
    if CACHE_HOURS <= 0 or not path.exists():
        return None
    if time.time() - path.stat().st_mtime > CACHE_HOURS * 3600:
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
                    logger=None) -> list[dict]:
    """Start the actor, wait up to timeout_secs, and return its dataset items.

    `actor` is "user/name" as shown in the Apify Store. If the run is still going at the deadline
    we stop it and return what it has found so far, so a slow scrape costs time, not the result.
    Only finished runs are cached. Raises ApifyError on a missing token, an HTTP error, or no items.
    """
    cache = _cache_file(actor, run_input)
    cached = _read_cache(cache)
    if cached is not None:
        if logger:
            logger.info(f"apify {actor}: {len(cached)} items from cache")
        return cached

    if not token():
        raise ApifyError("APIFY_TOKEN isn't set, so there's no live data source")

    headers = {"Authorization": f"Bearer {token()}"}
    started = time.monotonic()
    deadline = started + timeout_secs
    try:
        async with aiohttp.ClientSession(headers=headers,
                                         timeout=aiohttp.ClientTimeout(total=timeout_secs + 15)) as session:
            run = (await _call(session, "POST", f"/acts/{actor.replace('/', '~')}/runs", json=run_input,
                               params={"waitForFinish": str(int(max(1, min(60, timeout_secs))))}))["data"]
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
        raise ApifyError(f"the {actor.split('/')[-1]} search came back empty"
                         + ("" if finished else f" within {timeout_secs:.0f}s"))
    if finished:
        _write_cache(cache, items)
    return items
