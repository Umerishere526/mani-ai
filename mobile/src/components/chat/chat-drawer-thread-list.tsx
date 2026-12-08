// ABOUTME: The conversation history under the drawer's Previous Chats, one row per thread beneath Today, Yesterday
// ABOUTME: and Older labels, set in from the menu; a note when there are none yet.

import { View } from 'react-native';
import type { ThreadListItem } from '@/types/chat';
import { fillTemplate, groupThreadsByDate } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import { Text } from '@/components/shared';
import { DrawerItem } from './drawer-item';

export interface ChatDrawerThreadListProps {
  threads: ThreadListItem[];
  onThreadPress: (threadId: string) => void;
}

export function ChatDrawerThreadList({ threads, onThreadPress }: ChatDrawerThreadListProps) {
  if (threads.length === 0) {
    return <Text className="py-2 pl-5 font-body text-[13px] text-stone">{en.drawer.noChats}</Text>;
  }

  return (
    <View>
      {groupThreadsByDate(threads).map((row) => {
        if (row.type === 'header') {
          return (
            <Text key={`header-${row.group}`} className="mb-1 mt-2 pl-5 font-body text-[11px] uppercase tracking-[2px] text-stone">
              {en.chat.dateGroups[row.group]}
            </Text>
          );
        }
        const title = row.thread.title ?? en.chat.newConversationFallbackTitle;
        return (
          <DrawerItem
            key={row.thread.id}
            label={title}
            indent
            onPress={() => onThreadPress(row.thread.id)}
            accessibilityHint={fillTemplate(en.chat.threadLabel, { title })}
          />
        );
      })}
    </View>
  );
}
