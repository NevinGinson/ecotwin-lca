# LinkedIn — EcoTwin LCA

## The post (carousel — attach the 5 slides from `/linkedin`)

> I spent a while building an LCA model of a laptop, and it kept telling me things I did not want
> to hear.
>
> **1. A laptop's carbon is made, not used.** 65% of the footprint is spent before you switch it on.
> Which means the biggest lever is not efficiency. It is how long you keep it.
>
> **2. Repair wins. Even the mainboard.** The single largest component in the machine — and
> replacing just that part still beats buying a new laptop by 47%. The repaired laptop would have to
> run 36 more years before a more efficient replacement caught up.
>
> **3. Replacing a working laptop "for efficiency" never pays back.** A 15%-more-efficient machine
> takes 67 years of electricity savings to repay its own embodied carbon. A laptop does not live
> that long.
>
> **4. Recycling is a small lever.** Going from almost no recovery to near-full recovery moves the
> total by about 3 kg CO₂e out of 125. Keeping it longer beats recycling it better. That is not the
> fashionable answer.
>
> **5. And the finding I nearly hid:** four of the six Pareto trade-offs I set out to plot turned
> out not to exist. Lighter, more recycled, more repairable — they all just *reduce* carbon. There
> is nothing to trade away.
>
> I could have drawn a scatter and called a line through it a frontier. It would have looked more
> impressive and been false. Reported honestly it is a stronger result: **the eco-design moves that
> cost nothing should simply be taken. The only real sacrifices are service life and specification.**
>
> ---
>
> **What it is:** EcoTwin — an interactive life-cycle twin of a modular 14-inch laptop. 38 design
> levers, 20 scenarios, a repair-or-replace decision engine, Monte Carlo uncertainty (5,000
> iterations) and an eco-design optimiser that exhaustively searches 46,656 designs.
>
> **What it is not:** a certified ISO 14040/44 study. It is a streamlined comparative model on
> public data, anchored to a published manufacturer PCF, with every one of its 35 sources scored for
> quality — and its limitations written down before anyone had to ask.
>
> Code, data and the full methodology: [link]
>
> #LCA #Sustainability #EcoDesign #CircularEconomy #ESG #Python #RightToRepair

## Shorter version (single image — use `linkedin_hero.png`)

> Built an LCA model of a laptop. It told me three uncomfortable things:
>
> → 65% of a laptop's carbon is spent before you switch it on
> → Repairing the *mainboard* still beats buying a new laptop, by 47%
> → Replacing a working laptop for efficiency takes **67 years** to pay back
>
> The lever is not efficiency. It is **how long you keep it**.
>
> EcoTwin: 38 design levers, a repair-or-replace engine, 5,000-iteration Monte Carlo, and an
> optimiser that searches 46,656 designs exhaustively. Anchored to a published manufacturer PCF,
> 111 tests, every source scored for quality — and the limitations written down first.
>
> [link]
>
> #LCA #Sustainability #EcoDesign #CircularEconomy #Python

## Notes on posting

- **Lead with the finding, not the tech.** Nobody engages with "I built a Streamlit app". They
  engage with "repairing the mainboard beats buying a new laptop".
- **Slide 5 is the one that gets the comments** — the frontiers that did not exist. That is the
  slide that signals you are an analyst, not a dashboard-builder.
- Post the carousel, not a link-only post — LinkedIn suppresses external links. Put the repo link
  in the **first comment**.
- If a recruiter asks one question, it will be *"why isn't this ISO-compliant?"* — the answer is in
  `interview_talking_points.md` and it is a strength, not a weakness.
