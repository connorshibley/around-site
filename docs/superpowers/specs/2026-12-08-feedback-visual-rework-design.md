# Design: act on Prof. Adams's presentation feedback (final submission)

## Intent and why
The professor's feedback on the Unit 4 presentation says the site is "stunning" but **extremely text heavy**. He wants:
- the strategy shown visually (distribution methods, the strategic decisions, how tactics were derived and how they connect to course concepts);
- **branding techniques with their rationale** on Product;
- **AIDA introduced first** and tied to personal selling and sales promotion;
- **paid vs organic** social kept distinct, with each tactic's AIDA stage;
- **tangible examples** of the promotional tactics, not text descriptions;
- the website shown as one IMC element that, with the others, drives traffic → trial → conversion.

He also floated an optional idea: extend the pricing transparency to consumers.

Connor chose to address every page in the feedback (the group agreed). He chose approach A: visuals on top, details in expanders.

## Goals
1. Each Unit 4 page (Product, Where to Buy, Pricing Strategy, Campaign) opens its key sections with a visual.
2. Long reasoning moves into "Why we decided this" expanders, so the page reads as visuals plus short captions.
3. Campaign:
   - AIDA comes first, as a strip.
   - A tactic × AIDA map, with paid and organic as separate rows.
   - An IMC flow diagram.
   - Four or five concept mockups of real tactics.
4. Product: branding-technique cards, each naming the textbook technique and our reason.
5. Where to Buy:
   - A channel-flow diagram (direct, indirect through the distributor, and DTC).
   - The rollout as a timeline.
   - Each choice labeled with its course concept.
6. Consumer price transparency: a "Where your $15.99 goes" breakdown for shoppers on the Shop page, linked from Pricing Strategy as a tactic.

## Non-goals
- No changes to the Unit 1–3 research pages (`src/data/research.json`).
- No changes to the group's Google Site.
- No new pricing numbers or model changes.
- The presentation script is not updated (this is for the website submission).
- No new third-party libraries.

## Anti-goals
These would make it a failure even if it works:
- **Fake data.** Mockups carry no invented likes, views, follower counts, reviews, quotes, press or prices. Each is labeled "Concept example". Every number shown comes from `pricing.json` or an existing sourced page.
- **Lost proof.** Never drop a source link or a claim's citation when moving text into an expander. Text is moved, not deleted (beyond trimming repeats).
- **Inaccessible visuals.** Every diagram needs real text: HTML or SVG with `<title>`/`<desc>`, or a caption. Nothing becomes colour-only. It must work on a 375 px phone.

## Constraints
- Astro static site, deployed to GitHub Pages with `npm run deploy`. Tests run in vitest.
- Reuse what exists:
  - the `research.css` classes (`rs-fold` expander, `rs-table`, `rs-chart`);
  - the `BarChart` component;
  - the `drinks` data, poster JPGs in `public/posters/` and can renders in `public/cans/`;
  - the `Wordmark` component, `money()`, `channelRows()` and `at()` link helpers.
- Brand look:
  - Colours: brick `#d9673f`, cream `#f4ede0`, dark canvas.
  - Type: Fraunces for headings, Montserrat for body.
- Each concept stated in Boone & Kurtz terms (the course textbook), as the pricing page does.

## Approaches considered
- **A. Visuals on top, details in expanders (picked).** Keeps every source and Bella's content, and fixes the "text heavy" note. It's more work than C, but it's the only option that answers the feedback on the pages themselves.
- **B. Slide-style rewrite.** The most visual, but it removes visible sources and Bella's writing.
- **C. One "at a glance" page.** The least work, but the text-heavy pages stay as they are.

## The design, page by page

### Campaign (`src/pages/campaign.astro`)
1. **AIDA strip right after the intro.** Four tiles: Attention → Interest → Desire → Action. Each tile shows the stage's one-line goal for Moderating Explorers and the main tactics that serve it, as icons or labels.
2. **Tactic × AIDA map.** A table or grid with tactics as rows and the four stages as columns, marked ● (main role) and ○ (supporting role). Rows, with their mix element:
   - Paid social ads (advertising, paid)
   - Organic TikTok/Instagram pour stories (organic social; earned/owned)
   - Bartender recommendation (personal selling)
   - 90-day bar trial and partner case discount (sales promotion, B2B)
   - World Tour starter pack and free shipping (sales promotion, consumer)
   - Email and rewards (direct marketing)
   - Partnership stories (PR)
   - The website (owned media)

   A one-line note explains the paid vs organic difference: paid buys reach (Attention); organic builds trust and interest.
