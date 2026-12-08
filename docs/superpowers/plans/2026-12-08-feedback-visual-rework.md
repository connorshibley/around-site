# Feedback Visual Rework Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the Unit 4 pages answer Prof. Adams's feedback:
- Campaign: AIDA first, a tactic × AIDA map with paid and organic as separate rows, an IMC flow, and concept mockups.
- Product: branding-technique cards.
- Where to Buy: a channel-flow diagram and a rollout timeline.
- Shop: a consumer "Where your $45.99 goes" breakdown.

On every page, long text moves into "Why we decided this" expanders.

**Architecture:**
- Content that carries a decision (AIDA marks, branding cards) lives in small JS data modules with vitest tests.
- Presentation lives in small Astro components under `src/components/research/`, styled in `src/styles/research.css` with the existing `rs-*` conventions.
- The consumer breakdown is a pure function in `src/lib/pricing.js`, built on `channelRows`' inputs.

**Tech Stack:** Astro (static), vitest, plain CSS. No new dependencies.

**Spec:** `docs/superpowers/specs/2026-12-08-feedback-visual-rework-design.md`

## Global Constraints

- **No fake data.**
  - Mockups carry no invented likes, views, follower counts, reviews, quotes, press or prices.
  - Each mockup shows a visible "Concept example" label.
  - Every number shown comes from `pricing.json` (through `fill`, `money` or `channelRows`) or from an existing sourced page.
- **No lost proof.** Text moved into an expander keeps every link. The `<a href` count per changed page must not go down, except for intentional repeats removed and listed in the review report.
- **Accessibility.**
  - Every diagram has real text in HTML.
  - The AIDA map is a `<table>` with `<th scope>` headers, and ●/○ marks carry text ("Main role", "Supporting role") via `aria-label` or visually hidden text.
  - Nothing relies on colour alone.
  - No horizontal overflow at 375 px.
- Brand look: brick `#d9673f`, cream `#f4ede0`, dark canvas; Fraunces for headings and Montserrat for body. Use the existing CSS variables (`--sc-*`) rather than raw values where one exists.
- Concepts are named in Boone & Kurtz terms (the course textbook).
- Expanders: `<details class="rs-fold">` (closed by default) with `<summary>Why we decided this</summary>` and the body in `<div class="rs-fold__body">`. Keep one or two sentences visible per section.
- Don't touch `src/data/research.json`.
- **No commits, pushes or deploys until Connor approves the review screenshots (Task 6).** Local builds only.

## Review Focus

1. **Phone width (375 px).** The 5-column AIDA table, the flows and the mockup grid must wrap or stack, never scroll sideways. Each task checks this with `qa.mjs`, which reports overflow.
2. **Expanders closed by default.** If printed or read by a screen reader, the content must still be in the DOM. Use `<details>`, never JS-hidden content.
3. **Price overrides on the admin page.** The Shop breakdown is computed at build time from `pricing.json`, while the site's demo price overrides change shop prices in the browser. The breakdown must be captioned "at our standard price" so it never claims to match an overridden price.
4. **Rounding.** The breakdown's parts must sum exactly to $45.99, so "Ar0und keeps" is the remainder, not a separately rounded value. Pinned by a test in Task 5.
5. **Lost links when folding text.** Count `href=` in each page's `dist` HTML before and after (Tasks 2–5, final check in Task 6).

---

### Task 1: Shared components and styles

**Files:**
- Create: `src/components/research/Flow.astro`
- Create: `src/components/research/Cards.astro`
- Modify: `src/styles/research.css` (append the `rs-flow*`, `rs-cards*` and `rs-fold` closed-state rules)

**Interfaces:**
- Produces:
  - `<Flow caption: string, steps: Step[] />`
    - `Step = { title: string, note?: string, tags?: string[], branches?: Step[] }`.
    - It renders an `<ol class="rs-flow">` of steps joined by arrows. A step with `branches` renders its branches side by side after it.
    - On phones it stacks vertically with down arrows.
  - `<Cards items: Card[] />`
    - `Card = { term: string, what: string, why?: string, href?: string, tag?: string }`.
    - It renders a responsive grid. `term` is a small label, `what` is the heading, `why` is a "Why:" line linked to `href`, and `tag` is a chip.
    - It's used by Product (branding) and Campaign (AIDA strip).

