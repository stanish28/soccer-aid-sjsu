# LaunchKit: start a side hustle in one ASI:One chat

LaunchKit is a team of eight Fetch.ai agents that takes one person from "I want to sell custom printed tote bags in San Jose with $2,000" to a researched, priced, branded side hustle with a live website. All of it happens in one ASI:One chat. You talk to one agent, LaunchKit (`@launchkit`). It hands the work to specialist agents, posts each result back into the chat, and asks your approval before anything that involves money.

Entry for SJSU Fetch-a-thon 2026, track "Build an AI agent that gets hired".

## The problem, and who has it

One person wants to start selling something on the side, with savings under $2,000. Before the first sale they have to answer the same questions every time:

- Who already sells this near me, and for how much?
- Where do I buy stock, what does one unit cost, and what is the minimum order?
- Do the numbers work after fees? How many do I need to sell to get my money back?
- What do I call it, and where do people buy it?

By hand, that means hours across Google Maps, Etsy, Alibaba, a spreadsheet, a name generator and a website builder, with nothing connecting them. Most people with a small budget have nobody to do this for them.

## The job LaunchKit is hired for

Do that first week of groundwork for one person, from real data, in one conversation, and do not spend money without asking. The numbers are tied together: the price comes from the market research, the margin from the supplier's real unit cost, and the website from the brand.

## What it does, step by step

