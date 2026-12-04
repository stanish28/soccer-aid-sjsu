"""The agent's actual logic lives here. agent.py only handles the protocol."""


async def respond(text: str, sender: str) -> str:
    """Return the reply for one user message.

    Placeholder: replace with the real agent behavior (LLM call, tools, etc.).
    `sender` is the address of whoever wrote, useful as a per-user key.
    """
    return f"You said: {text}"