- [ ] **Step 1:** Build both components plus CSS. Arrows are CSS (`::after`), not images. Tags are `<span class="rs-chip">`.
- [ ] **Step 2:** Run `npm run build`. Expected: "Complete!" with no errors. Nothing uses the components yet.

### Task 2: Campaign page

**Files:**
- Create: `src/data/campaign.js`
- Create: `src/components/research/AidaMap.astro`
- Create: `src/components/research/Mockups.astro`
- Modify: `src/pages/campaign.astro`
- Test: `tests/campaign.test.js`

**Interfaces:**
- Consumes: `Flow`, `Cards` (Task 1); `pricing.json`, `fill`, `drinks`.
- Produces from `src/data/campaign.js`:
  - `export const stages`: `['Attention', 'Interest', 'Desire', 'Action']`.
  - `export const aidaGoals`: `{ [stage]: string }`, one line each, taken from the existing AIDA list on the page.
  - `export const tactics`: an array of `{ name, mix, media, marks, basis }`:
    - `mix`: `'Advertising' | 'Personal selling' | 'Sales promotion' | 'Direct marketing' | 'Public relations' | 'Owned media'`;
    - `media`: `'Paid' | 'Organic' | 'Owned' | 'In person'`;
    - `marks`: `{ Attention, Interest, Desire, Action }`, each `'main' | 'support' | null`;
    - `basis`: `{ [stage]: 'page' | 'reading' }` for every non-null mark.

