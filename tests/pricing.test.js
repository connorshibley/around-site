import { describe, it, expect } from 'vitest';
import pricing from '../src/data/pricing.json';
import { money, priceCents, withOverrides, parseOverrides, ladderRows, fill, ruleRows, weeklyForecast, channelRows, onlineOrderBreakdown } from '../src/lib/pricing.js';

describe('money', () => {
  it('shows cents as dollars', () => {
    expect(money(1599)).toBe('$15.99');
  });
  it('drops the cents when asked and there are none', () => {
    expect(money(4000, { whole: true })).toBe('$40');
  });
  it('puts commas in large amounts', () => {
    expect(money(8850000, { whole: true })).toBe('$88,500');
    expect(money(123456)).toBe('$1,234.56');
  });
});

describe('priceCents', () => {
  const skus = pricing.skus;
  it('is the price of the pack', () => {
    expect(priceCents(skus, 'barCase')).toBe(3600);
  });
  it('can be per can', () => {
    expect(priceCents(skus, 'barCase', { per: 'can' })).toBe(300);
  });
  it('can take a discount', () => {
    expect(priceCents(skus, 'barCase', { off: 5 })).toBe(3420);
  });
});

describe('parseOverrides', () => {
  it('keeps whole-cent prices for known SKUs', () => {
    expect(parseOverrides('{"4pack":1799}', pricing.skus)).toEqual({ '4pack': 1799 });
  });
  it('drops unknown SKUs, non-numbers and silly prices', () => {
    expect(parseOverrides('{"atlantis":100,"8pack":"cheap","12pack":0,"starter":-5,"barCase":99999999,"grocerySingle":12.5}', pricing.skus)).toEqual({});
  });
  it('treats broken or missing storage as no changes', () => {
    expect(parseOverrides('{oops', pricing.skus)).toEqual({});
    expect(parseOverrides(null, pricing.skus)).toEqual({});
  });
});

describe('withOverrides', () => {
  it('changes only the prices given', () => {
    const out = withOverrides(pricing.skus, { '8pack': 2999 });
    expect(out['8pack'].cents).toBe(2999);
    expect(out['4pack'].cents).toBe(pricing.skus['4pack'].cents);
    expect(pricing.skus['8pack'].cents).toBe(3099); // the defaults are untouched
  });
});

describe('ladderRows', () => {
  it('works out price per can, contribution and margin against the unit cost', () => {
    const row = ladderRows(pricing.skus, 140).find((r) => r.sku === 'barCase');
    expect(row).toMatchObject({ perCanCents: 300, contributionCents: 160, marginPercent: 53.3 });
  });

  it('takes the margin from the exact per-can price, not the rounded one', () => {
    const row = ladderRows(pricing.skus, 134).find((r) => r.sku === 'starter');
    expect(row.marginPercent).toBe(63.4);
  });
});

describe('fill', () => {
  it('puts prices and rules into text', () => {
    expect(fill('A case is {{barCase}}, {{barCase/can}} a can. Free from {{freeShipping}}.', pricing)).toBe(
      'A case is $36.00, $3.00 a can. Free from $40.'
    );
  });
  it('leaves unknown tokens visible so they get noticed', () => {
    expect(fill('{{nope}}', pricing)).toBe('{{nope}}');
  });
});

describe('ruleRows', () => {
  it('fills every rule, and follows a demo price', () => {
    const rows = ruleRows(pricing, withOverrides(pricing.skus, { barCase: 4000 }));
    expect(rows.flat().join(' ')).not.toContain('{{');
    expect(rows.find(([rule]) => rule === 'Bar volume discount')[1]).toContain('$38.00 per case');
  });
});

import { channelRows, breakEven } from '../src/lib/pricing.js';

describe('online pack ladder', () => {
  it('costs less per can the more you buy, and never below the margin-method floor', () => {
    const perCan = ['4pack', '8pack', '12pack'].map((k) => pricing.skus[k].cents / pricing.skus[k].cans);
    const floor = pricing.unitCostCents / (1 - pricing.targetMarginPercent / 100);
    expect(perCan[1]).toBeLessThan(perCan[0]);
    expect(perCan[2]).toBeLessThan(perCan[1]);
    for (const c of perCan) expect(c).toBeGreaterThanOrEqual(floor);
  });
});

