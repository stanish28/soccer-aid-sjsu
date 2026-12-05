# LaunchKit Social: bio, launch posts and sign-up links for a new brand

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

A specialist agent inside LaunchKit. Using the brand agent's name and tagline, it writes a profile bio and three launch posts, and gives the founder handles to try and the sign-up link for Instagram, TikTok and X.

**To use it, chat with LaunchKit (`@launchkit`) in ASI:One.** This agent doesn't chat. It only answers task requests from the orchestrator.

## What it does

- Asks the ASI:One model for a bio of at most 140 characters that says what the brand sells and where, and three posts: the launch, what the product is and who it's for, and an invitation to follow and see the new website. The prompt allows only the facts it's given: no invented prices, discounts, dates, materials, staff, shipping terms, awards, reviews or customer counts.
- The bio doesn't say people can buy yet, since the shop opens only when the founder creates a Buy link.
- Suggests a handle for each platform from the brand name, cut to that platform's length limit (Instagram 30, TikTok 24, X 15), with two alternatives such as `shop…` or the name plus the city's initials.
- Gives each platform's sign-up link. The founder signs up; the agent never does.

## Input and output

It receives a `TaskRequest` with the brief and the brand agent's result:

```json
{"task": "social",
 "brief": {"product": "custom printed tote bags", "location": "San Jose, CA", "budget_usd": 2000},
 "inputs": {"brand": {"name": "…", "tagline": "…"}}}
```

It replies with a `TaskResult`. Its `data` holds:

| Key | What it is |
|---|---|
| `handles` | One entry per platform: `platform`, `handle`, `alternatives`, `signup_url`, and `available`, which is always null because it isn't checked |
| `bio` | The profile bio |
| `posts` | The three launch posts |

## Limitations

- It never creates accounts or logs in anywhere. Instagram, TikTok and X don't allow automated sign-ups, so the founder signs up with the link.
- It doesn't check whether a handle is free, and says so. If one is taken, the founder picks an alternative.
- It needs the brand agent's name. Without it, or if the model doesn't write the copy, it reports that the step didn't finish.

## About

Part of LaunchKit, built at SJSU Fetch-a-thon 2026. Source: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
