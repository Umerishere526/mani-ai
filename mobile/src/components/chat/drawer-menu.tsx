// ABOUTME: The drawer's menu: Home with the settings folded beneath it, Start New Chat, Previous Chats folding the
// ABOUTME: thread list, Library and Safety; Log out sits with the settings. Settings without a screen yet do nothing.

import { View } from 'react-native';
import type { Href } from 'expo-router';
import en from '@/dictionaries/en.json';
import { sessionManager } from '@/lib/api';
import type { ThreadListItem } from '@/types/chat';
import { ChatDrawerThreadList } from './chat-drawer-thread-list';
import { DrawerGroup } from './drawer-group';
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
  return (
    <View>
      <DrawerGroup label={en.drawer.home} onPress={() => onNavigate('/')}>
        {SETTINGS.map(({ label, href }) => (
          <DrawerItem key={label} label={label} level="sub" onPress={href ? () => onNavigate(href) : undefined} />
        ))}
        <DrawerItem label={en.settings.logOut} level="sub" onPress={() => sessionManager.signOut()} />
      </DrawerGroup>
      <DrawerItem label={en.drawer.startNewChat} onPress={onNewChat} />
      <DrawerGroup label={en.drawer.previousChats} accessibilityHint={en.drawer.previousChatsHint}>
        <ChatDrawerThreadList threads={threads} onThreadPress={onThreadPress} />
      </DrawerGroup>
      <DrawerItem label={en.drawer.library} onPress={() => onNavigate('/exercises')} />
      <DrawerItem label={en.drawer.safety} onPress={() => onNavigate(SAFETY_ROUTE)} />
    </View>
  );
}
