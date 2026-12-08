// ABOUTME: The drawer's menu: Home with the settings beneath it, Start New Chat, Previous Chats opening the thread
// ABOUTME: list, Library and Safety; Log out sits with the settings. Settings without a screen yet render and do nothing.

import { useState } from 'react';
import { View } from 'react-native';
import { Ionicons } from '@react-native-vector-icons/ionicons';
import type { Href } from 'expo-router';
import { colors } from '@/lib/tokens';
import en from '@/dictionaries/en.json';
import { sessionManager } from '@/lib/api';
import type { ThreadListItem } from '@/types/chat';
import { ChatDrawerThreadList } from './chat-drawer-thread-list';
import { DrawerItem } from './drawer-item';

const SETTINGS: { label: string; href?: Href }[] = [
  { label: en.drawer.settings.changeName },
  { label: en.drawer.settings.notifications, href: '/settings' },
  { label: en.drawer.settings.changeEmail, href: '/change-email' },
  { label: en.drawer.settings.changePassword, href: '/change-password' },
  { label: en.drawer.settings.subscription },
];

const SAFETY_ROUTE = '/get-help' as Href;

export interface DrawerMenuProps {
  threads: ThreadListItem[];
  onNewChat: () => void;
  onNavigate: (href: Href) => void;
  onThreadPress: (threadId: string) => void;
}

export function DrawerMenu({ threads, onNewChat, onNavigate, onThreadPress }: DrawerMenuProps) {
  const [showThreads, setShowThreads] = useState(false);

  return (
    <View>
      <DrawerItem label={en.drawer.home} onPress={() => onNavigate('/')} />
      {SETTINGS.map(({ label, href }) => (
        <DrawerItem key={label} label={label} indent onPress={href ? () => onNavigate(href) : undefined} />
      ))}
      <DrawerItem label={en.settings.logOut} indent onPress={() => sessionManager.signOut()} />
      <DrawerItem label={en.drawer.startNewChat} onPress={onNewChat} />
      <DrawerItem
        label={en.drawer.previousChats}
        onPress={() => setShowThreads((open) => !open)}
        accessibilityHint={en.drawer.previousChatsHint}
        accessibilityState={{ expanded: showThreads }}
        trailing={<Ionicons name={showThreads ? 'chevron-down' : 'chevron-forward'} size={16} color={colors.stone} />}
      />
      {showThreads ? <ChatDrawerThreadList threads={threads} onThreadPress={onThreadPress} /> : null}
      <DrawerItem label={en.drawer.library} onPress={() => onNavigate('/exercises')} />
      <DrawerItem label={en.drawer.safety} onPress={() => onNavigate(SAFETY_ROUTE)} />
    </View>
  );
}
