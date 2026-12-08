import { describe, it, expect } from 'vitest';
import { brandingCards } from '../src/data/branding.js';

describe('branding-technique cards', () => {
  it('every card has a term, what, why and a link', () => {
    expect(brandingCards.length).toBeGreaterThanOrEqual(5);
    for (const c of brandingCards) {
      for (const k of ['term', 'what', 'why', 'href']) expect(c[k], `${c.term} ${k}`).toBeTruthy();
    }
  });
  it('terms are unique', () => {
    const terms = brandingCards.map((c) => c.term);
    expect(new Set(terms).size).toBe(terms.length);
  });
});

describe('planned features', () => {
  it('the packaging QR code is described as planned, not built', () => {
    expect(brandingCards.find((c) => c.term === 'Packaging').why).toMatch(/planned/i);
  });
});

describe('brand mark and spelling', () => {
  it('the brand mark reason comes from Our Brand', () => {
    expect(brandingCards.find((c) => c.term === 'Brand mark').href).toMatch(/our-brand$/);
  });
  it('uses US spelling', () => {
    for (const c of brandingCards) expect(c.term + c.what + c.why).not.toMatch(/colour/i);
  });
});
