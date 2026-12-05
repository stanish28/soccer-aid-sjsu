"""Prepare -> Approve -> Execute -> Verify. Nothing with money or legal effect runs without this.

To add an action:
    @executor("sign_contract")
    async def sign_contract(ctx, user, st, payload): ...   # runs only after the founder approves
and call `propose(...)` from wherever the action is prepared.
"""

from typing import Any, Awaitable, Callable
from uuid import uuid4

from uagents import Context

from launchkit import cards, state

Executor = Callable[[Context, str, dict, dict[str, Any]], Awaitable[None]]
EXECUTORS: dict[str, Executor] = {}


def executor(kind: str):
    def register(fn: Executor) -> Executor:
        EXECUTORS[kind] = fn
        return fn
    return register


async def propose(ctx: Context, user: str, st: dict, kind: str, title: str,
                  rows: list[tuple[str, str]], payload: dict[str, Any], approve_label: str = "Approve",
                  brief: str = "") -> None:
    """Show the approval card. `rows` must spell out any amount, who receives it, and whether it can be undone.

    `brief` is the text shown above the card: a sentence or two with the amount, who receives it and whether
    it can be undone. Without it the text lists every row, which repeats the whole card.
    """
    action_id = uuid4().hex[:8]
    st["pending_action"] = {"id": action_id, "kind": kind, "title": title, "payload": payload}
    plain = brief or "\n".join(f"- {label}: {value}" for label, value in rows)
    await ctx.send(user, cards.card_message(
        f"I need your approval: {title}\n\n{plain}\n\nReply **approve** or **cancel**.",
        "review", cards.approval(action_id, title, rows, approve_label)))


async def resolve(ctx: Context, user: str, st: dict, approved: bool, action_id: str | None = None) -> None:
    pending = st.get("pending_action")
    if not pending or (action_id and action_id != pending["id"]):
        await ctx.send(user, cards.text_message("There's nothing waiting for your approval right now."))
        return
    # One approval covers one action: clear it before running so it can't be replayed.
    st["pending_action"] = None
    if not approved:
        state.log_action(st, pending["title"], "Cancelled, nothing was done.", approved=False)
        await ctx.send(user, cards.text_message(f"Cancelled: {pending['title']}. Nothing was done."))
        return
    await EXECUTORS[pending["kind"]](ctx, user, st, pending["payload"])
