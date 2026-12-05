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

Task 1: brand and website through `try_agent` with a real ASI:One key. Waiting on the key (see Blocked). Meanwhile starting task 3 (the site template) and task 4 (`social.py`), which can be built and tested with sample copy.

## Done

## Blocked

Tasks 1 and 2 need `ASI1_API_KEY` and a `VERCEL_TOKEN` on this machine.

## Requests for other lanes

- **A:** put `Aditya03Soni` as lane C's owner in the `AGENTS.md` lane table.
- **A:** share the ASI:One key privately (your task 1).

## Notes for everyone
