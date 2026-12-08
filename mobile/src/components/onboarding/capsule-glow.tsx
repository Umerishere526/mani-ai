// ABOUTME: The soft light around an outlined capsule, slowly brightening and fading like a breath so the eye is drawn
// ABOUTME: to it; held steady when the person has asked for reduced motion.

import { useEffect } from 'react';
import Animated, {
  Easing,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withRepeat,
  withTiming,
} from 'react-native-reanimated';
import { colors } from '@/lib/tokens';

const PULSE_MS = 2400;
const DIMMEST = 0.35;
const GLOW = { boxShadow: [{ offsetX: 0, offsetY: 0, blurRadius: 12, color: `${colors.pearl}40` }] } as const;

export function CapsuleGlow() {
  const calm = useReducedMotion();
  const brightness = useSharedValue(1);

  useEffect(() => {
    if (calm) return;
    brightness.set(withRepeat(withTiming(DIMMEST, { duration: PULSE_MS, easing: Easing.inOut(Easing.sin) }), -1, true));
  }, [brightness, calm]);

  const animated = useAnimatedStyle(() => ({ opacity: brightness.get() }));

  return <Animated.View pointerEvents="none" className="absolute inset-0 rounded-full" style={[GLOW, animated]} />;
}
