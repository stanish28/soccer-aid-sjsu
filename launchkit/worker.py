"""Boilerplate for a specialist agent. Write one `run` function; this handles the messaging."""

import asyncio
from typing import Any, Awaitable, Callable

from uagents import Agent, Context

from launchkit import config
from launchkit.models import Brief, TaskRequest, TaskResult

# run(ctx, brief, inputs) -> (summary shown to the founder, data for other agents)
RunFn = Callable[[Context, Brief, dict[str, Any]], Awaitable[tuple[str, dict[str, Any]]]]


def make_worker(name: str, run: RunFn) -> Agent:
    agent = Agent(**config.agent_kwargs(name))

    @agent.on_message(TaskRequest, replies=TaskResult)
    async def handle(ctx: Context, sender: str, req: TaskRequest):
        ctx.logger.info(f"job {req.job_id}: starting {req.task}")
        try:
            # Finish a little before the orchestrator gives up on us.
            summary, data = await asyncio.wait_for(run(ctx, req.brief, req.inputs), max(1.0, config.TASK_TIMEOUT - 5))
            result = TaskResult(job_id=req.job_id, task=req.task, ok=True, summary=summary, data=data)
        except NotImplementedError as exc:
            result = TaskResult(job_id=req.job_id, task=req.task, ok=False, error=str(exc) or "not built yet")
        except asyncio.TimeoutError:
            result = TaskResult(job_id=req.job_id, task=req.task, ok=False, error="took too long")
        except Exception as exc:
            ctx.logger.exception(f"{req.task} failed")
            result = TaskResult(job_id=req.job_id, task=req.task, ok=False, error=str(exc))
        await ctx.send(sender, result)

    return agent
