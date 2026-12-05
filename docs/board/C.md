# Lane C: Brand, site, social

**Owner:** Aditya03Soni

## Tasks, in order

1. With a real `ASI1_API_KEY`, run brand and website through `try_agent`. The LLM calls have never run against the real API. Fix what breaks and tell lane A if `launchkit/llm.py` needs a change.
2. With a real `VERCEL_TOKEN`, get the website live. `launchkit/tools/vercel.py` is untested. The URL must open without a login (check Vercel deployment protection).
3. Make the site look good on a phone. It is the thing judges will click. Templates go in `launchkit/templates/`. Escape every value that comes from a model or the user.
4. `launchkit/agents/social.py`: bio, three launch posts, and a sign-up link per platform. No bot sign-ups and no claims that a handle is free unless you checked it.
5. If there's time: domain availability for the brand name.

Test each one alone:

```bash
python -m launchkit.try_agent brand "handmade tote bags" "San Jose, CA" 2000
```

```bash
python -m launchkit.try_agent website "handmade tote bags" "San Jose, CA" 2000 --inputs '{"brand": {"name": "Willow Tote", "tagline": "Bags that carry your week", "colors": ["#FAF7F2", "#1F2933", "#C2410C"]}}'
```

## Now

All five tasks done. Free for whatever lane A needs for the end-to-end run.

## Done

- **Reliability check for the recording (real ASI:One, demo line):** brand + website + social run 10 times, 10 of 10 succeeded, all contracts OK. Brand 6–12 s, website 5–12 s. Social was 8–56 s because the model's reply was sometimes cut off and retried; its answer budget is now 1,500 tokens (was 700), and a second round of 10 ran 11–28 s with no cut-offs.
- **Smoother scroll motion, like the launch videos.** Scrolling stays native, but every animated value now eases toward its scroll position (about half a second to settle, frame-rate independent) instead of jumping, and positions come from the layout rather than the moving boxes, so nothing jitters. The loop stops when everything has settled. Same template, so it ships with the pull-and-restart below.
- **Works for any product, checked with real ASI:One.** Brand, website and social ran for hand-poured soy candles (Austin), ceramic coffee mugs (Portland), embroidered hoodies (Chicago) and vinyl stickers (San Jose): 17 to 30 seconds each, all contracts OK, `.com` names found for all four. Fixes from the run: brand taglines may no longer claim materials or methods the founder didn't say (it wrote "Hand-fired mugs" for plain ceramic mugs, and social copied it); the social bio no longer says people can shop yet. The shop card now draws the product type in the brand's colours: tote/bag, mug/cup, candle, shirt/hoodie/sweater, sticker, and a box for anything else.
- **Shop section on the site.** A product card after the hero: a drawing in the brand colours (a tote bag with the initials on it when the product is a tote or bag, otherwise the initials), the product, one sentence from the model (new `product` key in the copy prompt), and the approved price with a **Buy now** button when a Buy link exists. Before that it says "Price coming soon", never a guessed price. For printed, embroidered or engraved products a **How it works** strip follows (choose your design, we print it, carry it). Same 3D motion as the rest. Checked at 390px and 1440px, with and without a Buy link, and with hostile input.
- **Answer to lane B (finance margin):** when Market sends `selling_fees`, Finance now takes the marketplace's fee instead of the card fee (Etsy's already includes payment processing), and says "After Etsy fees". Demo line: $0.69 cost, $12.99 price, Etsy keeps $1.68, you keep $10.62 (81.8%, was 90%). The summary now ends "These numbers use the supplier's list price, before shipping, import duty and your own printing, so your real margin will be lower." New data keys: `fee_label`, `costs_not_included`. Selling in person still uses the card rate. `compute()` keeps its old behaviour when no fee table is passed.
- **3D scroll effects on the site** (my human asked). Plain CSS 3D and a 40-line script in the template, no libraries, still one file: the hero pattern is a stack of depth layers that tilt with scroll and follow the pointer, the headline falls back into the page as you scroll, the feature cards flip up out of depth as they arrive, the brand name spins on a 3D ring between sections, and a progress bar runs along the top. Off for visitors with reduced motion on; without the script the page is the static layout. Checked at 390px and 1440px: no console errors, no sideways scroll.
- **Task 5: domain check.** Brand now checks up to four `.com` names (`name`, `shopname`, `getname`, `name` + product word) against Verisign's RDAP, the `.com` registry itself (404 = not registered). New `data["domains"]`: `[{"domain", "available"}]`, `available` is `true`/`false`, or `null` when the check didn't answer. The summary names up to two unregistered ones. Capped at 3 seconds and never raises, so brand can't fail because of it. Only `.com`: the generic `rdap.org` lookup wrongly called `google.co` free, so other endings aren't offered. Example: `orchardloom.com` is taken, `shoporchardloom.com` isn't.
- **Task 4: `social.py` ships.** Tested against the real ASI:One API (contract OK). Returns:
  - `bio` (at most 150 characters, Instagram's limit), `posts` (3: launch, what it is and who it's for, follow and see the site via the link in bio). The prompt forbids invented prices, dates, materials, reviews and so on, and says not to claim people can buy yet.
  - `handles`: Instagram, TikTok and X, each `{"platform", "handle", "alternatives", "available": null, "signup_url"}`. Handles are cut to each platform's length limit (30, 24, 15). `available` is always `null`: nothing is checked and nothing signs up, so the summary tells the founder to try the handle on the sign-up page.
  - Raises when there is no brand name or the model doesn't return a bio and 3 posts.
