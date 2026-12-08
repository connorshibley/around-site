// Product page: the branding techniques Ar0und uses (Boone & Kurtz terms),
// what we do, and why. Every "why" restates our own Unit 1–3 research;
// href is the research page (or site page) that says it.
const base = import.meta.env.BASE_URL.replace(/\/$/, '');
const r = (slug) => `${base}/research/${slug}`;

export const brandingCards = [
  { term: 'Brand name', what: 'Ar0und, with a zero for the O', why: 'We rebuild traditional cocktails from around the globe, and the name says so.', href: r('our-brand') },
  { term: 'Brand mark', what: 'A dot-matrix globe stands in for the O', why: 'Our brand prioritizes cultural beverage exposure, and the site should show it to every customer; the same globe opens the home page.', href: r('digital-customer-experience') },
  { term: 'Family brand', what: 'One brand, one can per country', why: 'Each new drink adds a new region, which widens our reach to new customers.', href: r('digital-customer-experience') },
  { term: 'Packaging', what: 'Country name, dotted map, tile band and skyline on every can', why: 'Packaging carries the brand, and a QR code back to our site is planned, so buyers can return and buy again.', href: r('digital-customer-experience') },
  { term: 'Labeling', what: 'The partner bartender is credited on the can', why: 'Label copy is one of the moments where Carlos decides, so sourcing and royalty details go on the label, not just the website.', href: r('consumer-decision-process') },
  { term: 'Slogan and hashtag', what: '"Sip the World." and #SipTheWorld', why: '#SipTheWorld is one of our three social strategies, for our primary goal: brand awareness.', href: r('social-media-strategy') },
  { term: 'Brand colours and type', what: 'Brick, cream and a dark canvas; Fraunces and Montserrat', why: 'We keep one color scheme so people become familiar with the brand.', href: r('digital-customer-experience') },
];
