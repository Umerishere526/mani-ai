// ABOUTME: The frame every onboarding screen sits in: the green background, the "mani" wordmark and back chevron in one
// ABOUTME: row with the progress bar beneath (from Verify Your Age on), and the whole screen below for the content.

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

/** The room between the content's last element and the home indicator. */
const BOTTOM_SPACE = 28;

export interface OnboardingShellProps {
  route: FramedRoute;
  /** Shown when the person can go back; the breathing and splash screens pass false. */
  canGoBack?: boolean;
  /** What the back chevron does; leaving the screen by default. A screen with stages of its own steps back a stage. */
  onBack?: () => void;
  /** The screen's whole composition, Continue included, laid out over the space below the top bar as its mockup places
   * it; the content fills that space, so a screen spreads its elements with flex rather than stacking them at the top. */
  children: ReactNode;
  /** Where a tonal glow sits; onboarding's backgrounds are the flat brand green unless a screen is a gradient screen. */
  glow?: GlowPosition | null;
  /** Drawn in place of the tonal glow, for a screen with a background of its own. */
  background?: ReactNode;
  /** The wordmark, back chevron and progress bar; the splash screens are drawn without them. */
  topBar?: boolean;
  /** The content sizes itself to the space below the top bar, so it is laid out there without scrolling; otherwise
   * content taller than a small phone scrolls. */
  fit?: boolean;
}

export function OnboardingShell({ route, canGoBack = true, onBack, children, glow = null, background, fit = false, topBar = true }: OnboardingShellProps) {
  const insets = useSafeAreaInsets();
  const progress = progressOf(route);
  const content = { flexGrow: 1, paddingHorizontal: 24, paddingTop: topBar ? 24 : insets.top, paddingBottom: insets.bottom + BOTTOM_SPACE };

  return (
    <View className="flex-1 bg-primary-900">
      {background ?? (glow ? <ScreenBackground glow={glow} /> : null)}
      <NoiseOverlay />
      {topBar ? (
        <View className="px-6" style={{ paddingTop: insets.top + 4 }}>
          <View className="h-11 flex-row items-center justify-between">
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
          {progress === null ? <View className="mt-2 h-[3px]" /> : <ProgressBar progress={progress} accessibilityLabel={en.onboarding.progressLabel} className="mt-2 bg-pearl/40" />}
        </View>
      ) : null}
      <KeyboardAvoidingView className="flex-1" behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>
        {fit ? (
          <View className="min-h-0 flex-1" style={content}>
            {children}
          </View>
        ) : (
          <ScrollView
            className="min-h-0 flex-1"
            contentContainerStyle={content}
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
      </KeyboardAvoidingView>
    </View>
  );
}
