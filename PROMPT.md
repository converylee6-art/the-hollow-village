# Cloud agent prompt

Read README.md, then BRIEF.md, then work through Phase 1 → Phase 2 → Phase 3 one after another. Do not stop or wait for approval: the owner checks back when everything is done. Self-audit, commit and push after each phase, then write DONE.md. If something is unclear, choose the option that best fits the brief, note it in DONE.md and keep going.

To build every Hollow map in one run, use the master prompt below. It covers icecamp → asylum → village → suburb → hunting-grounds, one after another.


You are building five new maps for **The Hollow** (Roblox, OG Dead by Daylight style). Each map has its own private repo under `converylee6-art`. **Work through each of these, one after another, in this order. Do not stop and wait for approval at any point. The owner will check back when all of them are done.**

1. **the-hollow-icecamp** (Grayling Lake Ice Camp). Phases 1 and 2 are already done on branch `claude/laughing-brahmagupta-ydrxgv`. Continue on that branch.
   - **The Hollow no longer uses hooks.** Survivors go on **altars**. Replace every hook marker with an `Altar` marker: a 12×16×12 clear space, at least 6 studs of clear radius and 16 studs of headroom. Update the plan to match.
   - Then do Phase 3 (the builder script).
2. **the-hollow-asylum** (Ashgrove Asylum): Phases 1, 2 and 3.
3. **the-hollow-village** (Saltmarsh Harbour): Phases 1, 2 and 3.
4. **the-hollow-suburb** (Larkspur Lane): Phases 1, 2 and 3.
5. **the-hollow-hunting-grounds** (The Hollow Hunting Grounds, 2v6): Phases 1, 2 and 3.

**For each repo:**
- Read its `README.md`, then its `BRIEF.md`, all the way through, before you start. The brief is the spec. Follow its rules exactly: content rules, the never list, scale, markers and lighting.
- Work through Phase 1 (layout plan), then Phase 2 (Blender models and renders), then Phase 3 (Luau builder script), without pausing.
- At the end of each phase:
  - self-audit against the brief and fix what fails;
  - commit and push to a branch named `claude/<map>-build`, using the existing branch for Ice Camp.
- When all three phases are pushed, write `DONE.md` at the repo root:
  - what was delivered;
  - the self-audit;
  - anything you could not meet, with the reason.
  Then move straight on to the next repo.
- Quality over speed. No primitive-box props, no random scattering, no floating or clipping. Never model our gameplay assets (obelisks, altars, gates, pallets, lockers, chests, hatch): only leave the markers.

If something in a brief is unclear, choose the option that best fits the brief and the OG DBD feel, note it in `DONE.md`, and keep going. Never stop to ask.

When all five repos have a `DONE.md`, finish with one short summary: each repo, its branch, and the main gaps.