1. **Intake.** You type your idea. LaunchKit reads it with the ASI:One model and fills an intake card: product, city and state, budget, and where you'll sell. You confirm it or edit it.
2. **Free market preview.** The market agent looks up shops selling your product nearby on Google Maps and current listings on Etsy (both through Apify). It returns local competitors with Maps links, a suggested price just under the typical Etsy price with what Etsy keeps in fees per sale, and a one-line trend based on recent Etsy demand.
3. **The $49 Launch Kit.** Under the preview is a card: **Unlock for $49** or **Not now**. Only when you unlock does LaunchKit send a payment request over the Agent Payment Protocol carrying a Stripe test-mode checkout, for ASI:One to show in the chat. LaunchKit asks Stripe to confirm the payment, the amount and that it belongs to this founder's job before starting.
4. **Specialists run in parallel.** Each one reports back as soon as it finishes:
   - **Suppliers.** Wholesale listings from Alibaba (through Apify), each with a link. It recommends one whose first order fits the budget, ranked by how well the listing matches the product, then real stock over giveaway stock, then track record (rating weighted by review count, years, verified status), and returns its unit cost and minimum order. It says the price is the factory price, with shipping, duty and the founder's own printing on top.
   - **Finance.** It waits for market and supplier results. Then it works out selling price, what selling costs per sale (Etsy's fees from the market agent when you sell online, card fees of 2.9% + $0.30 when you sell in person), profit per sale, first order cost, whether it fits the budget, and break-even units. It says plainly that the unit cost is Alibaba's list price before shipping, import duty and your own printing.
   - **Brand.** Three names with taglines and a colour palette, from the ASI:One model. It also checks up to four `.com` names for the top pick against the `.com` registry (Verisign RDAP) and names the unregistered ones.
   - **Website.** It writes copy for a one-page, phone-first site from the brand, with a shop card for the product (it shows the price and a Buy now button once a Buy link exists, and "Price coming soon" before that), and deploys it to Vercel, so you get a public link that opens without a login.
   - **Social kit.** A short profile bio and three launch posts from the ASI:One model, plus handle ideas and the sign-up link for Instagram, TikTok and X. It never signs up for you and never claims a handle is free: it doesn't check, so you try the handle on the sign-up page.
5. **Launch Kit card.** One card with every section, plus buttons: open your website, get a supplier quote, create a Buy link, and see the action log.
6. **First stock order, agent to agent.** LaunchKit asks the simulated Demo Supplier's agent for a quote, counters once at 5% below, and gets a final price. It then shows an approval card with the supplier, unit price and savings, order total, deposit due now (30%), delivery time, and "Test funds only". Only after you approve does it send the purchase order. When the supplier asks for the deposit over the Payment Protocol, LaunchKit pays only if the amount matches what you approved, to the cent, and only once. Then it verifies the supplier's order confirmation.
7. **Buy link.** On request, LaunchKit prepares a Stripe Payment Link for your product at the finance price and shows an approval card. The card lists the price, who receives the money, the money moved now (none), how to undo it, and the test card. After you approve, it creates the link and asks Stripe to confirm it is test mode, active and at the approved price. It then rebuilds your website with a Shop button that opens it. You can switch the link off at any time.
8. **Action log.** Ask "what have you done so far?" at any point. Every action is listed with its time and whether you approved it.

## Safety: prepare, approve, execute, verify

The two actions LaunchKit takes on your behalf, the supplier deposit and the Buy link, go through one gate (`launchkit/actions.py`). The $49 kit is different: you pay it yourself on Stripe's own checkout.

- **Prepare:** build an approval card with the details. The supplier order card shows the amounts, the supplier and that only test funds move. The Buy link card also shows who receives the money and how to undo it.
- **Approve:** nothing runs until you approve. One approval covers one action. It is cleared before the action runs, so it can't be replayed.
- **Execute:** only then.
- **Verify:** check the result with the other side (Stripe, or the supplier's order confirmation) and log it.

Other rules the code enforces:

- **Test mode only.** `LIVE_MODE` is off. LaunchKit refuses any Stripe key that isn't a test key, and the supplier deposit is test funds.
- **Never asks for sensitive details.** LaunchKit never asks for a card number, password, bank login or SSN in chat. Payment happens on Stripe's own checkout.
- **Trusts only expected senders.** It accepts results only from the agent it asked, and payments only for the checkout it created.
- **No invented results.** A specialist with no real result raises an error instead of inventing one. If a specialist fails or doesn't answer within 120 seconds, LaunchKit says so and delivers the rest of the kit.

## Fetch.ai technology, mapped to the judging criteria

| Criterion | Weight | What LaunchKit does |
|---|---|---|
| Real-world impact | 30% | A concrete job a person would pay for: one person, a side hustle, under $2,000, from idea to priced product and live site. |
| Functionality | 25% | Real data from Google Maps, Etsy and Alibaba via Apify. A live Vercel deploy. `tests/test_flow.py` plays whole conversations in one process through the real orchestrator, finance, brand, website and Demo Supplier agents and the real uAgents messages. It fakes the LLM, Stripe, Vercel and the market and supplier agents, and swaps social for an agent that never answers to test the timeout. It checks the kit, the negotiated price, the deposit and replay protection. |
| Use of Fetch.ai tech | 20% | **Agentverse:** eight agents, each with a profile and a README carrying both badges. **Chat Protocol:** LaunchKit chats in ASI:One. **ASI:One workflow:** the whole flow happens in one chat, and the asi1 model handles intake, names and copy. **Payment Protocol in both roles:** seller for the $49 kit, buyer for the supplier deposit. **Multi-agent:** an orchestrator plus six specialists, with a dependency plan, and the simulated Demo Supplier as the eighth agent. **Interactive Cards:** intake form, review, approval and Launch Kit cards, each with a plain-text fallback. |
| User experience | 15% | One chat, one card per decision, results as they land, a plain action log. |
| Innovation | 10% | Agent-to-agent purchasing: LaunchKit negotiates with the simulated Demo Supplier's agent over a small `SupplierRFQ` protocol and pays a deposit over the Payment Protocol after the founder approves. Another supplier agent that speaks the protocol can be swapped in (`SUPPLIER_AGENT_ADDRESS`), though this build pays deposits in test funds only. |

## Business model, as built

The full Launch Kit costs **$49, one time**, after the free market preview. That is the only revenue built.

Next, not built: a share of supplier orders placed through LaunchKit, and payouts straight to the founder's own Stripe account (Stripe Connect).

## What's real, what's test mode, what's simulated, what's next

- **Real data:** market research (Google Maps and Etsy) and supplier research (Alibaba), both through Apify, tested live by lane B. Results are cached for 72 hours, so a repeat search is instant.
- **Real services:** brand names, website copy and the social kit come from the ASI:One API. The website deploys to Vercel at a public URL. All tested live by lane C: ten runs in a row on the demo line with no failures, and runs for four other products (soy candles, coffee mugs, embroidered hoodies, vinyl stickers). Lane B ran market and supplier research for the same four.
- **Test mode:** the $49 Stripe checkout and the Buy link use Stripe test mode, and no real money moves. Buy link payments go to LaunchKit's own Stripe test account, not the founder's. Both were checked against the real Stripe API in test mode: the kit checkout is created, and the Buy link is created, verified at the approved price and switched off. On Dec 4 the whole flow ran in real ASI:One on the submission agents: the cards, the Stripe checkout inside the chat with a completed $49 test payment, the supplier order and the Buy link.
- **Simulated:** the **Demo Supplier** is a simulated factory agent, labelled "simulated" in its quotes, its Agentverse profile and its code. Its prices are made up, about 10% over the researched unit cost. It exists to show the flow a real supplier's agent would run: quote, one round of negotiation, purchase order, deposit. The stock order goes to it, not to the Alibaba suppliers, which are shown as research with links. The deposit is test funds with a test transaction id.
- **Next:**
  - Domain checks for endings other than `.com`, and trademark checks for the brand name.
  - Checking whether a social handle is free.
  - Real supplier agents in place of the simulated one.
  - Live payments to the founder's own account.

## Team

| Name | Lane |
|---|---|
| stanish28 (lead) | Orchestrator, payments, approvals, tests |
| singhprabal1 | Market and supplier research |
| Aditya03Soni | Brand, website, social, finance |
| Dhruv-cs50 | Buy link, hosting, Agentverse profiles, docs, demo video |

## Links

- Code: https://github.com/stanish28/soccer-aid-sjsu
- Demo video: _(link added before submission)_
- ASI:One shared chat: _(link added before submission)_
- Agentverse profiles:
  - LaunchKit (`@launchkit`): https://agentverse.ai/agents/details/agent1qw3y2yk8ukq8ejz5wn6mtxegz3zz7vd8pepgrrzg2xm2eqpze7ls2e0zenu/profile
  - Market: https://agentverse.ai/agents/details/agent1qtrdnskpycfy2zy4tpjfeh2r6twmutdpeqs36ghz6w57cymcmhs4s4ac86s/profile
  - Supplier: https://agentverse.ai/agents/details/agent1q2cprxqkatvtrmgjnsmq4d5739l3urc8en8rhn6wf2u88azh5pcaj4zhwws/profile
  - Finance: https://agentverse.ai/agents/details/agent1qtm044khed5na2ky0qdt0yqmed2xycaqlnvp7p0yxrtyl9kev3a0vn75ljg/profile
  - Brand: https://agentverse.ai/agents/details/agent1qvusg7w44dvkztqlp4un0mll68j8y55pz7jr5xrj3afz7xumq6fz5dj0rdl/profile
  - Website: https://agentverse.ai/agents/details/agent1q2ynku90etc4j900l9jp7n5fa43zrxwshmn492cknuv9p0w2e7tkgq85wt2/profile
  - Social: https://agentverse.ai/agents/details/agent1q0j4nfv5ffvy4376dh6ecs2h8jtamjre2vnc38vw3tc0rn52jsjkkwdjkfy/profile
  - Demo Supplier (simulated): https://agentverse.ai/agents/details/agent1qdjjaege2eda533y3qgcug2hrnkl3rcn7selmjf4u503hytjz47mc6prwfx/profile

## Reused code

The organisers allow tools built before the hackathon, as long as teams say which parts are reused. The agents, the tools they call, the tests and the docs were written during the hackathon. The first commit was on Dec 4 at 2:44 PM PST. `media/` (launch-video and site-check tooling) is adapted from a personal launch-video toolkit built before the hackathon. It was merged into `main` on Dec 4 after the organisers said earlier tools are allowed. The agents don't use it. LaunchKit uses open-source libraries (uAgents, the Stripe and OpenAI Python SDKs, aiohttp), listed in `requirements.txt`. It also uses third-party services: Apify scrapers, Stripe, Vercel and the ASI:One API.
