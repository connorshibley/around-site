// Text fragment: the browser scrolls to and highlights `text` on the target page.
// `-` must be escaped because it is a delimiter in the fragment syntax.
export const at = (href, text) =>
  `${href}${href.includes('#') ? '' : '#'}:~:text=${encodeURIComponent(text).replace(/-/g, '%2D')}`;
