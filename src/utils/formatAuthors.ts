import profile from '../data/profile.json';

/** Author list as HTML with the site owner in bold. `truncate` cuts to "et al." after their name. */
export function formatAuthors(authors: string[], truncate = false): string {
  const me = authors.indexOf(profile.name);
  const shown = truncate && me !== -1 && me < authors.length - 1 ? [...authors.slice(0, me + 1), 'et al.'] : authors;
  return shown.map(a => (a === profile.name ? `<strong>${a}</strong>` : a)).join(', ');
}
