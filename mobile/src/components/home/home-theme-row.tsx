// ABOUTME: "What's on your mind?" and the lookbook's themes as a horizontally scrolling row of small capsules,
// ABOUTME: bleeding to the screen's edges; a tap opens a chat about that theme.

import { FlatList, View } from 'react-native';
import en from '@/dictionaries/en.json';
import { BodyText } from '@/components/onboarding';
import { ThemeChip } from './theme-chip';

export interface HomeThemeRowProps {
  onThemePress: (theme: string) => void;
}

export function HomeThemeRow({ onThemePress }: HomeThemeRowProps) {
  return (
    <View>
      {/* On the first chip's outer left edge, in line with the greeting (muhammad, 2026-12-16). */}
      <BodyText className="mb-3 text-[13px] font-bold">
        {en.home.prompt}
      </BodyText>
      <FlatList
        horizontal
        data={en.home.themes}
        keyExtractor={(theme) => theme}
        renderItem={({ item }) => <ThemeChip theme={item} onPress={onThemePress} />}
        className="-mx-5"
        contentContainerClassName="gap-2 px-5"
        showsHorizontalScrollIndicator={false}
      />
    </View>
  );
}
