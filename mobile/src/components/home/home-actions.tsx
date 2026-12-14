// ABOUTME: The Home screen's cards, named in the heading serif and shading down the tonal greens row by row: Start
// ABOUTME: Chatting, Explore Library, Daily Practice naming today's exercise, then My Favorites and Recently Used.

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { CapsuleButton } from '@/components/onboarding';
import { ladderShade } from '@/lib/onboarding/grid';

const ROWS = 4;
/** A card's fill comes from the ladder, so its press shows as a dimming instead of a change of green; each card is
 * taller than the onboarding cards, so the block fills Home instead of crowding its top (Manasa, 2026-12-12). */
const CARD = 'py-6 active:opacity-80';
/** The paired cards' names, smaller than the full-width cards' as the lookbook draws them. */
const PAIRED_LABEL = 'text-[16px]';
/** The exercise named under a card: a little smaller than the label, in the grey-green rather than white. */
const EXERCISE_NAME = 'text-[13px] text-sage';

const shade = (row: number) => ({ backgroundColor: ladderShade(row, ROWS) });

export interface HomeActionsProps {
  /** Today's exercise's title, once the home exercises have loaded. */
  dailyPracticeTitle?: string | null;
  /** The exercise most recently marked favourite, once the library has loaded. */
  favoriteTitle?: string;
  /** The exercise opened most recently, once the library has loaded. */
  recentTitle?: string;
  onStartChatting: () => void;
  onExploreLibrary: () => void;
  onDailyPractice: () => void;
  onFavorites: () => void;
  onRecentlyUsed: () => void;
}

export function HomeActions({
  dailyPracticeTitle,
  favoriteTitle,
  recentTitle,
  onStartChatting,
  onExploreLibrary,
  onDailyPractice,
  onFavorites,
  onRecentlyUsed,
}: HomeActionsProps) {
  return (
    <View className="gap-4">
      <CapsuleButton shape="card" serifLabel className={CARD} style={shade(0)} label={en.home.startChatting} onPress={onStartChatting} />
      <CapsuleButton shape="card" serifLabel className={CARD} style={shade(1)} label={en.home.exploreLibrary} onPress={onExploreLibrary} />
      <CapsuleButton
        shape="card"
        serifLabel
        className={CARD}
        style={shade(2)}
        label={en.home.dailyPractice}
        detail={dailyPracticeTitle ?? undefined}
        reserveDetailLine
        detailClassName={EXERCISE_NAME}
        onPress={onDailyPractice}
      />
      <View className="flex-row gap-4">
        <CapsuleButton
          shape="card"
          serifLabel
          className={`flex-1 px-3 ${CARD}`}
          style={shade(3)}
          labelClassName={PAIRED_LABEL}
          label={en.home.myFavorites}
          detail={favoriteTitle}
          reserveDetailLine
          detailClassName={EXERCISE_NAME}
          onPress={onFavorites}
        />
        <CapsuleButton
          shape="card"
          serifLabel
          className={`flex-1 px-3 ${CARD}`}
          style={shade(3)}
          labelClassName={PAIRED_LABEL}
          label={en.home.recentlyUsed}
          detail={recentTitle}
          reserveDetailLine
          detailClassName={EXERCISE_NAME}
          onPress={onRecentlyUsed}
        />
      </View>
    </View>
  );
}
