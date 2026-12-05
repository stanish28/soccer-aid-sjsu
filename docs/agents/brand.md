# LaunchKit Brand: name ideas, tagline and colors for a new brand

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

A specialist agent inside LaunchKit. Given a product and a city, it proposes three brand names, each with a tagline, and a three-color palette that the website agent uses.

**To use it, chat with the LaunchKit agent (`launchkit-orchestrator`) in ASI:One.** This agent doesn't chat. It only answers task requests from the orchestrator.

## What it does

- Asks the ASI:One model for three distinct names of one or two words, easy to spell, avoiding famous brands.
- Picks the first as the recommendation and lists the other two.
- Returns a background, text and accent color as hex codes. If the model's colors aren't valid, it uses a default palette.

## Input and output

It receives a `TaskRequest` with the founder's brief:

```json
{"task": "brand",
 "brief": {"product": "handmade tote bags", "location": "San Jose, CA", "budget_usd": 2000}}
```

It replies with a `TaskResult`. Its `data` holds:

| Key | What it is |
|---|---|
| `name` | The recommended name |
| `tagline` | Its tagline |
| `options` | All three names with their taglines |
| `colors` | Background, text and accent colors, as hex codes |

## Limitations

- Names are **not checked** for trademarks, business registrations or domain availability. Check before you commit to one.
- Needs the ASI:One model. If the model doesn't answer, it reports that the step didn't finish.

## About

Part of LaunchKit, built at SJSU Fetch-a-thon 2026. Source: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
