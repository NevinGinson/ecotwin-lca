# Interview talking points — EcoTwin LCA

Keep this off the public repo. It is your prep, not a deliverable.

---

## The 30-second version

> "EcoTwin is an interactive life-cycle model of a modular laptop. You change the design — the
> chassis, the grid it's made on, the freight, how long you keep it, whether you repair it — and
> the whole cradle-to-grave footprint recalculates. On top of that there's a repair-or-replace
> decision engine, a Monte Carlo for uncertainty, and an optimiser that searches about 47,000
> designs exhaustively.
>
> The headline finding is that a laptop's carbon is *made, not used* — about two-thirds of it is
> spent before you switch the thing on. Which means the big lever isn't efficiency, it's how long
> you keep it."

## The two-minute version

> "The question I set out to answer wasn't *how much carbon is in a laptop* — plenty of PCFs tell
> you that. It was *what should I actually do about it*. That's a different kind of model.
>
> The core modelling decision was how to handle electronics. Most quick LCAs do mass × material
> factor, and for a laptop that's badly wrong — the mainboard weighs 75 grams, about 5% of the
> device, and carries roughly 27% of the manufacturing impact, because semiconductor fabrication is
> so energy-intensive per gram. So I anchored the model to a published manufacturer PCF that
> discloses the manufacturing split *by component* — that's rare, most publish only a headline
> number — and then made it parametric around that anchor. The chassis and plastics are still
> bottom-up from material factors, so recycled content and mass levers still mean something.
>
> Then I built the decision layers on top: 20 scenarios, a repair-vs-replace engine, a lifetime
> engine, Monte Carlo, and an eco-design optimiser.
>
> The findings were mostly uncomfortable. Repair wins in every failure mode, including the
> mainboard. Replacing a working laptop *for efficiency alone* never pays back — the break-even is
> 67 years. And recycling turns out to be a small lever compared with just keeping the thing longer.
>
> And the finding I'm proudest of is a negative one: four of the six Pareto trade-offs I set out to
> plot don't actually exist. Lighter, more recycled, more repairable — those all just reduce carbon.
> There's nothing to trade. I could have drawn a scatter and called a line through it a frontier;
> instead I reported that they're aligned, which is a stronger result: the free wins should just be
> taken, and the only real sacrifices are service life and specification."

---

## The questions you will actually get

### "What's the functional unit, and why does it matter?"

> "The provision of **one functional laptop for N years of service** — default five, adjustable two
> to ten. Not 'one laptop'.
>
> It matters enormously here. A laptop kept three years and one kept ten don't deliver the same
> service, so their *totals* aren't comparable. If you rank on total carbon, the shortest life wins —
> which is exactly backwards. Only impact **per delivered service year** compares like with like, and
> every chart in the app says which one it's showing.
>
> In fact the sensitivity analysis makes that concrete: rank the levers on total carbon and the
> use-phase grid comes top; rank them on impact per service year and *service life* comes top. Pick
> the wrong metric and you send a design team after the wrong lever."

### "Walk me through the system boundary."

> "Cradle-to-grave: raw materials, component manufacturing, assembly, packaging, distribution, the
> use phase, repair and component replacement, refurbishment and second life, then collection,
> recycling, incineration and landfill.
>
> The interesting part is the double-counting controls. A component is either *anchored* — its
> impact comes from the published PCF split — or *material-driven* — mass × material factor. Never
> both, or you'd charge for the same aluminium twice. A replaced component charges new production
> once, in the repair stage. Recycling burdens and credits net in one place. And second-life years
> are added to *delivered service*, not to impact.
>
> Excluded: retail, peripherals, and the data-centre load of the software it runs — that's real, but
> it's a property of the service, not the device."

### "How did you handle allocation and end-of-life credits?"

> "End-of-life uses a **substitution** approach by default — recycled aluminium displaces primary
> aluminium — which matches the anchor study. But the method choice moves the answer more than any
> recycling *rate* assumption inside it, so I made it a switch: you can turn the credit off and get
> a conservative cut-off result, and the end-of-life stage flips from a credit to a burden.
>
> The one I'm most careful about is the **avoided-replacement credit** in repair-vs-replace. Keeping
> a laptop doesn't perfectly prevent another one being built — there are rebound and market effects.
> So the default is 0.8, not 1.0, and it's exposed as a slider. Critically, that credit is **never
> in the baseline footprint** — it appears only in the decision engine where it's explicit. Baking an
> optimistic avoided credit into a headline number is a classic way to flatter a result."

### "Why is repair the answer? Isn't that just what you wanted to find?"

> "That's the right challenge, and it's why I built the model to argue *against* repair as hard as
> the evidence allows.
>
> The replacement path gets every advantage: the new laptop is more efficient (a slider — you can
> push it to 60%), and repairing only avoids 80% of a new laptop's production, not 100%. Both paths
> are compared over the *same* service horizon, so they deliver the same function.
>
> Repair still wins in all five failure modes. And there's a test that asserts the model *will*
> recommend REPLACE when the numbers justify it — with a tiny avoided credit and a 90% efficiency
> gain it flips. If it couldn't flip, the conclusion would be an artefact of the code, not a finding."

### "How do you know the model isn't just wrong?"

