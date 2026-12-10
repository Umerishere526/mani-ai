// ABOUTME: The Home screen's personalised greeting in the heading serif, its last line (the name) with mani's spirit small
// ABOUTME: beside it, held invisible until it is known whether the person has chatted before, so the line never flips.

import { View } from 'react-native';
import { Spirit } from '@/components/exercises';
import { Heading } from '@/components/onboarding';
import { cn } from '@/lib/utils';

const SPIRIT_SIZE = 48;

export interface HomeGreetingProps {
  text: string;
  /** False while the greeting's form is still being decided. */
  known: boolean;
}

export function HomeGreeting({ text, known }: HomeGreetingProps) {
  const lines = text.split('\n');
  const last = lines.pop();

  return (
    <View className={cn(!known && 'opacity-0')} accessible accessibilityRole="header" accessibilityLabel={lines.concat(last ?? '').join(' ')}>
      {lines.map((line) => (
        <Heading key={line} accessibilityRole="text">
          {line}
        </Heading>
      ))}
      <View className="flex-row items-center justify-between gap-4">
        <Heading accessibilityRole="text" className="flex-1">
          {last}
        </Heading>
        <Spirit size={SPIRIT_SIZE} />
      </View>
    </View>
  );
}
