// ABOUTME: A new conversation opens with the greeting, the person's choice in the option's own words and that style's
// ABOUTME: opener, the three messages the backend keeps; a style the opening does not offer adds only what it has.

import type { OpeningOut } from '@/types/chat-api';
import { openingMessages } from './opening';

const OPENING: OpeningOut = {
  greeting: 'Hi Manasa, good to see you again. How would you like me to speak with you today?',
  style_options: [
    { label: 'Directive', style: 'directive' },
    { label: 'Supportive', style: 'supportive' },
  ],
  openers: { directive: 'How can I help you today?', supportive: 'How can I support you today?' },
};

function counter() {
  let next = 0;
  return () => `m${++next}`;
}

describe('openingMessages', () => {
  it('opens with the greeting, the choice and its opener', () => {
    const messages = openingMessages(OPENING, 'supportive', counter(), '2026-12-09T12:00:00Z');
    expect(messages.map(({ role, content }) => [role, content])).toEqual([
      ['mani', OPENING.greeting],
      ['user', 'Supportive'],
      ['mani', 'How can I support you today?'],
    ]);
  });

  it('keeps only the greeting for a style the opening does not offer', () => {
    const messages = openingMessages(OPENING, 'reflective', counter(), '2026-12-09T12:00:00Z');
    expect(messages.map(({ content }) => content)).toEqual([OPENING.greeting]);
  });
});
