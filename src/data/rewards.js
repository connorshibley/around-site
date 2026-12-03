// The rewards club rules (points per dollar, what a reward costs and takes
// off, points for joining). The numbers live in pricing.json with every other
// price rule.
// The passport stamps (one per country tried) were drafted by Claude at
// Connor's request.
import pricing from './pricing.json';

export const rules = pricing.rewards;
