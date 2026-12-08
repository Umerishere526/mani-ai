// ABOUTME: The single underlined line where a person types the name mani should use, in the gradient's light part: dark
// ABOUTME: green text over a thin rule, focused with the keyboard up once the screen has finished arriving.

import { useNavigation, type NativeStackNavigationProp } from 'expo-router';
import { useEffect, useRef } from 'react';
import type { TextInputInstance } from 'react-native';
import { TextInput } from '@/components/shared';
import { colors } from '@/lib/tokens';
import en from '@/dictionaries/en.json';

export interface NameFieldProps {
  value: string;
  onChangeText: (value: string) => void;
  onSubmitEditing: () => void;
}

// The backend caps a nickname at 40 characters (ProfileIn.nickname).
const NICKNAME_MAX_LENGTH = 40;

export function NameField({ value, onChangeText, onSubmitEditing }: NameFieldProps) {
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
      className="mt-16 min-h-[52px] border-b border-primary-900/50 py-2 font-body text-[20px] text-primary-900"
      value={value}
      onChangeText={onChangeText}
      onSubmitEditing={onSubmitEditing}
      placeholder={en.onboarding.name.placeholder}
      placeholderTextColor="rgba(14, 46, 30, 0.45)"
      selectionColor={colors.primary[900]}
      maxLength={NICKNAME_MAX_LENGTH}
      autoFocus
      autoComplete="nickname"
      returnKeyType="done"
      accessibilityLabel={en.onboarding.name.inputLabel}
    />
  );
}
