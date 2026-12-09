// ABOUTME: A new chat before it has a conversation style, drawn as the chat itself: mani's greeting in its message
// ABOUTME: bubble, then the styles it offers as capsules in the onboarding ombre; tapping one starts the conversation.

import { ScrollView, View } from 'react-native';
import en from '@/dictionaries/en.json';
import { ladderShade } from '@/lib/onboarding/grid';
import type { StyleOption } from '@/types/chat-api';
import type { ConversationStyle, Message } from '@/types/chat';
import { AiDisclosure } from '@/components/shared';
import { CapsuleButton } from '@/components/onboarding';
import { MessageBubble } from './message-bubble';

export interface ConversationStylePickerProps {
  greeting: string;
  options: StyleOption[];
  defaultStyle?: ConversationStyle | null;
  onSelect: (style: ConversationStyle) => void;
}

export function ConversationStylePicker({ greeting, options, defaultStyle, onSelect }: ConversationStylePickerProps) {
  const message: Message = { id: 'opening-greeting', threadId: '', role: 'mani', content: greeting, createdAt: '' };

  // Laid out like the conversation that follows, so choosing a style reads as answering mani and the greeting stays put.
  return (
    <ScrollView className="flex-1" contentContainerClassName="grow py-2">
      <MessageBubble message={message} />
      <View className="mt-2 gap-3 px-4" accessibilityLabel={en.chat.styleOptionsLabel}>
        {options.map((option, index) => (
          <CapsuleButton
            key={option.style}
            shade={ladderShade(index, options.length)}
            label={option.label}
            detail={en.chat.styles[option.style].description}
            detailLines={2}
            selected={option.style === defaultStyle}
            onPress={() => onSelect(option.style)}
          />
        ))}
      </View>
      <AiDisclosure className="mt-4 self-center font-body text-[12px] text-sage" />
    </ScrollView>
  );
}
