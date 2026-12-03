// Reading prices out of src/data/pricing.json. Pure functions, used both when
// the pages are built and in the browser (where demo prices from the admin
// page can override the defaults).

export function money(cents, { whole = false } = {}) {
  const text = '$' + (cents / 100).toFixed(2);
  return whole && cents % 100 === 0 ? text.slice(0, -3) : text;
}

// A SKU's price, optionally per can and/or with a percentage off.
export function priceCents(skus, sku, { per, off } = {}) {
  const s = skus[sku];
  let cents = s.cents;
  if (off) cents = Math.round(cents * (1 - off / 100));
  if (per === 'can') cents = Math.round(cents / s.cans);
  return cents;
}

export function withOverrides(skus, overrides) {
  const out = {};
  for (const [key, s] of Object.entries(skus)) out[key] = key in overrides ? { ...s, cents: overrides[key] } : s;
  return out;
}

// Demo prices come from the browser's storage, so they are untrusted: keep
// only whole-cent prices between 1 cent and $1,000 for SKUs that exist.
export function parseOverrides(text, skus) {
  let data;
  try {
    data = JSON.parse(text);
  } catch (e) {
    return {};
  }
  if (!data || typeof data !== 'object' || Array.isArray(data)) return {};
  const out = {};
  for (const [key, cents] of Object.entries(data)) {
    if (key in skus && Number.isInteger(cents) && cents >= 1 && cents <= 100000) out[key] = cents;
  }
  return out;
}

// One row per SKU for the back-end table: price per can, and what is left of
// it after the unit cost.
export function ladderRows(skus, unitCostCents) {
  return Object.entries(skus).map(([sku, s]) => {
    const perCanCents = Math.round(s.cents / s.cans);
    const contributionCents = perCanCents - unitCostCents;
    return {
      sku,
      name: s.name,
      channel: s.channel,
      cents: s.cents,
      perCanCents,
      contributionCents,
      marginPercent: Math.round((contributionCents / perCanCents) * 1000) / 10,
    };
  });
}

// Fill {{tokens}} in page text from the pricing data. {{4pack}} is a price,
// {{barCase/can}} a price per can, {{barCase-off}} the bulk-discounted price.
export function fill(text, pricing) {
  const p = pricing;
  const r = p.rewards;
  const values = {
    freeShipping: money(p.freeShippingFromCents, { whole: true }),
    unitCost: money(p.unitCostCents),
    targetMargin: `${p.targetMarginPercent}%`,
    marginDivisor: String(1 - p.targetMarginPercent / 100),
    marginPrice: money(Math.round(p.unitCostCents / (1 - p.targetMarginPercent / 100))),
    barDiscountPercent: `${p.barVolumeDiscount.percentOff}%`,
    barDiscountMinCases: String(p.barVolumeDiscount.minCases),
    menuLow: money(p.barMenuPrice.lowCents, { whole: true }),
    menuHigh: money(p.barMenuPrice.highCents, { whole: true }),
    menuExample: money(p.barMenuPrice.exampleCents, { whole: true }),
    pourCost: `${Math.round((priceCents(p.skus, 'barCase', { per: 'can' }) / p.barMenuPrice.exampleCents) * 100)}%`,
    pointsPerDollar: `${r.pointsPerDollar} ${r.pointsPerDollar === 1 ? 'point' : 'points'}`,
    welcomePoints: String(r.welcomePoints),
    rewardPoints: String(r.rewardPoints),
    rewardOff: money(r.rewardCents, { whole: true }),
    rewardsBack: `${Math.round((r.rewardCents / r.rewardPoints / (100 / r.pointsPerDollar)) * 100)}%`,
    royalty: `${p.bartenderRoyaltyPercent}%`,
  };
  return text.replace(/\{\{([\w]+)(\/can|-off)?\}\}/g, (whole, key, mod) => {
    if (key in p.skus) {
      if (mod === '/can') return money(priceCents(p.skus, key, { per: 'can' }));
      if (mod === '-off') return money(priceCents(p.skus, key, { off: p.barVolumeDiscount.percentOff }));
      return money(p.skus[key].cents);
    }
    return !mod && key in values ? values[key] : whole;
  });
}

// The pricing rules, as [rule, what it says] rows for the back-end page.
export function ruleRows(pricing, skus = pricing.skus) {
  const p = { ...pricing, skus };
  return [
    ['Free-shipping threshold', fill('Orders of {{freeShipping}} or more ship free. The 12-pack and the World Tour starter pack ship free at any order size.', p)],
    ['Trial pack', fill(`World Tour starter pack: {{starter}} for ${skus.starter.cans} cans, two of each drink. One per customer, ships free.`, p)],
    ['Bar volume discount', fill('{{barDiscountPercent}} off orders of {{barDiscountMinCases}} or more cases: {{barCase-off}} per case.', p)],
    ['Rewards', fill('{{pointsPerDollar}} per $1. {{rewardPoints}} points take {{rewardOff}} off, which is {{rewardsBack}} back. {{welcomePoints}} points for joining. One reward per order.', p)],
    ['Bartender royalty', fill('{{royalty}} of every can of their drink, in every channel, plus a recipe fee.', p)],
  ];
}
