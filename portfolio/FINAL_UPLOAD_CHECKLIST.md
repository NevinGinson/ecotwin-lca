# Final upload checklist

Everything below is done except the four things only you can do. Those are marked **ACTION**.

---

## 1. Create the GitHub repository — **ACTION**

```bash
cd ecotwin-lca
git init
git add .
git commit -m "EcoTwin LCA: interactive life-cycle twin of a modular laptop"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/ecotwin-lca.git
git push -u origin main
```

Repo settings:
- **Description:** *An interactive life-cycle twin of a modular laptop — redesign, repair-or-replace, Monte Carlo and eco-design optimiser.*
- **Topics:** `lca` `sustainability` `life-cycle-assessment` `eco-design` `circular-economy` `streamlit` `python` `carbon-footprint`
- The banner (`assets/github_banner.png`) is already referenced at the top of the README.

## 2. Check it renders — **ACTION**

Open the repo page and confirm:
- [ ] the banner image loads
- [ ] the three inline screenshots load (`assets/app_home.png`, `app_repair_replace.png`, `app_optimiser.png`)
- [ ] `assets/laptop_exploded_view.png` and `assets/system_boundary.png` load
- [ ] the README's five findings read correctly

## 3. Post on LinkedIn — **ACTION**

- Use the **carousel** post from `portfolio/linkedin_text.md`
- Attach the five slides from `/linkedin`, **in order** (01 → 05)
- Put the repo link in the **first comment**, not the post body (LinkedIn suppresses link posts)
- Lead with the finding, not the tech stack

## 4. Update the CV — **ACTION**

Paste the German bullet from `portfolio/cv_bullets.md` into the **Projekte** section of your
Lebenslauf, above the carbon-database project.

---

## Already done — do not redo

- [x] **111 tests passing** (90 model, 19 app, 2 validation)
- [x] **Validation harness**: 32 passed, 3 warnings, 0 failed
- [x] **13-page Streamlit app**, every page executed and screenshotted
- [x] **README** with screenshots, findings, limitations, install steps
- [x] **7 docs**: methodology, assumptions, validation, limitations, data sources, data-quality
      method, how-to-run
- [x] **Assets**: GitHub banner, system boundary, exploded view, 13 app screenshots
- [x] **LinkedIn**: hero (1200×628) + 5 carousel slides (1080×1350)
- [x] **Portfolio**: CV bullets, LinkedIn text, interview pack, demo script
- [x] `requirements.txt` pinned (`pandas<3` — its arrow backend crashes Streamlit)
- [x] MIT licence, `.gitignore`

## Before you push — one honesty check

Read the front of the README and the red box on the app's Methodology page. Both say the same
thing:

> a streamlined comparative LCA and eco-design decision-support model based on publicly available
> data — **not** a certified ISO 14040/44 study

Keep that sentence exactly as it is. It is the reason the rest of the project is credible, and it is
the first thing a real LCA practitioner will look for.

## Do not put on the public repo

- `portfolio/interview_talking_points.md` — that is your prep, not a deliverable.
  (Either delete it before pushing, or add `portfolio/interview_talking_points.md` to `.gitignore`.)
