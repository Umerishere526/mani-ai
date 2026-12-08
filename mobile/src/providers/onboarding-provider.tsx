// ABOUTME: Knows whether the signed-in person has finished onboarding (chosen a default conversation style) and
// ABOUTME: their nickname, read from GET /v1/profile; sends the answers collected before sign-up to the profile.

import { createContext, useContext, useEffect, useEffectEvent, useState, type ReactNode } from 'react';
import { getProfile, updateProfile } from '@/lib/api/profile';
import { profileFromAnswers } from '@/lib/onboarding/profile-from-answers';
import { useSession } from '@/hooks/useSession';
import { useOnboardingAnswers } from './onboarding-answers-provider';

export type OnboardingStatus = 'signedOut' | 'checking' | 'needed' | 'done' | 'error';

interface OnboardingContextValue {
  status: OnboardingStatus;
  nickname: string | null;
  retry: () => void;
  /** PUTs the answers kept on the device to the profile, then marks onboarding done. */
  submitAnswers: () => Promise<void>;
}

interface Checked {
  userId: string;
  status: Extract<OnboardingStatus, 'needed' | 'done' | 'error'>;
  nickname: string | null;
}

const OnboardingContext = createContext<OnboardingContextValue | null>(null);

export function OnboardingProvider({ children }: { children: ReactNode }) {
  const { session } = useSession();
  const { answers, isLoaded, clear } = useOnboardingAnswers();
  const userId = session?.user?.id ?? null;
  const [checked, setChecked] = useState<Checked | null>(null);
  const [attempt, setAttempt] = useState(0);

  const sendAnswers = async (forUser: string): Promise<Checked> => {
    try {
      const saved = await updateProfile(profileFromAnswers(answers));
      clear();
      return { userId: forUser, status: 'done', nickname: saved?.nickname ?? null };
    } catch {
      return { userId: forUser, status: 'error', nickname: null };
    }
  };

  // Answers given before the account existed go to the profile as soon as it is known to lack a style, so the
  // check waits until they have been read from the device. Only this check sends them unasked: someone walking
  // the screens while signed in finishes at Create an Account.
  const check = useEffectEvent(async (forUser: string): Promise<Checked> => {
    try {
      const profile = await getProfile();
      if (profile?.support_style) return { userId: forUser, status: 'done', nickname: profile?.nickname ?? null };
      if (answers?.style) return sendAnswers(forUser);
      return { userId: forUser, status: 'needed', nickname: profile?.nickname ?? null };
    } catch {
      return { userId: forUser, status: 'error', nickname: null };
    }
  });

  useEffect(() => {
    if (!userId || !isLoaded) return;
    let isCurrent = true;
    check(userId).then((result) => {
      if (isCurrent) setChecked(result);
    });
    return () => {
      isCurrent = false;
    };
  }, [userId, attempt, isLoaded]);

  let status: OnboardingStatus = 'signedOut';
  if (userId) status = checked?.userId === userId ? checked.status : 'checking';

  const value: OnboardingContextValue = {
    status,
    nickname: checked?.userId === userId ? checked.nickname : null,
    retry: () => {
      setChecked(null);
      setAttempt((count) => count + 1);
    },
    submitAnswers: async () => {
      if (userId) setChecked(await sendAnswers(userId));
    },
  };

  return <OnboardingContext.Provider value={value}>{children}</OnboardingContext.Provider>;
}

export function useOnboarding(): OnboardingContextValue {
  const context = useContext(OnboardingContext);
  if (!context) throw new Error('useOnboarding must be used within an OnboardingProvider');
  return context;
}
