// ABOUTME: The seven age capsules on Verify Your Age, stacked three quarters wide and centred, the bracket already chosen
// ABOUTME: shown filled. Tapping one answers the screen; there is no Continue button.

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { AGE_BRACKETS } from '@/lib/onboarding/age';
import type { AgeBracket } from '@/types/onboarding';
import { CapsuleButton } from '../capsule-button';

export interface AgeBracketListProps {
  selected: AgeBracket | null;
  onSelect: (bracket: AgeBracket) => void;
}

export function AgeBracketList({ selected, onSelect }: AgeBracketListProps) {
  return (
    <View className="items-center gap-2.5">
      {AGE_BRACKETS.map((bracket) => (
        <CapsuleButton key={bracket} label={en.onboarding.age.brackets[bracket]} className="w-3/4" selected={selected === bracket} onPress={() => onSelect(bracket)} />
      ))}
    </View>
  );
}
