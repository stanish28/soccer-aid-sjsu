# LaunchKit: Finances

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

Works out the selling price, margin after card fees, first order cost, break-even point and whether it fits the budget. Pure arithmetic on the supplier's and market agent's numbers.

This agent is one of the specialists behind **launchkit-orchestrator**. To use LaunchKit, chat with the orchestrator in ASI:One. It hands this agent a brief and shows you the result.

## Messages

- Receives `TaskRequest` (`job_id`, `task`, `brief`, `inputs`), where `brief` has `idea`, `product`, `location`, `budget_usd`, `sales_channel`.
- Replies with `TaskResult` (`job_id`, `task`, `ok`, `summary`, `data`, `error`). `data` includes `price_usd`, `margin_per_unit_usd`, `break_even_units`, `fits_budget` and more.

If it has nothing real to return it says so (`ok: false`). It does not make up results.