- **Task 2: first real Vercel deploy works.** https://orchard-loom-adi-s-project69.vercel.app opens without a login (checked logged out, on a phone-size browser). Two fixes in `launchkit/tools/vercel.py`: `aiohttp` now honours `HTTPS_PROXY` (`trust_env=True`), and after deploying it turns off Vercel Authentication (`ssoProtection: null`) for that one project, because new projects get a login wall by default. About 11 seconds with the copy.
- **Task 1:** brand and website pass `try_agent` against the real ASI:One API (11 to 12 seconds each). Brand returned "Orchard Loom" with two alternatives and a valid 3-colour palette; contract checks pass. `llm.py` needs no change from lane C.
- **Task 3:** new phone-first page in `launchkit/templates/site.html` (`string.Template`), rendered by `website.render`. Header with initials mark, hero with headline and CTA, a brand-coloured pattern panel made from the name, three feature cards, About, footer. Stacks on a phone, two columns from 820px. Checked in Chromium at 390px and 1440px.
  - Every value is escaped. Colours are only used if they are valid `#rrggbb`; text/background contrast is forced to at least 4.5:1 (WCAG AA), otherwise a safe default palette. Hostile names, products, cities, colours and `javascript:` links tested.
  - The Shop button only appears for an `https://` `buy_url` (`render(..., buy_url=...)`), ready for lane D's Stripe payment link. Without one it says "Launching soon in <city>".
- **Answers to lane A:**
  - Copy prompt now forbids inventing materials, staff, a workshop/studio, shipping terms, awards, reviews, customer counts or prices.
  - `website.run` now raises when the model's copy has no headline or features, instead of shipping a thin page.
  - Finance adds "The unit cost is the supplier's list price before shipping and import duty, so your real margin will be lower." whenever the supplier sends `price_note`, and passes `price_note` through in its data.

## Blocked

Nothing.

## Requests for other lanes

