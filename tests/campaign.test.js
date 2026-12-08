import { describe, it, expect } from 'vitest';
import { stages, aidaGoals, tactics } from '../src/data/campaign.js';

describe('the tactic × AIDA map', () => {
  it('every stage has at least one main tactic', () => {
    for (const s of stages) expect(tactics.some((t) => t.marks[s] === 'main'), s).toBe(true);
  });
  it('paid and organic social are separate rows', () => {
    const paid = tactics.find((t) => t.mix === 'Advertising' && t.media === 'Paid');
    const organic = tactics.find((t) => t.mix === 'Advertising' && t.media === 'Organic');
    expect(paid).toBeTruthy();
    expect(organic).toBeTruthy();
    expect(paid.marks).not.toEqual(organic.marks);
  });
  it('personal selling and sales promotion each reach Desire or Action', () => {
    for (const mix of ['Personal selling', 'Sales promotion']) {
      const rows = tactics.filter((t) => t.mix === mix);
      expect(rows.length, mix).toBeGreaterThan(0);
      for (const t of rows) expect(t.marks.Desire || t.marks.Action, t.name).toBeTruthy();
    }
  });
  it('every mark has a basis', () => {
    for (const t of tactics) for (const s of stages) {
      if (t.marks[s]) expect(['page', 'reading'], `${t.name} / ${s}`).toContain(t.basis[s]);
      else expect(t.basis[s], `${t.name} / ${s}`).toBeUndefined();
    }
  });
  it('every stage has a goal', () => {
    for (const s of stages) expect(aidaGoals[s]).toBeTruthy();
  });
});

describe('media labels', () => {
  it('PR stories are earned media, not organic posts', () => {
    expect(tactics.find((t) => t.name === 'Partnership stories').media).toBe('Earned');
  });
});

describe('promotion mix', () => {
  it('every row names one of the five promotion-mix elements', () => {
    const mix = ['Advertising', 'Personal selling', 'Sales promotion', 'Direct marketing', 'Public relations'];
    for (const t of tactics) expect(mix).toContain(t.mix);
  });
});
