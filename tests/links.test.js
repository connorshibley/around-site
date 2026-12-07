import { describe, it, expect } from 'vitest';
import { at } from '../src/lib/links.js';

describe('at', () => {
  it('adds a text fragment to a plain link', () => {
    expect(at('/bars', '61.9%')).toBe('/bars#:~:text=61.9%25');
  });

  it('keeps an id so browsers without text fragments still land on the section', () => {
    expect(at('/bars#case-pricing', '$36.00')).toBe('/bars#case-pricing:~:text=%2436.00');
  });

  it('escapes the dash and comma, which are delimiters in the fragment syntax', () => {
    expect(at('/x', '1-3 times, $4,000')).toBe('/x#:~:text=1%2D3%20times%2C%20%244%2C000');
  });
});
