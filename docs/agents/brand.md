# LaunchKit Brand: name ideas, tagline and colors for a new brand

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

A specialist agent inside LaunchKit. Given a product and a city, it proposes three brand names, each with a tagline, and a three-color palette that the website agent uses.

**To use it, chat with LaunchKit (`@launchkit`) in ASI:One.** This agent doesn't chat. It only answers task requests from the orchestrator.

## What it does

- Asks the ASI:One model for three distinct names of one or two words, easy to spell, avoiding famous brands.
- Writes a tagline for each from the product and city it was given. It doesn't claim materials or methods the founder didn't mention.
- Picks the first as the recommendation and lists the other two.
- Returns a background, text and accent color as hex codes. If the model's colors aren't valid, it uses a default palette.
- Checks which `.com` names for the recommended brand are unregistered right now (the name itself, `shop…`, `get…`, and the name plus a product word), by asking the `.com` registry's RDAP service. The check is capped at 3 seconds and never holds up the brand.

## Input and output

It receives a `TaskRequest` with the founder's brief:

```json
{"task": "brand",
 "brief": {"product": "custom printed tote bags", "location": "San Jose, CA", "budget_usd": 2000}}
```

It replies with a `TaskResult`. Its `data` holds:

| Key | What it is |
|---|---|
| `name` | The recommended name |
| `tagline` | Its tagline |
| `options` | All three names with their taglines |
| `colors` | Background, text and accent colors, as hex codes |
| `domains` | Each `.com` idea with `available`: true (unregistered), false (taken) or null (couldn't tell) |

## Limitations

- Names are **not checked** for trademarks or business registrations. Check before you commit to one.
- The `.com` check says whether a domain is registered right now. It doesn't reserve or buy anything.
- Needs the ASI:One model. If the model doesn't answer, it reports that the step didn't finish.

## About

Part of LaunchKit, built at SJSU Fetch-a-thon 2026. Source: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
