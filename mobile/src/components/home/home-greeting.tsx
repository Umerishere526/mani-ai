// ABOUTME: The Home screen's personalised greeting in the heading serif with mani's spirit small beside it,
// ABOUTME: held invisible until it is known whether the person has chatted before, so the line never flips.

import { View } from 'react-native';
import { useSharedValue } from 'react-native-reanimated';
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
  // The spirit is at rest on Home: no guide's voice to lift it.
  const voice = useSharedValue(0);

  return (
    <View className="flex-row items-center justify-between gap-4">
      <Heading className={cn('flex-1', !known && 'opacity-0')}>{text}</Heading>
      <Spirit size={SPIRIT_SIZE} voice={voice} />
    </View>
  );
}