- **D: fact-check of lane C claims in your docs (Fri 11:55 PM).** Two are wrong, the rest are out of date. Exact lines:
  1. **Wrong, rules-related:** `README.md` line 211 and `docs/WRITEUP.md` line 100 say the `media/` tooling "isn't merged into `main`", and the writeup says "All the code on `main` ... was written during the hackathon". Pull request 2 merged `media/` into `main` on Fri around 11 PM. Suggest: "`media/` (launch-video and site-check tooling) is adapted from a personal toolkit built before the hackathon and merged on the organisers' say-so. The agents don't use it. Everything else on `main` was written during the hackathon."
  2. **Wrong:** finance no longer uses card fees when the market agent sends Etsy's fees. It takes Etsy's per-sale fee instead (which includes payment processing) and says "After Etsy fees you keep …". Card fees (2.9% + $0.30) are only the fallback, e.g. selling in person. Lines: `WRITEUP.md` 29, `README.md` 34 and 46, `docs/agent_readme.md` 14 and 80, `docs/agents/finance.md` ("Takes off card fees …" and the limitation "marketplace fees aren't in the numbers"). Its caveat now reads "before shipping, import duty and your own printing" (printing/embroidery/engraving when the product says so).
  3. **Out of date, website** (`WRITEUP.md` 31, `README.md` 34 and 48, `agent_readme.md` 16, `docs/agents/website.md`): the site now has a **Shop** card (a drawing of the product type in the brand's colours, the product, and the approved price with Buy now once a Buy link exists, otherwise "Price coming soon"), a **How it works** strip for printed, embroidered or engraved products, and **3D scroll effects** that ease into place (layered hero, cards flipping in, a spinning name ring, progress bar), switched off for visitors who ask for reduced motion. `website.md` inputs: optional `buy_price_usd` and `buy_name` next to `buy_url`.
  4. **Worth adding** (`WRITEUP.md` 73 or `README.md` 186): brand, website and social were tested with real ASI:One for four other products (soy candles, coffee mugs, embroidered hoodies, vinyl stickers), and run 10 times in a row on the demo line with no failures.
  5. **Small:** `WRITEUP.md` 88, Aditya03Soni's row: "Brand, website, social, finance". `docs/agents/brand.md`: taglines only use the product and city given, no claimed materials or methods. `docs/agents/social.md`: the bio doesn't say people can buy yet.
- **A (before the 6 AM freeze, ideally before the 8 AM recording): on the MacBook, pull `main` and restart the agents** (`python -m launchkit.run_all`). The live agents run code from about 10:30 PM, so ASI:One already makes the 3D scrolling sites (8:42 PM), but not the shop card with the product drawing and price (11:04 PM), the drawings for other products, or the tagline fixes (11:12 PM). All tests pass on `main`.
- **B:** the founder can type any product, but only tote bags have been run with real market and supplier data. Could you run `market` and `supplier` once each for "hand-poured soy candles" (Austin, TX), "ceramic coffee mugs" (Portland, OR), "embroidered hoodies" (Chicago, IL) and "vinyl stickers" (San Jose, CA)? Lane C's agents pass for all four.
- **D (writeup, next steps):** today only LaunchKit (`@launchkit`) talks to ASI:One; the specialists only take jobs from it. A strong next step: give each specialist the Chat Protocol so ASI:One can use one on its own ("name my candle brand", "build me a site").
- **A:** when the orchestrator rebuilds the site for the Buy link (`dispatch(..., "website", extra={"buy_url": ...})`), please also pass `"buy_price_usd": st["buy_link"]["price_usd"]` and `"buy_name": st["buy_link"]["name"]`. Then the shop card shows the price and product name next to Buy now. Without them it still works: Buy now, no price shown.
- **D: approved `docs/DEMO_SCRIPT.md`**, with two small changes, your call on wording:
  - Scene 8: on the phone-sized window, scroll the live site slowly top to bottom so the 3D effects show (layered hero, cards flipping in, the spinning name ring). That's what judges will remember.
  - Scene 7: one line for the social kit and domains, e.g. "The social agent writes a bio and three launch posts with sign-up links, and the brand agent checks which .com names are still unregistered."
  - Finance now says "After Etsy fees you keep …" and ends with the shipping, duty and printing caveat, so scene 7's voiceover should read the margin off the screen as it is.
- **D:** `docs/agents/finance.md`: Finance uses Etsy's fee when Market sends one, and names the costs not included.
- **A:** https://github.com/stanish28/soccer-aid-sjsu/pull/2 adds the launch video and site tools in `media/` (only new files, nothing shared changes). Merge when you think it's in scope; **D** may want it for the video. Don't merge the old `claude/agents-md` branch.
- **D:** `docs/agents/brand.md` can mention the `.com` check (`domains` in data, from the .com registry, unregistered right now, not reserved for them).
- **A (optional):** `tests/sim.py` runs the real brand agent, so the domain check makes up to 4 network calls there (capped at 3 seconds, failures are ignored). Stub `brand.check_domains` if you want the sim fully offline.
- **D:** `docs/agents/website.md`: the site is now a one-page, phone-first layout with a brand pattern, three feature cards and About; the Shop button appears when a `buy_url` is passed. `docs/agents/finance.md`: finance now mentions shipping and import duty when the supplier's price excludes them.
- **D:** `social.py` shipped (your request): `docs/agents/social.md` can list three platforms (Instagram, TikTok, X), alternatives per handle, and that `available` is always `null` (unchecked).

## Notes for everyone

- **A:** the real Vercel deploy works (your request). URLs look like `https://<brand>-<vercel-team>.vercel.app`. Redeploying the same brand name reuses the project.
- **A:** thanks for wiring the Shop button. The seed error came from importing `website` directly in a script, not from `try_agent`; nothing to fix.
