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


async def run_actor(actor: str, run_input: dict, timeout_secs: int = 90, max_items: int = 100,
                    logger=None) -> list[dict]:
    """Start the actor, wait for it to finish (up to timeout_secs) and return its dataset items.

    `actor` is "user/name" as shown in the Apify Store. Raises ApifyError on a missing token,
    an HTTP error, a timeout or an empty result.
    """
    cache = _cache_file(actor, run_input)
    cached = _read_cache(cache)
    if cached is not None:
        if logger:
            logger.info(f"apify {actor}: {len(cached)} items from cache")
        return cached

    if not token():
        raise ApifyError("APIFY_TOKEN isn't set, so there's no live data source")

    url = f"{API}/acts/{actor.replace('/', '~')}/run-sync-get-dataset-items"
    # Apify stops the run itself at `timeout`; our own timeout is a little longer so we get its answer.
    params = {"timeout": str(timeout_secs), "limit": str(max_items), "clean": "true", "format": "json"}
    headers = {"Authorization": f"Bearer {token()}"}
    started = time.monotonic()
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=timeout_secs + 10)) as session:
            async with session.post(url, params=params, json=run_input, headers=headers) as resp:
                if resp.status in (401, 403):
                    raise ApifyError("Apify refused the token (check APIFY_TOKEN)")
                if resp.status == 402:
                    raise ApifyError("the Apify account is out of credit")
                if resp.status == 408:
                    raise ApifyError(f"the {actor} search took longer than {timeout_secs}s")
                if resp.status >= 400:
                    detail = (await resp.text())[:200]
                    raise ApifyError(f"Apify answered {resp.status}: {detail}")
                items = await resp.json(content_type=None)
    except aiohttp.ClientError as exc:
        raise ApifyError(f"couldn't reach Apify ({type(exc).__name__})") from exc
    except asyncio.TimeoutError as exc:  # the builtin TimeoutError only covers this from Python 3.11
        raise ApifyError(f"the {actor} search took longer than {timeout_secs}s") from exc

    if not isinstance(items, list):
        raise ApifyError("Apify sent back something that isn't a list of results")
    items = [i for i in items if isinstance(i, dict) and not i.get("error")]
    if logger:
        logger.info(f"apify {actor}: {len(items)} items in {time.monotonic() - started:.1f}s")
    if not items:
        raise ApifyError("the search came back empty")
    _write_cache(cache, items)
    return items
