// ABOUTME: The frame every onboarding screen sits in: the green background, the progress bar directly beneath the
// ABOUTME: status bar (from Verify Your Age on), the "mani" wordmark, a back chevron, the content and a footer.

import type { ReactNode } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, ScrollView, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Ionicons } from '@react-native-vector-icons/ionicons';
import { router } from 'expo-router';
import en from '@/dictionaries/en.json';
import { progressOf, type FramedRoute } from '@/lib/onboarding/steps';
import { colors } from '@/lib/tokens';
import { NoiseOverlay, ScreenBackground, Wordmark, type GlowPosition } from '@/components/shared';
import { ProgressBar } from '@/components/shared';

const CONTENT = { flexGrow: 1, paddingHorizontal: 24, paddingTop: 32 } as const;
/** The room under the footer's capsule, above the home indicator: the lookbook asks for more space under Continue. */
const FOOTER_BOTTOM_SPACE = 36;

export interface OnboardingShellProps {
  route: FramedRoute;
  /** Shown when the person can go back; the breathing and splash screens pass false. */
  canGoBack?: boolean;
  /** What the back chevron does; leaving the screen by default. A screen with stages of its own steps back a stage. */
  onBack?: () => void;
  children: ReactNode;
  /** Pinned under the content: usually the Continue capsule. */
  footer?: ReactNode;
  /** Where a tonal glow sits; onboarding's backgrounds are the flat brand green unless a screen is a gradient screen. */
  glow?: GlowPosition | null;
  /** Drawn in place of the tonal glow, for a screen with a background of its own. */
  background?: ReactNode;
  /** The content sizes itself to the space between the top bar and the footer, so it is laid out there without
   * scrolling; otherwise taller content scrolls on small phones. */
  fit?: boolean;
}

export function OnboardingShell({ route, canGoBack = true, onBack, children, footer, glow = null, background, fit = false }: OnboardingShellProps) {
  const insets = useSafeAreaInsets();
  const progress = progressOf(route);

  return (
    <View className="flex-1 bg-primary-900">
      {background ?? (glow ? <ScreenBackground glow={glow} /> : null)}
      <NoiseOverlay />
      <View className="px-6" style={{ paddingTop: insets.top + 8 }}>
        {progress === null ? <View className="h-[3px]" /> : <ProgressBar progress={progress} accessibilityLabel={en.onboarding.progressLabel} className="bg-pearl/40" />}
        <View className="mt-2 h-11 flex-row items-center justify-between">
          <Wordmark />
          {canGoBack ? (
            <Pressable
              onPress={onBack ?? (() => router.back())}
              className="-mr-2 h-11 w-11 items-center justify-center"
              hitSlop={12}
              accessibilityRole="button"
              accessibilityLabel={en.onboarding.backLabel}
            >
              <Ionicons name="chevron-back" size={24} color={colors.pearl} />
            </Pressable>
          ) : null}
        </View>
      </View>
      <KeyboardAvoidingView className="flex-1" behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>
        {fit ? (
          <View className="min-h-0 flex-1" style={CONTENT}>
            {children}
          </View>
        ) : (
          <ScrollView
            className="min-h-0 flex-1"
            contentContainerStyle={CONTENT}
            keyboardShouldPersistTaps="handled"
            showsVerticalScrollIndicator={false}
            // A screen that fits stays still; only content taller than a small phone can move, so none of it is lost.
            alwaysBounceVertical={false}
            bounces={false}
            overScrollMode="never"
          >
            {children}
          </ScrollView>
        )}
        {footer ? (
          <View className="px-6 pt-4" style={{ paddingBottom: insets.bottom + FOOTER_BOTTOM_SPACE }}>
            {footer}
          </View>
        ) : null}
      </KeyboardAvoidingView>
    </View>
  );
}