3. **IMC flow ("how the pieces work together").** A left-to-right diagram: paid ads + organic posts → bar visit, where the bartender pours it (trial) → QR on table card or can → website (starter pack, rewards) → conversion → grocery rebuy. Each arrow is labeled with the KPI already listed in the KPI table.
4. **Tangible examples.** A grid of concept mockups built in HTML/CSS with the real posters and cans, each labeled "Concept example" and tagged with its tactic and AIDA stage:
   - Paid Instagram ad: the existing poster in a phone frame with a "Sponsored" label.
   - Organic TikTok pour-story frame: phone frame with a caption and #SipTheWorld, no counts.
   - In-bar table tent: "Ask your bartender for an Ar0und", the price for the drink left to the bar, and a QR placeholder.
   - Partner-bar trial offer card: 90-day trial, the 3% bartender commission and the case discount, all from `pricing.json`.
   - Starter-pack email: subject line plus the $21.99 starter pack and the free shipping from `pricing.json`.

   The existing posters section folds into this grid.
5. **Existing text** (the five mix elements in detail, objectives, measurement): kept and moved into expanders under the visuals. The KPI table stays visible.

### Product (`src/pages/product.astro`)
**Branding-technique cards.** Each card has the technique (textbook term), what Ar0und does, and why (a one-line rationale linked to its Unit 1–3 source):
- Brand name (Ar0und, the zero)
- Brand mark (the globe logo)
- Family brand with country variants (one brand, three country cans)
- Packaging design: the country map, tile band and skyline say "origin" on the shelf
- Labeling: country name, and partner bartender credit as in the existing guide
- Slogan and hashtag ("Sip the World", #SipTheWorld)
- Brand colours and type

The existing paragraphs go into the expander. Rationale text comes only from existing site content and research pages. If a card has no rationale anywhere in the existing content, it's flagged to Connor rather than invented.

### Where to Buy (`src/pages/where-to-buy.astro`)
1. **Channel-flow diagram (SVG/HTML):**
   - Ninth Planet co-packer → 3PL warehouse.
   - From the warehouse, three routes:
     - bars, direct (direct channel, personal selling, push strategy);
     - distributor → grocery stores (indirect channel, intermediaries);
     - online store → consumer (DTC).
   - Each branch is tagged with its share of Year 1 cans from `pricing.json` and with its course concept.
2. **Rollout timeline.** The existing rollout phases become a horizontal phase timeline.
3. The text moves into expanders.

### Pricing Strategy (`src/pages/research/pricing-strategy.astro`)
- In Pricing tactics, add a line "Transparent pricing: shoppers see where their $45.99 12-pack goes", linking to the Shop breakdown.
- No other changes: the professor praised this page.

### Shop (`src/pages/shop.astro`): consumer price breakdown
Connor chose to break down the **online 12-pack**, because that's what the Shop page sells and it's the order the pricing model already uses. The section is "Where your $45.99 goes", a stacked bar computed from `pricing.json` with `channelRows()`:

| Part | Amount | Calculation |
|---|---|---|
| Shipping (USPS) | $18.18 | |
| Box | $1.16 | |
| Card fee | $1.63 | |
| Your rewards | $2.30 | 5% back |
| Making the 12 cans | $11.28 | 12 × $0.94: ingredients, can, lid, label, carrier, freight |
| Ar0und keeps | $11.44 | |
| **Total** | **$45.99** | |

The caption says Ar0und's $11.44 "pays toward marketing, the warehouse, insurance and the online store, before any profit". There is no bartender commission online.

It reuses `BarChart` or a small component, and gets a test that the parts sum to $45.99 and match `channelRows` (the 95¢ contribution × 12 = $11.44).

## Review gate (Connor's choice)
- Build everything locally. Show Connor desktop and phone screenshots of every changed page.
- In the tactic × AIDA map, mark which cells come from existing page text and which are my reading. Flag the latter for him to confirm.
- Deploy only after Connor says OK. Then commit and push.
- The AIDA marks are based on the existing Campaign text where it covers a tactic. The other cells use Boone & Kurtz definitions and are flagged.

## Left to the builder
- Exact visual styling and layout within the brand look; the choice of SVG or HTML per diagram.
- Whether the AIDA map is a table or a CSS grid (it must read as a table to screen readers).
- Which existing paragraphs go into expanders and which stay visible (rule: keep one or two sentences visible per section).
- Icons: none, or simple inline SVG. No icon library.

## Build order
1. Campaign (most of the feedback).
2. Product.
3. Where to Buy.
4. Shop breakdown, plus the Pricing tactic line.
5. QA, screenshots, and Connor's review.
6. Deploy, commit, push.

Once approved, this design is saved as `docs/superpowers/specs/2026-12-08-feedback-visual-rework-design.md`.

## Verification
- `npm test`, plus new tests for the consumer breakdown sum and the AIDA map data.
- Build, then QA (`qa.mjs`): links and anchors, no overflow at 375 px.
- Screenshot each changed page, desktop and phone, in the built-in browser.
- Check that no source link was lost: count links per page before and after.
