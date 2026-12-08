// The Campaign page's AIDA layer. Each mark says which stage a tactic serves:
// 'main' (its job) or 'support'. basis says where the mark comes from:
// 'page' = the Campaign page's own AIDA and promotional-mix text says it;
// 'reading' = our reading of the tactic against the textbook definition
// (flagged to the team for review).
export const stages = ['Attention', 'Interest', 'Desire', 'Action'];

export const aidaGoals = {
  Attention: 'Get noticed: a post, or the can on a bar menu with its country name.',
  Interest: 'Tell the origin story and the taste: a real cocktail, zero proof.',
  Desire: 'A trusted bartender recommends it, and it looks worth sharing.',
  Action: 'Order it at the bar, then rebuy online or in grocery.',
};

const row = (name, mix, media, marks) => ({
  name,
  mix,
  media,
  marks: Object.fromEntries(stages.map((s) => [s, marks[s]?.[0] ?? null])),
  basis: Object.fromEntries(stages.filter((s) => marks[s]).map((s) => [s, marks[s][1]])),
});

export const tactics = [
  row('Paid social ads', 'Advertising', 'Paid', { Attention: ['main', 'page'], Interest: ['support', 'page'] }),
  row('Organic pour-story posts (#SipTheWorld)', 'Advertising', 'Organic', { Attention: ['support', 'page'], Interest: ['main', 'page'], Desire: ['support', 'page'] }),
  row('Bartender recommendation', 'Personal selling', 'In person', { Desire: ['main', 'page'], Action: ['main', 'page'] }),
  row('90-day bar trial + partner case discount', 'Sales promotion', 'In person', { Desire: ['support', 'reading'], Action: ['main', 'reading'] }),
  row('World Tour starter pack + free shipping', 'Sales promotion', 'Owned', { Action: ['main', 'page'] }),
  row('Email + rewards club', 'Direct marketing', 'Owned', { Interest: ['support', 'reading'], Action: ['main', 'page'] }),
  row('Partnership stories', 'Public relations', 'Earned', { Attention: ['support', 'reading'], Interest: ['main', 'reading'] }),
  row('The website', 'Direct marketing', 'Owned', { Attention: ['support', 'page'], Interest: ['main', 'page'], Action: ['support', 'page'] }),
];
