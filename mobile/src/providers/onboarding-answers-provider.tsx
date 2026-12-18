// ABOUTME: Holds the answers onboarding collects before an account exists and keeps them on the device until the
// ABOUTME: profile receives them, so leaving the app to confirm an email still delivers them after sign-in.

import AsyncStorage from '@react-native-async-storage/async-storage';
import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { useSession } from '@/hooks/useSession';
import { withOwner } from '@/lib/onboarding/answers-owner';
import { EMPTY_ANSWERS, type OnboardingAnswers } from '@/types/onboarding';

const STORAGE_KEY = 'mani.onboarding.answers';

interface OnboardingAnswersContextValue {
  answers: OnboardingAnswers;
  /** Whether the stored answers have been read; screens wait for this before trusting `answers`. */
  isLoaded: boolean;
  update: (change: Partial<OnboardingAnswers>) => void;
  clear: () => void;
}

const OnboardingAnswersContext = createContext<OnboardingAnswersContextValue | null>(null);

export function OnboardingAnswersProvider({ children }: { children: ReactNode }) {
  const [answers, setAnswers] = useState<OnboardingAnswers>(EMPTY_ANSWERS);
  const [isLoaded, setIsLoaded] = useState(false);
  const signedInEmail = useSession().session?.user?.email;

  useEffect(() => {
    let isCurrent = true;
    AsyncStorage.getItem(STORAGE_KEY)
      .then((stored) => {
        if (isCurrent && stored) setAnswers({ ...EMPTY_ANSWERS, ...withOwner(JSON.parse(stored) as Partial<OnboardingAnswers>) });
      })
      .catch(() => undefined)
      .finally(() => {
        if (isCurrent) setIsLoaded(true);
      });
    return () => {
      isCurrent = false;
    };
  }, []);

  const persist = (next: OnboardingAnswers) => {
    setAnswers(next);
    AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(next)).catch(() => undefined);
  };

  const value: OnboardingAnswersContextValue = {
    answers,
    isLoaded,
    // An answer given while signed in is that account's; before an account exists, sign-up marks whose they are.
    update: (change) => persist({ ...answers, ...change, ...(signedInEmail ? { accountEmail: signedInEmail } : {}) }),
    clear: () => {
      setAnswers(EMPTY_ANSWERS);
      AsyncStorage.removeItem(STORAGE_KEY).catch(() => undefined);
    },
  };

  return <OnboardingAnswersContext.Provider value={value}>{children}</OnboardingAnswersContext.Provider>;
}

export function useOnboardingAnswers(): OnboardingAnswersContextValue {
  const context = useContext(OnboardingAnswersContext);
  if (!context) throw new Error('useOnboardingAnswers must be used within an OnboardingAnswersProvider');
  return context;
}
