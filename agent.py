"""Chat agent for the SJSU Fetch-a-thon.

Speaks the Agent Chat Protocol, so it can be reached from ASI:One once it is
running with a mailbox and registered on Agentverse.
"""

import os
from datetime import datetime, timezone
from uuid import uuid4

from dotenv import load_dotenv
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)

from brain import respond

load_dotenv()

SEED = os.getenv("AGENT_SEED")
if not SEED:
    raise SystemExit("Set AGENT_SEED in .env (copy .env.example). It fixes the agent's address.")

agent = Agent(
    name=os.getenv("AGENT_NAME", "soccer-aid"),
    seed=SEED,
    port=int(os.getenv("AGENT_PORT", "8000")),
    mailbox=True,
    publish_agent_details=True,
    readme_path="README.md",
)

chat = Protocol(spec=chat_protocol_spec)


@chat.on_message(ChatMessage)
async def handle_chat(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(
        sender,
        ChatAcknowledgement(
            timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id
        ),
    )

    text = msg.text().strip()
    if not text:
        # Session start/end markers carry no text, so there is nothing to answer.
        return

    ctx.logger.info(f"Message from {sender}: {text}")
    try:
        reply = await respond(text, sender)
    except Exception as exc:
        ctx.logger.exception("respond() failed")
        reply = f"Sorry, something went wrong on my side: {exc}"

    await ctx.send(
        sender,
        ChatMessage(
            timestamp=datetime.now(timezone.utc),
            msg_id=uuid4(),
            content=[TextContent(type="text", text=reply), EndSessionContent(type="end-session")],
        ),
    )


@chat.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    ctx.logger.debug(f"Ack from {sender} for {msg.acknowledged_msg_id}")


agent.include(chat, publish_manifest=True)


if __name__ == "__main__":
    print(f"Agent address: {agent.address}")
    agent.run()
