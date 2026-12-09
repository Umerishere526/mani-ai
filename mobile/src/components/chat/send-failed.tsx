// ABOUTME: Under a message that did not send: the backend's reason (or a plain one when the network failed) and a
// ABOUTME: Try again button that resends it, unless the chat is paused.

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { BodyText, CapsuleButton } from '@/components/onboarding';

export interface SendFailedProps {
  error: string | null;
  onRetry?: () => void;
}

export function SendFailed({ error, onRetry }: SendFailedProps) {
  return (
    <View className="items-end gap-2 px-4 py-2" accessibilityLiveRegion="polite">
      <BodyText className="text-right text-[12px] leading-[18px]">{error ?? en.chat.sendFailed}</BodyText>
      {onRetry ? <CapsuleButton label={en.common.retry} onPress={onRetry} accessibilityLabel={en.chat.retrySendLabel} className="py-2.5" /> : null}
    </View>
  );
}
