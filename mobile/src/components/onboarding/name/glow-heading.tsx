// ABOUTME: The name screen's heading under a soft glow: mani's spirit, in its own green, grows into place above the
// ABOUTME: question as the screen opens, and the question overlaps its lower third, so the person reads as entering.

import { useWindowDimensions, View } from 'react-native';
import Animated, { Easing, useSharedValue, ZoomIn } from 'react-native-reanimated';
import { Spirit } from '@/components/exercises';
import en from '@/dictionaries/en.json';
import { Heading } from '../heading';

const SPIRIT_WIDTH_SHARE = 0.55;
/** How much of the spirit the heading covers: its lower third. */
const HEADING_OVERLAP = 1 / 3;
/** How long the spirit takes to expand to its full size. Reanimated holds it still under reduced motion. */
const EXPAND_MS = 1400;

export function GlowHeading() {
  const { width } = useWindowDimensions();
  const voice = useSharedValue(0);
  const size = Math.round(width * SPIRIT_WIDTH_SHARE);

  return (
    <View>
      <Animated.View
        entering={ZoomIn.duration(EXPAND_MS).easing(Easing.out(Easing.cubic))}
        className="self-center"
        pointerEvents="none"
        accessibilityElementsHidden
        importantForAccessibility="no-hide-descendants"
      >
        <Spirit size={size} voice={voice} />
      </Animated.View>
      <Heading className="text-[32px] leading-[40px]" style={{ marginTop: -size * HEADING_OVERLAP }}>
        {en.onboarding.name.title}
      </Heading>
    </View>
  );
}
