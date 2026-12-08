// ABOUTME: The frame every onboarding screen sits in: the green background, the progress bar directly beneath the
// ABOUTME: status bar (from Verify Your Age on), the "mani" wordmark, a back chevron, scrolling content and a footer.

import type { ReactNode } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, ScrollView, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Ionicons } from '@react-native-vector-icons/ionicons';
import { router } from 'expo-router';
import en from '@/dictionaries/en.json';
import { progressOf, type OnboardingRoute } from '@/lib/onboarding/steps';
import { colors } from '@/lib/tokens';
import { NoiseOverlay, ScreenBackground, Text, type GlowPosition } from '@/components/shared';
import { ProgressBar } from './progress-bar';

const CONTENT = { flexGrow: 1, paddingHorizontal: 24, paddingTop: 32 } as const;

export interface OnboardingShellProps {
  route: OnboardingRoute;
  /** Shown when the person can go back; the breathing and splash screens pass false. */
  canGoBack?: boolean;
  /** What the back chevron does; leaving the screen by default. A screen with stages of its own steps back a stage. */
  onBack?: () => void;
  children: ReactNode;
  /** Pinned under the content: usually the Continue capsule. */
  footer?: ReactNode;
  /** Where the background's tonal glow sits; central unless the screen's focus is high or low. */
  glow?: GlowPosition;
}

export function OnboardingShell({ route, canGoBack = true, onBack, children, footer, glow }: OnboardingShellProps) {
  const insets = useSafeAreaInsets();
  const progress = progressOf(route);

  return (
    <View className="flex-1 bg-primary-900">
      <ScreenBackground glow={glow} />
      <NoiseOverlay />
      <View className="px-6" style={{ paddingTop: insets.top + 8 }}>
        {progress === null ? <View className="h-[3px]" /> : <ProgressBar progress={progress} />}
        <View className="mt-2 h-11 flex-row items-center justify-between">
          <Text className="font-serif text-[22px] text-pearl">{en.onboarding.wordmark}</Text>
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
        <ScrollView
          className="min-h-0 flex-1"
          contentContainerStyle={CONTENT}
          keyboardShouldPersistTaps="handled"
          showsVerticalScrollIndicator={false}
        >
          {children}
        </ScrollView>
        {footer ? (
          <View className="px-6 pt-4" style={{ paddingBottom: insets.bottom + 20 }}>
            {footer}
          </View>
        ) : null}
      </KeyboardAvoidingView>
    </View>
  );
}
