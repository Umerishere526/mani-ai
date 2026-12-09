// ABOUTME: The drawer's menu: Home, Start New Chat, Previous Chats folding the thread list, Library, Safety, Settings
// ABOUTME: folding its items, and Log Out, always in view. Settings items without a screen yet do nothing.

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
      <DrawerItem label={en.drawer.home} onPress={() => onNavigate('/')} />
      <DrawerItem label={en.drawer.startNewChat} onPress={onNewChat} />
      <DrawerGroup label={en.drawer.previousChats} accessibilityHint={en.drawer.previousChatsHint}>
        <ChatDrawerThreadList threads={threads} onThreadPress={onThreadPress} />
      </DrawerGroup>
      <DrawerItem label={en.drawer.library} onPress={() => onNavigate('/exercises')} />
      <DrawerItem label={en.drawer.safety} onPress={() => onNavigate(SAFETY_ROUTE)} />
      <DrawerGroup label={en.settings.title} accessibilityHint={en.drawer.settingsHint}>
        {SETTINGS.map(({ label, href }) => (
          <DrawerItem key={label} label={label} level="sub" onPress={href ? () => onNavigate(href) : undefined} />
        ))}
      </DrawerGroup>
      <DrawerItem label={en.settings.logOut} onPress={() => sessionManager.signOut()} />
    </View>
  );
}
