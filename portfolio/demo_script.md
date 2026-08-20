# Demo script — EcoTwin LCA

For a live walkthrough (screen share, 5–7 minutes). Do **not** tour the app page by page — that is
boring and it hides the point. Tell the story, and let the app answer.

---

## Before you start
```bash
streamlit run app.py
```
Have it already running. Reset the design to baseline. Close every other tab.

---

## 0:00 — The hook (30 s, on the Home page)

> "This is a life-cycle model of a laptop. Before I show you anything, one number."

Point at **Manufacturing share: 65%**.

> "Two-thirds of a laptop's carbon is spent *before you switch it on*. That inverts the usual advice.
> The lever isn't efficiency — it's how long you keep it. Everything else in this tool follows from
> that."

## 0:30 — Why the model is built the way it is (60 s, Hotspots)

Go to **Hotspots**. Scroll to the component table with the *kg CO₂e per kg of mass* column.

> "The mainboard weighs 75 grams. The aluminium chassis weighs 330. And the mainboard carries more
> carbon.
>
> That's why I didn't build this as mass × material factor, which is what most quick LCAs do — it
> would have underestimated the semiconductors by an order of magnitude. Instead the electronics are
> anchored to a published manufacturer PCF that discloses the split *by component*. That document is
> the reason this project was possible."

## 1:30 — The twin (60 s, Design studio)

Go to **Design studio**. Don't tour the tabs. Make **one** change:

- Use phase → **Service life: 5 → 10 years**
- Click **Apply**

> "One lever. Watch what happens everywhere else."

Point at the sidebar: impact per service year drops ~30%.

> "And note the metric. The *total* footprint went **up** — you're running it for longer, you replace
> a battery. But per delivered year it collapses. Two laptops kept for different lengths of time
> don't deliver the same service, so totals aren't comparable. That's the functional unit doing
> work."

## 2:30 — The decision engine (90 s, Repair or replace) ← *the centrepiece*

Go to **Repair or replace**. Select **Mainboard**.

> "Something breaks. What should you do? This is the case where repair should be *least* obvious —
> the mainboard is the single biggest component in the machine.
>
> And I've stacked the deck against repair. Look at these two sliders: the new laptop is *more
> efficient*, and repairing only avoids 80% of a new laptop's production, not 100% — because of
> rebound effects. Both paths are compared over the same horizon, so they deliver the same function."

Point at the verdict: **REPAIR, by 47%.**

> "Repair still wins. And the break-even says the repaired laptop would have to run **36 more years**
> before a more efficient replacement caught up."

Now drag **"the new laptop is this much more efficient"** to 60%.

> "Even here. And if I collapse the avoided-replacement credit as well, it *does* flip to REPLACE —
> there's a test for that. If it couldn't flip, the conclusion would be an artefact of my code, not a
> finding."

## 4:00 — Uncertainty (45 s)

Go to **Uncertainty**.

> "A single number is a claim the model can't support. Five thousand iterations: 136 ± 14 kg.
>
> But the useful output is *what the uncertainty is about*." Point at the contributors chart.
> "Annual electricity and service life. Our uncertainty about a laptop's footprint is mostly
> uncertainty about **how it's used** — not about its bill of materials. Which tells you where better
> data would actually pay off."

## 4:45 — The optimiser (45 s)

Go to **Optimiser**.

> "46,656 designs, enumerated exhaustively — not a black box. And these top-5 recommendations are
> *measured*: each lever moved alone, everything else held at baseline. They're not a list I wrote."

Point at the list.

> "Notice what's *missing*: exotic materials. The levers that move the number are energy, lifespan,
> and how cleanly it's built."

## 5:30 — The honest slide (60 s, Trade-offs) ← *finish here*

Go to **Trade-offs**, scroll to *"The frontiers that do not exist"*.

> "Last thing, and it's the part I'd want you to judge me on.
>
> I set out to plot six Pareto frontiers. Four of them turned out not to exist. A lighter chassis,
> more recycled content, more repairability — they all just *reduce* carbon. There's nothing to trade
> away.
>
> I could have drawn a scatter and put a line through it and called it a frontier. It would have
> looked more impressive and it would have been false.
>
> Reported honestly it's a stronger finding: **the eco-design moves that cost nothing should simply
> be taken. The only real sacrifices are service life and specification.**"

Stop talking.

---

## If they push (have these ready)

- **"Is this ISO-compliant?"** → No, and here's why that answer matters. (See interview pack.)
- **"How do you know it's right?"** → `python scripts/validate_model.py` — run it live. 32 pass,
  3 warnings, 0 fail. Then tell them it **failed** on its first run and caught a real gap.
- **"What's the weakest part?"** → The fabrication uplift. It's a calibration, not a measurement, so
  the baseline agrees with the anchor by construction. It's assumption A-09 and it's written down.

## Timing discipline

| Section | Cumulative |
|---|---|
| Hook | 0:30 |
| Why the model is built this way | 1:30 |
| The twin | 2:30 |
| Repair or replace | 4:00 |
| Uncertainty | 4:45 |
| Optimiser | 5:30 |
| The honest slide | 6:30 |

If you are running short, cut the optimiser. **Never cut the last section.**