describe('the cost and break-even model', () => {
  it('unit cost is the sum of the variable costs', () => {
    expect(pricing.variableCosts.reduce((s, c) => s + c.cents, 0)).toBe(pricing.unitCostCents);
  });
  it('channel shares add up to 100%', () => {
    expect(Object.values(pricing.channels).reduce((s, c) => s + c.sharePercent, 0)).toBe(100);
  });
  it('works out contribution per can for each channel', () => {
    const rows = Object.fromEntries(channelRows(pricing).map((r) => [r.key, r]));
    // Bars: $3.00 a can, less 94¢ cost and a 3% commission.
    expect(Math.round(rows.bars.contributionCents)).toBe(197);
    // Online: a free-shipping $45.99 12-pack, less shipping, box, card fee and 5% rewards. No commission: it is paid on bar sales only.
    expect(Math.round(rows.online.channelCostsCents)).toBe(194);
    expect(Math.round(rows.online.contributionCents)).toBe(95);
    expect(rows.online.royaltyCents).toBe(0);
    // Grocery: the store keeps 28.21% of the $15.99 shelf price, then the distributor 13.5% of what the store pays.
    expect(Math.round(rows.grocery.revenueCents)).toBe(248);
    expect(Math.round(rows.grocery.contributionCents)).toBe(154);
    expect(rows.grocery.royaltyCents).toBe(0);
  });
  it('finds the break-even point, profit and margin of safety from the average the page prints', () => {
    const be = breakEven(pricing);
    expect(be.avgContributionCents).toBe(159);
    // $57,261 ÷ $1.59 = 36,013.2, so 36,014 cans; 76,200 × $1.59 − $57,261 = $63,897.
    expect(be.units).toBe(36014);
    expect(be.cases).toBe(3002);
    expect(Math.round(be.profitCents / 100)).toBe(63897);
    expect(Math.round(be.safetyPercent)).toBe(53);
  });
  it('online earns less per can than grocery (Where to Buy says so)', () => {
    const rows = Object.fromEntries(channelRows(pricing).map((r) => [r.key, r]));
    expect(rows.online.contributionCents).toBeLessThan(rows.grocery.contributionCents);
  });
});

describe('fixed costs', () => {
  it('the line items add up to the Year 1 fixed costs', () => {
    const items = pricing.projections.fixedCostItems;
    expect(items.reduce((s, i) => s + i.cents, 0)).toBe(pricing.projections.fixedCostsCents);
    expect(items.find((i) => i.item === 'Launch promotion').cents).toBe(pricing.projections.launchPromotionCents);
    const promo = items.find((i) => i.item === 'Launch promotion');
    expect(promo.parts.reduce((s, i) => s + i.cents, 0)).toBe(promo.cents);
  });
});

describe('weeklyForecast', () => {
  it('turns the Year 1 forecast into weekly targets per bar, online and per store', () => {
    // 76,200 cans: 47% over 25 bars, 26.5% as 12-packs, 26.5% over 15 stores, each over 52 weeks.
    expect(weeklyForecast(pricing)).toEqual({ perBarWeek: 28, ordersWeek: 32, perStoreWeek: 26 });
  });
});

import { breakEvenLines } from '../src/lib/pricing.js';

describe('breakEvenLines', () => {
  const l = breakEvenLines(pricing);
  const profitAt = (cans) => cans * (l.revenuePerCanCents - l.variablePerCanCents) - l.fixedCents;
  it('crosses at the break-even point the page prints', () => {
    expect(profitAt(l.units)).toBeGreaterThanOrEqual(0);
    expect(profitAt(l.units - 1)).toBeLessThan(0);
  });
  it('shows the forecast result the page prints ($63,897 profit)', () => {
    expect(Math.round(profitAt(l.forecast) / 100)).toBe(63897);
    expect(l.profitCents).toBe(profitAt(l.forecast));
  });
  it("earns each channel's paid-per-can, weighted by share (about $3.08)", () => {
    expect(Math.round(l.revenuePerCanCents)).toBe(308);
  });
});

describe('onlineOrderBreakdown', () => {
  const b = onlineOrderBreakdown(pricing);
  it('splits the $45.99 12-pack exactly', () => {
    expect(b.totalCents).toBe(4599);
    expect(b.parts.map((p) => p.key)).toEqual(['shipping', 'box', 'cardFee', 'rewards', 'making', 'keeps']);
    expect(b.parts.map((p) => p.cents)).toEqual([1818, 116, 163, 230, 1128, 1144]);
    expect(b.parts.reduce((s, p) => s + p.cents, 0)).toBe(4599);
  });
  it('names what the unit cost covers, since it leaves out the filling fee', () => {
    expect(b.parts.find((p) => p.key === 'making').label).toBe('Ingredients, cans, labels and freight');
    expect(b.parts.find((p) => p.key === 'rewards').label).toBe('Rewards points (5% back)');
  });
  it('Ar0und keeps 12 × the online contribution, within a cent', () => {
    const online = channelRows(pricing).find((c) => c.key === 'online');
    const keeps = b.parts.find((p) => p.key === 'keeps').cents;
    expect(Math.abs(keeps - 12 * online.contributionCents)).toBeLessThanOrEqual(1);
  });
});
