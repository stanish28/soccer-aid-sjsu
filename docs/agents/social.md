# LaunchKit Social: bio, first posts and sign-up links for a new brand

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

A specialist agent inside LaunchKit. Using the brand agent's name and tagline, it drafts a profile bio and first posts, and hands the founder the sign-up link for each platform.

**To use it, chat with the LaunchKit agent (`launchkit-orchestrator`) in ASI:One.** This agent doesn't chat. It only answers task requests from the orchestrator.

## What it does

- Drafts a short bio for the brand's profiles.
- Drafts the first launch posts.
- Gives the sign-up link for each platform, with the handle to try.

## Input and output

It receives a `TaskRequest` with the brief and the brand agent's result:

```json
{"task": "social",
 "brief": {"product": "handmade tote bags", "location": "San Jose, CA", "budget_usd": 2000},
 "inputs": {"brand": {"name": "…", "tagline": "…"}}}
```

It replies with a `TaskResult`. Its `data` holds:

| Key | What it is |
|---|---|
| `handles` | One entry per platform: the handle and the sign-up link |
| `bio` | The profile bio |
| `posts` | The first posts |

## Limitations

- It never creates accounts. Instagram, TikTok and X don't allow automated sign-ups, so the founder signs up with the link.
- It doesn't say a handle is free unless it has checked.

## About

Part of LaunchKit, built at SJSU Fetch-a-thon 2026. Source: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
