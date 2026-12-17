// ABOUTME: Style object passed to react-native-marked's `styles` prop for Mani's chat responses, pearl Avenir on
// ABOUTME: the green with serif headings; the library takes raw style values, not classNames, by design.

import { colors, fonts } from '@/lib/tokens';

// The size of every message, the person's and mani's alike (Manasa, 2026-12-16).
const MESSAGE_SIZE = 16;

export const markdownStyles = {
  container: {
    backgroundColor: 'transparent',
  },
  text: {
    fontFamily: fonts.body,
    fontSize: MESSAGE_SIZE,
    lineHeight: 24,
    color: colors.pearl,
    backgroundColor: 'transparent',
  },
  paragraph: {
    marginTop: 0,
    marginBottom: 8,
    backgroundColor: 'transparent',
  },
  strong: {
    fontFamily: fonts.body,
    fontWeight: '700' as const,
    fontSize: MESSAGE_SIZE,
    color: colors.pearl,
  },
  em: {
    fontFamily: fonts.body,
    fontSize: MESSAGE_SIZE,
    fontStyle: 'italic' as const,
    color: colors.pearl,
  },
  heading1: {
    fontFamily: fonts.serif,
    fontSize: 22,
    marginBottom: 8,
    color: colors.pearl,
    backgroundColor: 'transparent',
  },
  heading2: {
    fontFamily: fonts.serif,
    fontSize: 19,
    marginBottom: 8,
    color: colors.pearl,
    backgroundColor: 'transparent',
  },
  listItem: {
    fontFamily: fonts.body,
    marginBottom: 4,
    color: colors.pearl,
    backgroundColor: 'transparent',
  },
};