**Tactic rows** (the names are fixed; the marks are the implementer's to set from the existing Campaign text, with `basis: 'page'` where that text says it, else `'reading'`):

| Name | Mix element | Media |
|---|---|---|
| Paid social ads | Advertising | Paid |
| Organic pour-story posts (#SipTheWorld) | Advertising | Organic |
| Bartender recommendation | Personal selling | In person |
| 90-day bar trial + partner case discount | Sales promotion | In person |
| World Tour starter pack + free shipping | Sales promotion | Owned |
| Email + rewards club | Direct marketing | Owned |
| Partnership stories | Public relations | Organic |
| The website | Owned media | Owned |

- [ ] **Step 1: Write `tests/campaign.test.js`.**
  - `test('every stage has at least one main tactic')`: for each stage, `tactics.some((t) => t.marks[s] === 'main')`.
  - `test('paid and organic social are separate rows')`: find `media === 'Paid'` and `media === 'Organic'` with `mix === 'Advertising'`. Both exist, and their `marks` are not deep-equal.
  - `test('personal selling and sales promotion each reach Desire or Action')`: the spec says to tie AIDA to these two.
  - `test('every mark has a basis')`: for every non-null mark, `basis[stage]` is `'page'` or `'reading'`.
- [ ] **Step 2:** Run `npx vitest run tests/campaign.test.js`. Expected: FAIL, the module is not found.
- [ ] **Step 3:** Write `src/data/campaign.js` with the rows above.
- [ ] **Step 4:** Run the same command. Expected: PASS.
- [ ] **Step 5: Build `AidaMap.astro` and `Mockups.astro`.**
  - `AidaMap.astro` is a table: rows are tactics, columns are the four stages. The first cell shows `name` and chips for `mix` and `media`. Cells show ● or ○ with visually hidden "Main role" or "Supporting role". A legend sits under it, plus one line: "Paid ads buy reach (Attention); organic posts build trust and interest."
  - `Mockups.astro` is a grid of five `<figure>`s. Each has a "Concept example" badge and a caption naming its tactic and AIDA stage:
    - **Paid Instagram ad:** a phone frame with the `posters/{key}.jpg` image, the handle `@ar0und_na` and "Sponsored".
    - **Organic TikTok frame:** a phone frame with a can render and the caption "Our bartender pours the {drink} and tells where it's from. #SipTheWorld".
    - **In-bar table tent:** "A real cocktail from a real place. Zero proof." / "Ask your bartender for an Ar0und" / a QR placeholder labelled "QR: serving tips (planned)".
    - **Partner-bar trial card:** "90-day trial", plus from `fill`: `{{royalty}}` commission and `{{barDiscountPercent}}` off `{{barDiscountMinCases}}`+ cases, and the case price `{{barCase}}`.
    - **Starter-pack email:** a subject line, the `{{starter}}` price, "ships free", and the one-per-customer note.
- [ ] **Step 6: Restructure `campaign.astro`.** The order:
  1. Intro (one sentence).
  2. AIDA strip (`Cards` with 4 items: term = stage, what = goal).
  3. Tactic × AIDA map.
  4. IMC flow. Use `Flow`: Paid ads + organic posts → Bar visit: bartender pours it (trial) → Table tent or can QR → Website: starter pack, rewards → Rebuy online or in grocery. Each step's `tags` are the matching KPI names from the KPI table.
  5. Concept examples (the mockups plus the existing 3 posters, kept as Asset 1).
  6. Promotional mix and objectives text, in an expander.
  7. KPI table (stays visible), with the evaluation text in an expander.
  8. Strategic consideration.
- [ ] **Step 7:** Run `npm test && npm run build`. Expected: all tests pass and the build completes.
- [ ] **Step 8:** Count links: `grep -o 'href=' dist/campaign/index.html | wc -l` must be ≥ the pre-change count (record it before Step 6 from the current `dist`).

### Task 3: Product page, branding-technique cards

**Files:**
- Create: `src/data/branding.js`
- Modify: `src/pages/product.astro` (the "Product name, logo, packaging and brand identity" section)
- Test: `tests/branding.test.js`

**Interfaces:**
- Consumes: `Cards` (Task 1).
- Produces: `export const brandingCards: Card[]` (shape from Task 1).

The cards, with the term in Boone & Kurtz wording:
1. Brand name
2. Brand mark
3. Family brand
4. Packaging
5. Labeling
6. Slogan and hashtag
7. Brand colours and type (trade dress)

Each `why` must paraphrase existing site or research text, and its `href` points there. Look in `product.astro`, `/brand`, and the research slugs `social-media-strategy`, `target-customers-and-personas`, `marketing-decisions-and-measurement` and `ethics-and-social-responsibility`. If no existing text gives a reason, leave the card out and list it in the review report. Don't write a reason.

- [ ] **Step 1: Write `tests/branding.test.js`.**
  - `test('every card has a term, what, why and a link')`.
  - `test('terms are unique')`.
- [ ] **Step 2:** Run `npx vitest run tests/branding.test.js`. Expected: FAIL.
- [ ] **Step 3:** Write `src/data/branding.js`.
- [ ] **Step 4:** Run it again. Expected: PASS.
- [ ] **Step 5:** In `product.astro`, put the cards under the section heading. Keep the can figure visible and move the existing paragraphs into an expander. Apply the same visible-first, expander-after treatment to the page's other long sections.
- [ ] **Step 6:** Run `npm test && npm run build`, and check that the link count for `dist/product/index.html` is ≥ before.

### Task 4: Where to Buy, channel flow and rollout timeline

**Files:**
- Modify: `src/pages/where-to-buy.astro`

**Interfaces:**
- Consumes: `Flow` (Task 1); `pricing.channels[*].sharePercent`.

- [ ] **Step 1: Channel flow.** At the top of "Distribution channels and marketing intermediaries", add a `Flow` with these steps:
  - Co-packer (Ninth Planet, NY) → 3PL warehouse, then three branches:
    - **Bars and restaurants:** tags `Direct channel`, `Personal selling (push)`, `{bars.sharePercent}% of Year 1 cans`.
    - **Distributor → grocery stores:** tags `Indirect channel`, `Marketing intermediary`, `{grocery.sharePercent}%`.
    - **Online store → you:** tags `Direct to consumer`, `{online.sharePercent}%`.

  The existing paragraphs go into an expander.
- [ ] **Step 2: Rollout timeline.** Replace the `<ol>` in "Rollout phases" with a `Flow` of the three existing phases. Use the same words, with the title as the phase name and the note as its text.
- [ ] **Step 3:** Fold the long paragraphs in the remaining sections into expanders, keeping each section's first sentence visible.
- [ ] **Step 4:** Run `npm test && npm run build`, and check that the link count for `dist/where-to-buy/index.html` is ≥ before.

### Task 5: Shop "Where your $45.99 goes" + pricing tactic line

**Files:**
- Modify: `src/lib/pricing.js` (add `onlineOrderBreakdown`)
- Modify: `src/pages/shop.astro` (new section after the starter pack)
- Modify: `src/pages/research/pricing-strategy.astro` (one line in Pricing tactics)
- Test: `tests/pricing.test.js`

**Interfaces:**
- Consumes: `BarChart` (`src/components/research/BarChart.astro`: `{ caption, rows: {label, valueText, segments: [{value, tone, title}]}[], max }`), plus `money`.
- Produces: `onlineOrderBreakdown(pricing, skus = pricing.skus) → { totalCents, parts: { key, label, cents }[] }`.
  - Parts are in this order: `shipping`, `box`, `cardFee`, `rewards`, `making`, `keeps`.
  - `cardFee = Math.round(total × cardPercent/100 + cardFixedCents)`.
  - `rewards = Math.round(total × rewardsBack)`, the same `rewardsBack` as `channelRows`.
  - `making = unitCostCents × cans`.
  - `keeps = total − the sum of the other parts`.

- [ ] **Step 1: Add a test to `tests/pricing.test.js`:** `describe('onlineOrderBreakdown')`.
  - `it('splits the $45.99 12-pack exactly')`: `totalCents` is 4599, and the parts sum to 4599.
  - The parts' cents are `[1818, 116, 163, 230, 1128, 1144]`.
  - `it('Ar0und keeps 12 × the online contribution, within a cent')`: `Math.abs(keeps − 12 × online.contributionCents) ≤ 1`.
- [ ] **Step 2:** Run `npx vitest run tests/pricing.test.js`. Expected: FAIL, `onlineOrderBreakdown` is not a function.
- [ ] **Step 3:** Implement `onlineOrderBreakdown` in `src/lib/pricing.js`.
- [ ] **Step 4:** Run it again. Expected: PASS.
- [ ] **Step 5: Add the Shop section** `id="where-it-goes"`, headed "Where your $45.99 goes".
  - Use `BarChart` with one row per part, `max = totalCents`. "Ar0und keeps" gets `tone: 'accent'`; the others get `gray`.
  - Caption: "A 12-pack at our standard price, shipped free."
  - Note: "What Ar0und keeps pays toward marketing, the warehouse, insurance and the online store, before any profit."
  - Link to `research/pricing-strategy#a-online` for the sources.
  - `shop.astro` doesn't import `research.css`: import it, or add the chart styles to `inner.css`, whichever keeps the Shop page's look.
- [ ] **Step 6: Pricing tactic line.** In `pricing-strategy.astro` → Pricing tactics, add `<li><strong>Transparent pricing:</strong> shoppers can see <a href={`${base}/shop#where-it-goes`}>where their {money(skus['12pack'].cents)} 12-pack goes</a>.</li>`.
- [ ] **Step 7:** Run `npm test && npm run build`. Expected: all pass.

### Task 6: QA, review screenshots, and the review gate

- [ ] **Step 1:** Run `npm run build` and serve `dist` locally with the preview server. Add a `.claude/launch.json` entry running `npx astro preview` on port 4321 if none exists.
- [ ] **Step 2:** Run `node /private/tmp/claude-501/s/862199060658/scratchpad/qa.mjs http://localhost:4321 /around-site /campaign /product /where-to-buy /shop /research/pricing-strategy`. Expected: "ISSUES: none" (this includes no overflow at 375 px).
- [ ] **Step 3:** Screenshot each changed page at desktop and at 375 px in the built-in browser, then send them to Connor.
- [ ] **Step 4: Review report for Connor.**
  - Every AIDA mark with `basis: 'reading'`, as tactic → stage → mark.
  - Any branding card left out for lack of a sourced reason.
  - Any link-count drop, with the reason.
- [ ] **Step 5: Wait for Connor's OK.** After it:
  - Run `npm run deploy` and wait for the live page to show `where-it-goes`.
  - Commit with `git add -A -- . ':!docs/~$Pricing-Strategy-Workbook.xlsx'` and the usual author and co-author lines.
  - Run `git branch -f main HEAD`, then push main and home-page.
