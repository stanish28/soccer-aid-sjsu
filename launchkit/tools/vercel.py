"""Deploy a one-page site to Vercel. Tested against the real API on 2026-12-05."""

import re

import aiohttp

from launchkit import config


def configured() -> bool:
    return bool(config.VERCEL_TOKEN)


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or "launchkit-site"


async def deploy_site(name: str, html: str) -> str:
    """Returns the public https URL of the deployment."""
    params = {"skipAutoDetectionConfirmation": "1"}
    if config.VERCEL_TEAM_ID:
        params["teamId"] = config.VERCEL_TEAM_ID
    body = {
        "name": slugify(name),
        "files": [{"file": "index.html", "data": html}],
        "projectSettings": {"framework": None},
        "target": "production",
    }
    headers = {"Authorization": f"Bearer {config.VERCEL_TOKEN}"}
    timeout = aiohttp.ClientTimeout(total=60)
    async with aiohttp.ClientSession(timeout=timeout, trust_env=True) as session:  # honour HTTPS_PROXY
        async with session.post("https://api.vercel.com/v13/deployments", params=params,
                                json=body, headers=headers) as response:
            data = await response.json()
            if response.status >= 300:
                raise RuntimeError(f"Vercel deploy failed ({response.status}): {data.get('error', data)}")
        # New projects default to Vercel Authentication, which puts a login in front of the site.
        # The founder's site has to open for anyone, so switch that off for this project only.
        project = data.get("projectId") or slugify(name)
        async with session.patch(f"https://api.vercel.com/v9/projects/{project}", params=params,
                                 json={"ssoProtection": None}, headers=headers) as response:
            if response.status >= 300:
                raise RuntimeError(f"Deployed, but couldn't make the site public ({response.status}): "
                                   f"{(await response.json()).get('error')}")
    aliases = data.get("alias") or []
    return "https://" + (aliases[0] if aliases else data["url"])
