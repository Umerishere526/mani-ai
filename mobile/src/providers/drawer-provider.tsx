// ABOUTME: Context for the two global overlay drawers (main nav menu, crisis support) so
// ABOUTME: any screen can open/close them without prop-drilling through the route tree.

import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from 'react';
import { Keyboard } from 'react-native';
import { useSession } from '@/hooks/useSession';

interface DrawerContextValue {
  /** Whether the main navigation drawer is visible */
  isDrawerVisible: boolean;
  /** Whether the crisis help drawer is visible */
  isCrisisDrawerVisible: boolean;
  /** Open the main navigation drawer */
  openDrawer: () => void;
  /** Close the main navigation drawer */
  closeDrawer: () => void;
  /** Open the crisis help drawer */
  openCrisisDrawer: () => void;
  /** Close the crisis help drawer */
  closeCrisisDrawer: () => void;
}

const DrawerContext = createContext<DrawerContextValue | null>(null);

export function DrawerProvider({ children }: { children: ReactNode }) {
  const [isDrawerVisible, setIsDrawerVisible] = useState(false);
  const [isCrisisDrawerVisible, setIsCrisisDrawerVisible] = useState(false);

  // An open keyboard would cover the drawer, so opening one puts it away (Manasa, 2026-12-15).
  const openDrawer = useCallback(() => {
    Keyboard.dismiss();
    setIsDrawerVisible(true);
  }, []);
  const closeDrawer = useCallback(() => setIsDrawerVisible(false), []);
  const openCrisisDrawer = useCallback(() => {
    Keyboard.dismiss();
    setIsCrisisDrawerVisible(true);
  }, []);
  const closeCrisisDrawer = useCallback(() => setIsCrisisDrawerVisible(false), []);

  // Signing out, from the menu or anywhere else, puts both away, so the start of the app shows uncovered (Manasa,
  // 2026-12-16). Set as the session changes, during render, so the drawer never shows over the signed-out screen.
  const { status } = useSession();
  const [seenStatus, setSeenStatus] = useState(status);
  if (status !== seenStatus) {
    setSeenStatus(status);
    if (status === 'signedOut') {
      setIsDrawerVisible(false);
      setIsCrisisDrawerVisible(false);
    }
  }

  const contextValue = useMemo(
    (): DrawerContextValue => ({
      isDrawerVisible,
      isCrisisDrawerVisible,
      openDrawer,
      closeDrawer,
      openCrisisDrawer,
      closeCrisisDrawer,
    }),
    [isDrawerVisible, isCrisisDrawerVisible, openDrawer, closeDrawer, openCrisisDrawer, closeCrisisDrawer],
  );

  return <DrawerContext.Provider value={contextValue}>{children}</DrawerContext.Provider>;
}

export function useDrawer(): DrawerContextValue {
  const context = useContext(DrawerContext);
  if (!context) {
    throw new Error('useDrawer must be used within a DrawerProvider');
  }
  return context;
}
