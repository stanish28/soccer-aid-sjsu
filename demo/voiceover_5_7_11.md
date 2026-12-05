# Voiceover lines for scenes 5, 7 and 11

These three lines read numbers off the screen, so they're recorded only after the real take exists. The wording is copied from `docs/DEMO_SCRIPT.md`. Fill in each **[FILL IN: …]** with exactly what the take shows, and say nothing the screen doesn't show. If a number isn't on screen, drop that part of the sentence rather than guess.

Record each line with the same voice as the other clips (ElevenLabs "Justin Time", voice ID `uFIXVu9mmnDZ7dTKCBTX`, model `eleven_v4`, one take). Save them in the voiceover folder as `05-preview.mp3`, `07-results.mp3` and `11-buy-link.mp3`; `edit.py` picks any file whose name starts with the scene number.

## Scene 5: free market preview

> "First a free preview: shops near San Jose from Google Maps, what totes sell for on Etsy, **[FILL IN: suggested price shown in the preview]**, and whether they're selling right now. I only pay if I want the rest."

From the take:

| Placeholder | Where on screen | Value |
|---|---|---|
| Etsy price | "Free preview of your market" message | **[FILL IN]** |

## Scene 7: results arrive

> "Now the orchestrator hands the brief to the specialists. Suppliers come from real Alibaba listings: **[FILL IN: supplier name]** at **[FILL IN: unit cost]** a unit, minimum **[FILL IN: minimum order]**, the factory price before shipping and printing. Finance works out the margin after Etsy's fees and the break-even: **[FILL IN: break-even]** sales. The brand agent names it **[FILL IN: brand name]** and checks which .com names are still unregistered. The social agent writes a bio and three launch posts with sign-up links."

From the take:

| Placeholder | Where on screen | Value |
|---|---|---|
| Supplier | Suppliers result | **[FILL IN]** |
| Unit cost | Suppliers result | **[FILL IN]** |
| Minimum order | Suppliers result | **[FILL IN]** |
| Break-even | Finances result | **[FILL IN]** |
| Brand name | Brand result | **[FILL IN]** |

## Scene 11: Buy link

> "Now I want to sell. It makes a Stripe Buy link for **[FILL IN: product on the Buy link card]** at **[FILL IN: price on the Buy link card]**, and again asks first: the money goes to LaunchKit's Stripe test account, nothing moves now, and I can switch it off any time. Once I approve, it rebuilds my site with a Shop button that opens Stripe's checkout, in test mode with card 4242."

From the take:

| Placeholder | Where on screen | Value |
|---|---|---|
| Buy link product | Buy link approval card, "Product" row | **[FILL IN]** |
| Buy link price | Buy link approval card, "Price" row | **[FILL IN]** |

If a scene didn't happen in the take (for example no Buy link card), leave its clip out. That scene stays silent, and the close mentions it once as coming next, as `docs/DEMO_SCRIPT.md` says.
