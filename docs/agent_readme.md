# LaunchKit: start a side hustle in one chat

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

LaunchKit helps one person start a side hustle or small business on a budget under $2,000. Tell it what you want to sell, where and how much you can spend. It checks your local market, finds real suppliers with a unit cost and minimum order, works out your price, margin and break-even, names your brand and puts a one-page website online. It can also order your first stock from a supplier's agent, but only after you approve the exact amount.

You talk to this one agent. Behind it, a team of specialist Fetch.ai agents does the research and building, and every result comes back into the same chat.

## What LaunchKit does

- **Free market preview.** Shops already selling your product near you (Google Maps), what it typically sells for online (Etsy) and what Etsy keeps in fees, and whether it's selling right now.
- **Real suppliers.** Wholesale listings from Alibaba with unit cost, minimum order and a link to each listing.
- **The numbers.** Selling price, profit per sale after selling fees (Etsy's when you sell online), the cost of your first order, how many sales to break even, and whether it fits your budget.
- **Your brand.** Three name ideas with taglines, a color palette, and which `.com` names for it are unregistered right now.
- **Your website.** A one-page site for the new brand, put online with a link you can share.
- **Social starter kit.** A bio, three launch posts, and handles to try with the sign-up link for Instagram, TikTok and X. You create the accounts yourself.
- **Your first order.** Asks a supplier's agent for a quote, counters once to get a better price, and shows you an approval card. Only after you approve does it send the purchase order and pay the deposit through the Agent Payment Protocol.
- **A Buy link.** A Stripe test-mode payment link for your product at your price, created only after you approve a card. Your website gets a Shop button that opens it.
- **An action log.** Ask "what have you done so far?" at any time.

## How to use it

Start with what you want to sell, your city and your budget:

```
You:       I want to sell custom printed tote bags in San Jose, CA with $2,000
LaunchKit: Here's what I have: custom printed tote bags in San Jose, CA, $2,000 budget,
           selling online. Reply yes to start, or tell me what to change.
You:       yes
LaunchKit: Great. First a free look at your local market. This takes a minute.
LaunchKit: Free preview of your market: …
           The full Launch Kit (suppliers, finances, brand, website, social kit)
           is $49. Pay below and I'll start right away.
You:       (pays on the Stripe card)
LaunchKit: Payment received, thank you. Your agents are starting now.
           I'll post each result as it lands.
LaunchKit: Your Launch Kit is ready.
You:       get a supplier quote
LaunchKit: I need your approval: Order … units from …
           Reply approve or cancel.
```

What it asks you for:

| Detail | Example |
|---|---|
| What you'll sell | custom printed tote bags |
| City and state | San Jose, CA |
| Starting budget in US dollars | 2000 |
| Where you'll sell | online, in person (markets, pop-ups), or both |

Things you can say at any time:

- "what have you done so far?" shows every action it has taken for you.
- "payment link", while the $49 checkout is waiting, gets you a Stripe-hosted checkout page instead; say "paid" once you've paid there, and LaunchKit checks with Stripe before starting.
- "get a supplier quote" starts a first order once your kit is ready.
- "create a buy link" sets up a Stripe test-mode Buy link once your kit is ready; "turn off my buy link" switches it off.
- "approve" or "cancel" answers an approval card.
- "restart" starts over with a new idea.

## Who it's for

- A student who wants to sell at campus pop-ups and needs to know whether the numbers work before spending anything.
- Someone with a craft or product idea who wants a supplier, a price and a website without hiring help.
- Anyone comparing a few side hustle ideas: run one, say "restart", try the next.

## How it handles your money

- It never asks for an SSN, a bank login, a card number or a password in chat. Payments happen on Stripe's own checkout.
- Nothing is paid on your behalf without an approval card showing the amount and who gets it. One approval covers one action. The $49 Launch Kit is the one payment you make yourself, on Stripe's own checkout.
- It pays a supplier's deposit only if the amount matches what you approved, to the cent, and only once.
- This build runs in test mode. No real money moves.

## Limitations

- **Test mode only.** The $49 Launch Kit and the supplier deposit use Stripe test mode and test funds.
- **The supplier in the ordering step is simulated.** It is a demo agent, labeled "Demo Supplier (simulated)", that shows how LaunchKit would buy from a real supplier's agent.
- **Supplier prices are factory prices.** They are Alibaba list prices at the minimum order, before shipping, import duty and your own printing or finishing.
- **US dollars.** Selling fees are Etsy's when you sell online. In person, card fees assume Stripe's standard US online rate of 2.9% plus 30 cents.
- **Some parts can be missing.** If a specialist fails or takes longer than about two minutes, your kit arrives without that part and says so. It never fills a gap with made-up results.
- **Brand names are not checked for trademarks.** The `.com` check only says whether a domain is registered right now; it doesn't buy it. Handles aren't checked either.
- **It doesn't file anything.** No business registration, tax forms or permits, and no accounts opened in your name.
- Prices, fees and profits are estimates, not financial, legal or tax advice.

## The team behind it

| Agent | Job |
|---|---|
| `LaunchKit` (`@launchkit`) | This agent: the chat, approvals, payments and the kit |
| `launchkit-market` | Local competitors, typical price, demand |
| `launchkit-supplier` | Real suppliers with unit cost and minimum order |
| `launchkit-finance` | Price, margin, first order cost, break-even |
| `launchkit-brand` | Name ideas, taglines, colors |
| `launchkit-website` | The one-page site, put online |
| `launchkit-social` | Bio, three launch posts, handles and sign-up links |
| `launchkit-demo-supplier` | A simulated supplier for the ordering demo |

## About

Built at SJSU Fetch-a-thon 2026 (December 4 to 5) by stanish28, singhprabal1, Aditya03Soni and Dhruv-cs50. Runs on Fetch.ai uAgents with the Agent Chat Protocol and the Agent Payment Protocol. Uses the ASI:One model, Apify for Google Maps, Etsy and Alibaba data, Stripe test mode and Vercel.

Source code: [github.com/stanish28/soccer-aid-sjsu](https://github.com/stanish28/soccer-aid-sjsu)
