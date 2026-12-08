// ABOUTME: The greeting screen shown before a chat has a conversation style: the backend's greeting in the heading
// ABOUTME: serif and the styles it offers (Directive, Supportive, Reflective) as capsules, which set Mani's tone.

import { ScrollView, View } from 'react-native';
import en from '@/dictionaries/en.json';
import type { StyleOption } from '@/types/chat-api';
import type { ConversationStyle } from '@/types/chat';
import { AiDisclosure } from '@/components/shared';
import { CapsuleButton, Heading } from '@/components/onboarding';

export interface ConversationStylePickerProps {
  greeting: string;
  options: StyleOption[];
  defaultStyle?: ConversationStyle | null;
  onSelect: (style: ConversationStyle) => void;
}

export function ConversationStylePicker({ greeting, options, defaultStyle, onSelect }: ConversationStylePickerProps) {
  return (
    <ScrollView className="flex-1" contentContainerClassName="grow items-center justify-center gap-8 px-6">
      <Heading level={2} className="text-center">
        {greeting}
      </Heading>

      <View className="w-full gap-3" accessibilityLabel={en.chat.styleOptionsLabel}>
        {options.map((option) => (
          <CapsuleButton
            key={option.style}
            label={en.chat.styles[option.style].label}
            detail={en.chat.styles[option.style].description}
            selected={option.style === defaultStyle}
            onPress={() => onSelect(option.style)}
          />
        ))}
      </View>

      <AiDisclosure className="font-body text-[12px] text-sage" />
    </ScrollView>
  );
}