> "I don't fully — but I built a validation harness separate from the unit tests, because they
> answer different questions. The tests ask *does the code do what the code intends*, and they'll
> happily pass on a model that's internally consistent and physically wrong.
>
> The harness asks *is the model defensible*: does every lever move the result the way physics
> demands, does every parameter cite a source that exists, does the point estimate sit inside the
> Monte Carlo interval, is it reproducible.
>
> The strongest check is the anchor reconciliation. My baseline is a *different* laptop from the
> anchor — five-year life, business electricity, bigger SSD. So the harness reconfigures EcoTwin to
> the anchor's *own* spec and asks whether it lands back on the published 104 kg. It gets 97.5,
> which is minus 6%.
>
> And the harness **failed on its first run** — five of the 38 levers had no tooltip, so a user would
> have seen a slider with no explanation and no source behind it. 109 passing tests didn't catch it,
> because the code was doing exactly what I told it to. That's the whole argument for writing a
> validator that isn't just more unit tests."

### "Explain the uncertainty analysis."

> "Monte Carlo, 5,000 iterations, triangular distributions, fixed seed so it's reproducible.
>
> Triangular specifically — because for most of these parameters I have a defensible minimum, a best
> estimate and a maximum, and *nothing more*. Assuming a normal or lognormal would imply precision
> the data doesn't support.
>
> Result is 136 ± 14 kg, 90% interval 114 to 162. But the more useful output is *what the uncertainty
> is about*: the top two contributors are annual electricity and service life. Which means our
> uncertainty about a laptop's footprint is mostly uncertainty about **how it gets used**, not about
> its bill of materials. That has a real implication — the effort usually spent chasing a more
> precise emission factor would be better spent measuring the use phase.
>
> And for comparing two designs I use **common random numbers** — the same sampled uncertainty
> applied to both — so the comparison isolates the design difference instead of noise. The best
> eco-design beats the baseline in 100% of paired iterations, so that conclusion is robust."

### "Why exhaustive search and not an optimiser like a GA?"

> "Because the design space is discrete and small enough. Most levers are categorical — chassis
> material, grid, freight mode — and evaluating one design is cheap. So enumerating all 46,656 is
> *exact*, reproducible and auditable. A genetic algorithm would give me an approximate answer and a
> black box, for no benefit.
>
> The honest limitation is that it's exact *within the grid* — a value between two grid points isn't
> explored."

### "Talk me through your data quality method."

> "Six-criterion pedigree matrix — reliability, geographical, technological, temporal, method
> consistency, completeness — scored 1 to 5, averaged, banded High/Medium/Low.
>
> The result is 28 High, 4 Medium, 3 Low — and the three Low entries are exactly the three declared
> assumptions. That's the scoring doing its job: the things I *guessed* score worst, and the things I
> *read out of a published PCF* score best.
>
> The important part is that the score **changes behaviour**, rather than decorating. It's attached
> to every lever in the app. It triggers a warning if you pick a plastic chassis, because that
> decision leans on an order-of-magnitude plastic factor. And it flows into the optimiser's
> recommendations — a recommendation that depends on a weak assumption says so, on the same line as
> the number."

### "Why isn't this ISO 14040-compliant?"  ← *the question that separates candidates*

> "Because it isn't, and saying it were would be the single fastest way to destroy the credibility of
> everything else in the project.
>
> ISO 14044 compliance requires a critical review by an independent practitioner, and it requires an
> inventory built on data of a quality I don't have — parts of mine are declared assumptions.
>
> So I describe it precisely: *a streamlined comparative LCA and eco-design decision-support model
> based on publicly available data*. It follows the ISO **framework** — goal and scope, inventory,
> impact assessment, interpretation — without claiming ISO **compliance**. It's on the front page of
> the app in a red box.
>
> In practice that distinction is exactly what you want a junior analyst to understand, because the
> expensive mistake in this field is a company putting a number on a datasheet that its data can't
> support."

### "What would you do next?"

> "Four things, in order of how much they'd change the answer:
>
> 1. **Measure the use phase.** The Monte Carlo says that's where the uncertainty is. Everything else
>    is second-order.
> 2. **Retire the fabrication uplift.** It's calibrated, not measured, and it's the biggest
>    simplification in the model — it means the baseline agrees with the anchor by construction.
> 3. **Add impact categories from a consistent method**, not stitched together. Right now a plastic
>    chassis looks good partly because the model can't see what else it costs.
> 4. **Get it critically reviewed.**"

---

## Things to say, and things not to say

**Say:**
- "The model told me X" — not "I found X". Let the engine own the finding.
- "That's an assumption, and here's its range."
- "I built the strongest case *against* my conclusion and it still held."
- "The validator failed on its first run, and it was right."

**Don't say:**
- "It's ISO-compliant." It isn't.
- "It's accurate to within X%." You don't know that.
- "It's a full LCA." It's a streamlined comparative model.
- Anything that implies the numbers are yours. They belong to the manufacturers who published them.

## Numbers to have cold

| | |
|---|---|
| Baseline | 125.5 kg CO₂e over 5 yr · 25.1 kg/service-year |
| Manufacturing share | 65% (76% at the ENERGY STAR use figure) |
| Anchor | Dell Pro 14 Plus PB14250, Sept 2025 — 104 kg CO₂e |
| Anchor reconciliation | 97.5 vs 104 kg → −6.3% |
| Mainboard | 75 g, ~27% of manufacturing impact |
| Repair vs replace (mainboard) | repair wins by 47%; break-even 36 yr |
| Replace-for-efficiency payback | 67 years at a 15% gain |
| Scenario spread | 12× between best and worst realistic |
| Optimiser | 46,656 designs → −81% per service year |
| Monte Carlo | 136 ± 14 kg, 90% CI [114 – 162] |
| Tests | 111 · validation 32 pass / 3 warn / 0 fail |
| Sources | 35 · 28 High, 4 Medium, 3 Low quality |
