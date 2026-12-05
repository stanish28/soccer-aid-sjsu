# LaunchKit Website: a one-page site for a new brand, put online

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

A specialist agent inside LaunchKit. Using the brand agent's name, tagline and colors, it writes a one-page site for the new brand and deploys it to Vercel, then hands back the link.

**To use it, chat with LaunchKit (`@launchkit`) in ASI:One.** This agent doesn't chat. It only answers task requests from the orchestrator.

## What it does

- Asks the ASI:One model for a headline, a subheading, three features and a short about section. The prompt allows only the facts it's given: no invented materials, staff, workshop, shipping terms, awards, reviews, customer counts or prices.
- Builds a phone-first page: a header with the brand's initials, the headline, a pattern panel in the brand's colors, three feature cards and an About section. It stacks on a phone and goes two columns on wider screens.
- Escapes every piece of text. It only uses the brand's colors if they're valid and readable (at least 4.5:1 contrast), otherwise a safe default palette.
- Adds a shop card after the headline: a drawing of the product type in the brand's colors, the product, and one sentence about it. Given a Buy link (an `https://` `buy_url`) it shows a **Shop** button, and on the card the approved price with **Buy now**. Without one the card says "Price coming soon", never a guessed price.
- For printed, embroidered or engraved products it adds a short **How it works** strip.
- Eases sections into place as you scroll, and switches that off for visitors who ask for reduced motion.
- Deploys the page to Vercel and returns its public link.

## Input and output

It receives a `TaskRequest` with the brief and the brand agent's result:

```json
{"task": "website",
 "brief": {"product": "custom printed tote bags", "location": "San Jose, CA", "budget_usd": 2000},
 "inputs": {"brand": {"name": "…", "tagline": "…", "colors": ["#FAF7F2", "#1F2933", "#C2410C"]}}}
```

An optional `"buy_url"` in `inputs` adds the Shop button. Optional `"buy_price_usd"` and `"buy_name"` put the approved price and product name on the shop card.

It replies with a `TaskResult`. Its `data` holds `url`, the public link, and `html`, the page itself.

## Limitations

- One page. Buying happens on the Stripe Buy link the Shop button opens, in test mode.
- If the model doesn't write the copy, it reports that the step didn't finish rather than publish a thin page.
- Without a Vercel token on the deployment, it writes the page but can't put it online, and says so.
- The site lives at a `vercel.app` address, not the brand's own domain. Republishing the same brand name updates the same site.

## About

Part of LaunchKit, built at SJSU Fetch-a-thon 2026. Source: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
