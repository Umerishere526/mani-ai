// ABOUTME: What a chat screen shows when it could not read from the backend: a short line and a Try again button,
// ABOUTME: so a failed load never looks like an endless spinner.

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { BodyText, CapsuleButton } from '@/components/onboarding';

export interface LoadFailedProps {
  onRetry: () => void;
}

export function LoadFailed({ onRetry }: LoadFailedProps) {
  return (
    <View className="flex-1 items-center justify-center gap-4 px-6">
      <BodyText className="text-center">{en.common.error}</BodyText>
      <CapsuleButton label={en.common.retry} onPress={onRetry} />
    </View>
  );
}
