// ABOUTME: The single underlined line where a person types the name mani should use: no box, a thin pearl rule
// ABOUTME: beneath text in the body face, focused as soon as the screen opens.

import { TextInput } from '@/components/shared';
import en from '@/dictionaries/en.json';

export interface NameFieldProps {
  value: string;
  onChangeText: (value: string) => void;
  onSubmitEditing: () => void;
}

// The backend caps a nickname at 40 characters (ProfileIn.nickname).
const NICKNAME_MAX_LENGTH = 40;

export function NameField({ value, onChangeText, onSubmitEditing }: NameFieldProps) {
  return (
    <TextInput
      className="mt-10 min-h-[52px] border-b border-pearl/60 py-2 font-body text-[20px] text-pearl"
      value={value}
      onChangeText={onChangeText}
      onSubmitEditing={onSubmitEditing}
      placeholder={en.onboarding.name.placeholder}
      placeholderTextColor="rgba(243, 239, 230, 0.4)"
      maxLength={NICKNAME_MAX_LENGTH}
      autoFocus
      autoComplete="nickname"
      returnKeyType="done"
      accessibilityLabel={en.onboarding.name.inputLabel}
    />
  );
}
