# LaunchKit Website: a one-page site for a new brand, put online

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

A specialist agent inside LaunchKit. Using the brand agent's name, tagline and colors, it writes a one-page site for the new brand and deploys it to Vercel, then hands back the link.

**To use it, chat with the LaunchKit agent (`launchkit-orchestrator`) in ASI:One.** This agent doesn't chat. It only answers task requests from the orchestrator.

## What it does

- Asks the ASI:One model for a headline, a subheading, three features and a short about section. The prompt forbids invented awards, reviews and customer counts.
- Fills a page template in the brand's colors. Every piece of text is escaped before it goes into the page.
- Deploys the page to Vercel and returns its public link.

## Input and output

It receives a `TaskRequest` with the brief and the brand agent's result:

```json
{"task": "website",
 "brief": {"product": "handmade tote bags", "location": "San Jose, CA", "budget_usd": 2000},
 "inputs": {"brand": {"name": "…", "tagline": "…", "colors": ["#FAF7F2", "#1F2933", "#C2410C"]}}}
```

It replies with a `TaskResult`. Its `data` holds `url`, the public link, and `html`, the page itself.

## Limitations

- One page, no shop or checkout yet.
- Without a Vercel token on the deployment, it writes the page but can't put it online, and says so.
- Publishing to Vercel hasn't been confirmed against the live service yet.

## About

Part of LaunchKit, built at SJSU Fetch-a-thon 2026. Source: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
