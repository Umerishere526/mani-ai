// ABOUTME: The message composer above the bottom nav: a multiline input in the tonal green with a pearl placeholder, the
// ABOUTME: send button at its right edge, and a return key that starts a line; Send alone sends.

import { forwardRef, useCallback, useImperativeHandle, useRef } from 'react';
import { View, type TextInputInstance } from 'react-native';
import { colors } from '@/lib/tokens';
import en from '@/dictionaries/en.json';
import { TextInput, SendButton } from '@/components/shared';

export interface ChatInputBarProps {
  value: string;
  onChangeText: (text: string) => void;
  onSend: () => void;
  placeholder?: string;
  /** No typing and no sending, as before a conversation style is chosen. */
  disabled?: boolean;
  /** Typing goes on but Send waits, as while mani is replying (Manasa, 2026-12-16). */
  sendDisabled?: boolean;
}

export interface ChatInputBarRef {
  focus: () => void;
}

export const ChatInputBar = forwardRef<ChatInputBarRef, ChatInputBarProps>(function ChatInputBar(
  { value, onChangeText, onSend, placeholder = en.chat.messagePlaceholder, disabled = false, sendDisabled = false },
  ref,
) {
  const inputRef = useRef<TextInputInstance>(null);
  const canSend = value.trim().length > 0 && !disabled && !sendDisabled;

  useImperativeHandle(ref, () => ({
    focus: () => inputRef.current?.focus(),
  }));

  const handleSubmit = useCallback(() => {
    if (canSend) onSend();
  }, [canSend, onSend]);

  return (
    // Lifted clear of the bottom nav, so the box does not sit on the screen's bottom edge (Manasa, 2026-12-12).
    <View className="px-4 pb-6 pt-2">
      <View className="flex-row rounded-3xl bg-tonal py-1.5 pl-5 pr-1.5">
        <TextInput
          ref={inputRef}
          className="max-h-37.5 min-h-9 flex-1 py-2 font-body text-[16px] text-pearl"
          value={value}
          onChangeText={onChangeText}
          placeholder={placeholder}
          placeholderTextColor={`${colors.pearl}99`}
          // The keyboard's return arrow, which starts a new line in the message (Manasa, 2026-12-16).
          returnKeyType="default"
          submitBehavior="newline"
          editable={!disabled}
          multiline
          keyboardAppearance="dark"
          accessibilityLabel={en.chat.messageInputLabel}
          accessibilityHint={en.chat.messageInputHint}
          style={{ textAlignVertical: 'center' }}
        />
        <View className="justify-end self-end pb-0.5">
          <SendButton onPress={handleSubmit} disabled={!canSend} filled={canSend} />
        </View>
      </View>
    </View>
  );
});
