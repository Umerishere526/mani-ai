// ABOUTME: The first message a chat may be opened with from a route: one of Home's themes, word for word.
// ABOUTME: A link into the app can set the route's params, so any other text is refused and nothing is sent.

import en from '@/dictionaries/en.json';

export function themeOpener(opener: string | string[] | undefined): string | null {
  return typeof opener === 'string' && en.home.themes.includes(opener) ? opener : null;
}
