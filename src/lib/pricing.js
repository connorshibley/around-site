// Reading prices out of src/data/pricing.json. Pure functions, used both when
// the pages are built and in the browser (where demo prices from the admin
// page can override the defaults).

export function money(cents, { whole = false } = {}) {
  const digits = whole && cents % 100 === 0 ? 0 : 2;
  return '$' + (cents / 100).toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits });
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
      // Exact per-can price, so the margin matches the pricing page.
      marginPercent: Math.round((1 - (unitCostCents * s.cans) / s.cents) * 1000) / 10,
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
    ['Bartender commission', fill('{{royalty}} of every can of their drink sold in bars.', p)],
  ];
}

// Contribution per can for each sales channel, with each cost kept separate so
// the page can show its working. Commission is the bartender's share of what
// Ar0und is paid, on bar sales only; online orders also carry shipping, box, card fee and rewards.
export function channelRows(pricing, skus = pricing.skus) {
  const royalty = pricing.bartenderRoyaltyPercent / 100;
  const rewardsBack = pricing.rewards.rewardCents / pricing.rewards.rewardPoints / (100 / pricing.rewards.pointsPerDollar);
  return Object.entries(pricing.channels).map(([key, c]) => {
    const sku = skus[c.sku];
    const shelfCents = sku.cents;
    // The store's margin comes off the shelf price, then the distributor's off what the store pays.
    const keep = (1 - (c.retailerMarginPercent || 0) / 100) * (1 - (c.distributorMarginPercent || 0) / 100);
    const revenueCents = (shelfCents * keep) / sku.cans;
    let channelCostsCents = 0;
    if (key === 'online') {
      const perOrder = c.shippingCents + c.boxCents + (shelfCents * c.cardPercent) / 100 + c.cardFixedCents;
      channelCostsCents = perOrder / sku.cans + revenueCents * rewardsBack;
    }
    const royaltyCents = key === 'bars' ? revenueCents * royalty : 0;
    return {
      key,
      name: c.name,
      sharePercent: c.sharePercent,
      sku: c.sku,
      revenueCents,
      unitCostCents: pricing.unitCostCents,
      channelCostsCents,
      royaltyCents,
      contributionCents: revenueCents - pricing.unitCostCents - channelCostsCents - royaltyCents,
    };
  });
}

// Where a shopper's online order goes, in whole cents; "Ar0und keeps" takes the rounding remainder.
export function onlineOrderBreakdown(pricing, skus = pricing.skus) {
  const c = pricing.channels.online;
  const sku = skus[c.sku];
  const total = sku.cents;
  const rewardsBack = pricing.rewards.rewardCents / pricing.rewards.rewardPoints / (100 / pricing.rewards.pointsPerDollar);
  const parts = [
    { key: 'shipping', label: 'Shipping', cents: c.shippingCents },
    { key: 'box', label: 'The box', cents: c.boxCents },
    { key: 'cardFee', label: 'Card fee', cents: Math.round((total * c.cardPercent) / 100 + c.cardFixedCents) },
    { key: 'rewards', label: 'Rewards points (5% back)', cents: Math.round(total * rewardsBack) },
    { key: 'making', label: 'Ingredients, cans, labels and freight', cents: pricing.unitCostCents * sku.cans },
  ];
  parts.push({ key: 'keeps', label: 'Ar0und keeps', cents: total - parts.reduce((s, x) => s + x.cents, 0) });
  return { totalCents: total, parts };
}

// Break-even (Ch. 13): fixed costs divided by the average contribution per can,
// weighted by each channel's share of Year 1 cans.
export function breakEven(pricing, skus = pricing.skus) {
  const { fixedCostsCents, year1Cans } = pricing.projections;
  // Rounded to the cent the page prints, so its formulas check out on a calculator.
  const avgContributionCents = Math.round(channelRows(pricing, skus).reduce((s, r) => s + (r.sharePercent / 100) * r.contributionCents, 0));
  const units = Math.ceil(fixedCostsCents / avgContributionCents);
  return {
    avgContributionCents,
    units,
    cases: Math.ceil(units / 12),
    profitCents: year1Cans * avgContributionCents - fixedCostsCents,
    safetyPercent: ((year1Cans - units) / year1Cans) * 100,
  };
}

// The Year 1 forecast as weekly numbers per channel: a reality check on pricing, and the Campaign's KPI targets.
export function weeklyForecast(pricing, skus = pricing.skus) {
  const { year1Cans, forecast } = pricing.projections;
  const cans = (key) => (year1Cans * pricing.channels[key].sharePercent) / 100 / 52;
  return {
    perBarWeek: Math.round(cans('bars') / forecast.exampleBars),
    ordersWeek: Math.round(cans('online') / skus[pricing.channels.online.sku].cans),
    perStoreWeek: Math.round(cans('grocery') / forecast.exampleStores),
  };
}

// The break-even chart's two lines: revenue per can is each channel's paid-per-can
// weighted by its share; the variable cost per can is set so each can adds the
// average contribution the page prints, so the lines cross at its break-even point.
export function breakEvenLines(pricing, skus = pricing.skus) {
  const be = breakEven(pricing, skus);
  const revenuePerCanCents = channelRows(pricing, skus).reduce((s, r) => s + (r.sharePercent / 100) * r.revenueCents, 0);
  return {
    revenuePerCanCents,
    variablePerCanCents: revenuePerCanCents - be.avgContributionCents,
    fixedCents: pricing.projections.fixedCostsCents,
    units: be.units,
    forecast: pricing.projections.year1Cans,
    profitCents: be.profitCents,
  };
}
