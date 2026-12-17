// ABOUTME: A line of words that names mani with its logo in place of the word, wrapping word by word like text, with
// ABOUTME: punctuation right after the name kept on the logo's line; read out as one heading.

import type { ReactNode } from 'react';
import { View } from 'react-native';
import { cn } from '@/lib/utils';
import { ManiLogo } from './mani-logo';

export interface LogoWordsProps {
  /** The words before the logo. */
  lead?: string;
  /** The words after the logo; punctuation at its start ("?") follows the logo with no space. */
  tail?: string;
  logoHeight: number;
  /** Draws one word (or the punctuation after the logo) in the line's own type. */
  renderWord: (word: string, key: string) => ReactNode;
  /** The whole line as a screen reader says it. */
  accessibilityLabel: string;
  /** The spacing between words, and anything else about the line. */
  className?: string;
}

export function LogoWords({ lead, tail = '', logoHeight, renderWord, accessibilityLabel, className }: LogoWordsProps) {
  const attached = tail.match(/^[^\s\p{L}\p{N}]*/u)?.[0] ?? '';

  return (
    <View className={cn('flex-row flex-wrap items-baseline', className)} accessible accessibilityRole="header" accessibilityLabel={accessibilityLabel}>
      {wordsOf(lead).map((word, index) => renderWord(word, `lead-${index}`))}
      <View className="flex-row items-baseline">
        <ManiLogo height={logoHeight} />
        {attached ? renderWord(attached, 'attached') : null}
      </View>
      {wordsOf(tail.slice(attached.length)).map((word, index) => renderWord(word, `tail-${index}`))}
    </View>
  );
}

function wordsOf(text: string | undefined): string[] {
  return text?.split(' ').filter((value) => value !== '') ?? [];
}
