"""Social agent: handle checks and the sign-up handoff cards. Owner: person 3."""

from uagents import Context

from launchkit.models import Brief
from launchkit.worker import make_worker


async def run(ctx: Context, brief: Brief, inputs: dict) -> tuple[str, dict]:
    """TODO: check the brand handle on Instagram and TikTok, draft bio and launch posts.

    inputs["brand"] holds the Brand agent's data (name, tagline, colors) when it succeeded.
    Return (summary, data) with data keys:
      handles: [{"platform", "handle", "available", "signup_url"}]
      bio: str
      posts: [str]
    """
    raise NotImplementedError("Social kit isn't built yet")


agent = make_worker("social", run)

if __name__ == "__main__":
    agent.run()
