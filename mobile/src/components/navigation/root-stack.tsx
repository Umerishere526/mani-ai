// ABOUTME: The app's route guard: signed out reaches only onboarding, sign-in and sign-up, signed in but not onboarded
// ABOUTME: only onboarding, everyone else the app itself; it also notes whether the launch began signed in, for Home.

import { useEffect, useState } from 'react';
import { ActivityIndicator, View } from 'react-native';
import { Stack } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { ProfileLoadError } from '@/components/onboarding';
import en from '@/dictionaries/en.json';
import { useSession } from '@/hooks/useSession';
import { sessionManager } from '@/lib/api';
import { loadEarly } from '@/lib/api/early-loads';
import { getExercises, getHomeExercises } from '@/lib/api/exercises';
import { openConversation } from '@/lib/chat';
import { launchBreath } from '@/lib/home/launch-breath';
import { colors } from '@/lib/tokens';
import { useOnboarding } from '@/providers';
import { ScreenBackground } from '@/components/shared';

export function RootStack() {
  const { status, session } = useSession();
  const userId = session?.user?.id ?? null;
  const onboarding = useOnboarding();
  const isSignedIn = status === 'signedIn';
  // The conversation left open in Chat is read before any screen shows, so Chat reopens it from its first frame.
  const [conversationRead, setConversationRead] = useState(false);
  const isSettled = status !== 'loading' && onboarding.status !== 'checking' && conversationRead;

  useEffect(() => {
    sessionManager.load();
    openConversation.load().then(() => setConversationRead(true));
  }, []);

  // Signing out ends the open conversation, so signing back in opens a fresh chat (Manasa, 2026-12-16).
  useEffect(() => {
    if (status === 'signedOut') openConversation.forget();
  }, [status]);

  // Home's exercises load during the splash and the launch breath, so their titles show with Home's first frame.
  useEffect(() => {
    if (!isSignedIn || !userId) return;
    loadEarly(`home:${userId}`, getHomeExercises);
    loadEarly(`catalog:${userId}`, getExercises);
  }, [isSignedIn, userId]);

  useEffect(() => {
    if (isSettled) SplashScreen.hide();
  }, [isSettled]);

  if (!isSettled) {
    return (
      <View className="flex-1 items-center justify-center bg-primary-900">
        <ScreenBackground />
        <ActivityIndicator color={colors.secondary[500]} accessibilityLabel={en.common.loading} />
      </View>
    );
  }

  // Settled once, so this runs during render, before Home first reads it; only the launch's first answer counts.
  if (onboarding.status !== 'error') launchBreath.noteLaunch(isSignedIn && onboarding.status === 'done');

  if (isSignedIn && onboarding.status === 'error') {
    return <ProfileLoadError onRetry={onboarding.retry} onSignOut={() => sessionManager.signOut()} />;
  }

  return (
    <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: colors.primary[900] } }}>
      <Stack.Protected guard={!isSignedIn || onboarding.status === 'needed'}>
        <Stack.Screen name="(onboarding)" />
      </Stack.Protected>
      <Stack.Protected guard={!isSignedIn}>
        <Stack.Screen name="sign-in" />
        <Stack.Screen name="sign-up" />
      </Stack.Protected>
      <Stack.Protected guard={isSignedIn && onboarding.status === 'done'}>
        <Stack.Screen name="index" />
        <Stack.Screen name="welcome" />
        <Stack.Screen name="breathe" />
        <Stack.Screen name="chat" />
        <Stack.Screen name="settings" />
        <Stack.Screen name="exercises" />
        <Stack.Screen name="get-help" />
        <Stack.Screen name="faq" />
        <Stack.Screen name="privacy" />
        <Stack.Screen name="terms" />
        <Stack.Screen name="feedback" />
        <Stack.Screen name="change-password" options={{ presentation: 'modal' }} />
        <Stack.Screen name="change-email" options={{ presentation: 'modal' }} />
        <Stack.Screen name="delete-account" options={{ presentation: 'modal' }} />
      </Stack.Protected>
    </Stack>
  );
}
