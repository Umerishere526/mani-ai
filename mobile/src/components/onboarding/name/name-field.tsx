// ABOUTME: The underlined line where a person types the name mani should use, ivory on the gradient's accent green,
// ABOUTME: focused once the screen arrives; the keyboard's checkmark only puts the keyboard away (Manasa, 2026-12-16).

import { useNavigation, type NativeStackNavigationProp } from 'expo-router';
import { useEffect, useRef } from 'react';
import type { TextInputInstance } from 'react-native';
import { TextInput } from '@/components/shared';
import { colors } from '@/lib/tokens';
import en from '@/dictionaries/en.json';

export interface NameFieldProps {
  value: string;
  onChangeText: (value: string) => void;
}

// The backend caps a nickname at 40 characters (ProfileIn.nickname).
const NICKNAME_MAX_LENGTH = 40;

export function NameField({ value, onChangeText }: NameFieldProps) {
  const field = useRef<TextInputInstance>(null);
  const navigation = useNavigation<NativeStackNavigationProp<Record<string, undefined>>>();

  // iOS ignores a focus asked for while the screen is still fading in, so the keyboard is raised once it has arrived.
  useEffect(
    () =>
      navigation.addListener('transitionEnd', (event) => {
        if (!event?.data?.closing) field.current?.focus();
      }),
    [navigation],
  );

  return (
    <TextInput
      ref={field}
      className="min-h-[52px] border-b border-pearl/60 py-2 font-body text-[20px] text-pearl"
      value={value}
      onChangeText={onChangeText}
      placeholder={en.onboarding.name.placeholder}
      placeholderTextColor="rgba(243, 239, 230, 0.5)"
      selectionColor={colors.pearl}
      maxLength={NICKNAME_MAX_LENGTH}
      autoFocus
      autoComplete="nickname"
      returnKeyType="done"
      accessibilityLabel={en.onboarding.name.inputLabel}
    />
  );
}
