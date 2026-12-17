// ABOUTME: An FAQ question in the heading serif, a step above its answer's size, with the mani logo in place of the word
// ABOUTME: where the question names mani; it wraps word by word like text and is read out as the question.

import { LogoWords, Text } from '@/components/shared';

const BRAND = /\bmani\b/;
const TEXT = 'font-serif text-[16px] leading-[22px] text-pearl';
// The logo's lowercase letters a little shorter than the question's, as the onboarding headings size theirs.
const LOGO_HEIGHT = 13;

export interface FaqQuestionProps {
  text: string;
}

export function FaqQuestion({ text }: FaqQuestionProps) {
  const [lead, tail] = text.split(BRAND);
  if (tail === undefined) {
    return (
      <Text className={TEXT} accessibilityRole="header">
        {text}
      </Text>
    );
  }

  return (
    <LogoWords
      lead={lead}
      tail={tail}
      logoHeight={LOGO_HEIGHT}
      accessibilityLabel={text}
      className="gap-x-[5px]"
      renderWord={(word, key) => (
        <Text key={key} className={TEXT}>
          {word}
        </Text>
      )}
    />
  );
}
