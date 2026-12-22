// ABOUTME: Knows whether the signed-in person has finished onboarding (chosen a default conversation style) and
// ABOUTME: their nickname and whether they have chatted, read from GET /v1/profile; sends the answers collected before sign-up to the profile.

import { createContext, useContext, useEffect, useEffectEvent, useState, type ReactNode } from 'react';
import { acceptDocuments } from '@/lib/api/documents';
import { getProfile, updateProfile } from '@/lib/api/profile';
import { answersAreFor, FIRST_ACCOUNT } from '@/lib/onboarding/answers-owner';
import { profileFromAnswers } from '@/lib/onboarding/profile-from-answers';
import { useSession } from '@/hooks/useSession';
import { useOnboardingAnswers } from './onboarding-answers-provider';

export type OnboardingStatus = 'signedOut' | 'checking' | 'needed' | 'done' | 'error';

interface OnboardingContextValue {
  status: OnboardingStatus;
  nickname: string | null;
  /** Whether any conversation of theirs holds a message, as the profile said when it was read. */
  hasChatted: boolean;
  retry: () => void;
  /** PUTs the answers kept on the device to the profile, then marks onboarding done. */
  submitAnswers: () => Promise<void>;
  /** True from the moment the answers reach the profile until Welcome has been seen; Home shows Welcome meanwhile. */
  justOnboarded: boolean;
  finishWelcome: () => void;
}

interface Checked {
  userId: string;
  status: Extract<OnboardingStatus, 'needed' | 'done' | 'error'>;
  nickname: string | null;
  hasChatted: boolean;
  /** True when this check sent the answers itself: Welcome has not been seen yet. */
  justOnboarded: boolean;
}

const OnboardingContext = createContext<OnboardingContextValue | null>(null);

export function OnboardingProvider({ children }: { children: ReactNode }) {
  const { session } = useSession();
  const { answers, isLoaded, clear, update } = useOnboardingAnswers();
  const userId = session?.user?.id ?? null;
  const [checked, setChecked] = useState<Checked | null>(null);
  const [attempt, setAttempt] = useState(0);

  const sendAnswers = async (forUser: string): Promise<Checked> => {
    try {
      const saved = await updateProfile(profileFromAnswers(answers));
      // The versions accepted before the account existed. A failure here does not undo onboarding: the backend
      // still knows the acceptance is missing (GET /v1/account/acceptances).
      if (answers?.acceptedDocuments?.length) await acceptDocuments(answers.acceptedDocuments).catch(() => undefined);
      clear();
      return { userId: forUser, status: 'done', nickname: saved?.nickname ?? null, hasChatted: saved?.has_chatted ?? false, justOnboarded: true };
    } catch {
      return { userId: forUser, status: 'error', nickname: null, hasChatted: false, justOnboarded: false };
    }
  };

  // Answers given before the account existed go to the profile as soon as it is known to lack a style, so the
  // check waits until they have been read from the device. Only this check sends them unasked: someone walking
  // the screens while signed in finishes at Create an Account. Answers given for another account, or for none, are
  // removed: they are not this person's to send, or to find filled in on the screens.
  const check = useEffectEvent(async (forUser: string): Promise<Checked> => {
    const mine = answersAreFor(answers, session?.user?.email);
    if (!mine) clear();
    // Answers marked for the first account are this account's from here on, so no later account receives them.
    else if (answers?.accountEmail === FIRST_ACCOUNT) update({});
    try {
      const profile = await getProfile();
      if (profile?.support_style) return { userId: forUser, status: 'done', nickname: profile?.nickname ?? null, hasChatted: profile?.has_chatted ?? false, justOnboarded: false };
      if (mine && answers?.style) return sendAnswers(forUser);
      return { userId: forUser, status: 'needed', nickname: profile?.nickname ?? null, hasChatted: profile?.has_chatted ?? false, justOnboarded: false };
    } catch {
      return { userId: forUser, status: 'error', nickname: null, hasChatted: false, justOnboarded: false };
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

  const current = checked?.userId === userId ? checked : null;
  let status: OnboardingStatus = 'signedOut';
  if (userId) status = current?.status ?? 'checking';

  const value: OnboardingContextValue = {
    status,
    nickname: current?.nickname ?? null,
    hasChatted: current?.hasChatted ?? false,
    retry: () => {
      setChecked(null);
      setAttempt((count) => count + 1);
    },
    submitAnswers: async () => {
      if (userId) setChecked(await sendAnswers(userId));
    },
    justOnboarded: current?.justOnboarded ?? false,
    finishWelcome: () => setChecked((previous) => (previous ? { ...previous, justOnboarded: false } : previous)),
  };

  return <OnboardingContext.Provider value={value}>{children}</OnboardingContext.Provider>;
}

export function useOnboarding(): OnboardingContextValue {
  const context = useContext(OnboardingContext);
  if (!context) throw new Error('useOnboarding must be used within an OnboardingProvider');
  return context;
}
