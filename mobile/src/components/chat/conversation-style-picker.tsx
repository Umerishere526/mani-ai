// ABOUTME: A new chat before it has a conversation style, drawn as the chat itself: mani's greeting a size larger than
// ABOUTME: its messages, then the styles it offers as small capsules in the onboarding ombre; tapping one starts it.

import { ScrollView, View } from 'react-native';
import en from '@/dictionaries/en.json';
import { ladderShade } from '@/lib/onboarding/grid';
import { fillTemplate } from '@/lib/utils';
import type { StyleOption } from '@/types/chat-api';
import type { ConversationStyle } from '@/types/chat';
import { AiDisclosure, Text } from '@/components/shared';
import { CapsuleButton } from '@/components/onboarding';

export interface ConversationStylePickerProps {
  greeting: string;
  options: StyleOption[];
  defaultStyle?: ConversationStyle | null;
  onSelect: (style: ConversationStyle) => void;
}

export function ConversationStylePicker({ greeting, options, defaultStyle, onSelect }: ConversationStylePickerProps) {
  // Laid out like the conversation that follows, so choosing a style reads as answering mani and the greeting stays put;
  // the greeting a size larger and the capsules smaller (Manasa), set a little below the greeting (muhammad); the
  // greeting only a little larger than the messages, so the change of size is subtle (Manasa, 2026-12-16).
  return (
    <ScrollView className="flex-1" contentContainerClassName="grow py-2">
      <Text
        className="mb-2 mt-6 px-4 font-body text-[17px] leading-[24px] text-pearl"
        accessibilityLabel={fillTemplate(en.chat.maniMessageLabel, { message: greeting })}
      >
        {greeting}
      </Text>
      <View className="mt-8 gap-2.5 px-4" accessibilityLabel={en.chat.styleOptionsLabel}>
        {options.map((option, index) => (
          <CapsuleButton
            key={option.style}
            shade={ladderShade(index, options.length)}
            label={option.label}
            detail={en.chat.styles[option.style].description}
            className="py-2.5"
            labelClassName="text-[15px]"
            detailClassName="text-[12px]"
            selected={option.style === defaultStyle}
            onPress={() => onSelect(option.style)}
          />
        ))}
      </View>
      <AiDisclosure className="mt-7 self-center font-body text-[12px] text-sage" />
    </ScrollView>
  );
}
