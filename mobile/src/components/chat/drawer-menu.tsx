// ABOUTME: The drawer's menu: Home, Start New Chat, Previous Chats folding the thread list, Library, Safety, Settings
// ABOUTME: opening the one page with every working control (Manasa, 2026-12-16), and Log Out, always in view.

import { View } from 'react-native';
import type { Href } from 'expo-router';
import en from '@/dictionaries/en.json';
import { sessionManager } from '@/lib/api';
import type { ThreadListItem } from '@/types/chat';
import { ChatDrawerThreadList } from './chat-drawer-thread-list';
import { DrawerGroup } from './drawer-group';
import { DrawerItem } from './drawer-item';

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
      <DrawerItem label={en.settings.title} onPress={() => onNavigate('/settings')} />
      <DrawerItem label={en.settings.logOut} onPress={() => sessionManager.signOut()} />
    </View>
  );
}
