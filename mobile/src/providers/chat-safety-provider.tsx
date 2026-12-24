// ABOUTME: The account-wide chat pause and the crisis screen. The pause is read from the profile on launch and from
// ABOUTME: every reply or refusal, so a new chat or another screen cannot get around it.

import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { useLoad } from '@/hooks/useLoad';
import { useSession } from '@/hooks/useSession';
import { getProfile } from '@/lib/api/profile';
import { helpLead, isPauseActive, opensCrisisScreen, pauseFromError, pauseIn, type ChatPause, type HelpLead } from '@/lib/chat';
import type { TurnOut } from '@/types/chat-api';

interface ChatSafetyValue {
  /** The pause running now, or null when chat is open. */
  pause: ChatPause | null;
  isScreenVisible: boolean;
  /** Which help line leads the screen, as the reply or pause that opened it said. */
  lead: HelpLead;
  noteTurn: (turn: TurnOut) => void;
  noteSendError: (error: unknown) => void;
  openScreen: () => void;
  closeScreen: () => void;
}

const ChatSafetyContext = createContext<ChatSafetyValue | null>(null);

export function ChatSafetyProvider({ children }: { children: ReactNode }) {
  const { session } = useSession();
  const [pause, setPause] = useState<ChatPause | null>(null);
  const [isScreenVisible, setScreenVisible] = useState(false);
  const [lead, setLead] = useState<ChatPause['lead']>(null);

  const startPause = (next: ChatPause | null) => {
    if (!isPauseActive(next, new Date())) return;
    setPause(next);
    setLead(next.lead);
    setScreenVisible(true);
  };

  // Read again for each person who signs in, so a pause begun on another device shows here on launch.
  // The profile is the whole truth for the person signing in, so it also clears a pause left from someone else.
  useLoad(session?.user?.id ?? null, getProfile, (profile) => {
    const next = pauseIn(profile);
    if (isPauseActive(next, new Date())) startPause(next);
    else setPause(null);
  });

  useEffect(() => {
    if (!pause) return;
    // One timer to the pause's end; the screen shows when chat opens again, never a ticking countdown.
    const timer = setTimeout(() => setPause(null), Math.max(0, Date.parse(pause.until) - Date.now()));
    return () => clearTimeout(timer);
  }, [pause]);

  const noteTurn = (turn: TurnOut) => {
    if (opensCrisisScreen(turn)) {
      setLead(turn.safety_lead ?? null);
      setScreenVisible(true);
    }
    startPause(pauseIn(turn));
  };

  const value: ChatSafetyValue = {
    pause,
    isScreenVisible,
    lead: helpLead(lead),
    noteTurn,
    noteSendError: (error) => startPause(pauseFromError(error)),
    openScreen: () => setScreenVisible(true),
    closeScreen: () => setScreenVisible(false),
  };

  return <ChatSafetyContext.Provider value={value}>{children}</ChatSafetyContext.Provider>;
}

export function useChatSafety(): ChatSafetyValue {
  const context = useContext(ChatSafetyContext);
  if (!context) {
    throw new Error('useChatSafety must be used within a ChatSafetyProvider');
  }
  return context;
}
