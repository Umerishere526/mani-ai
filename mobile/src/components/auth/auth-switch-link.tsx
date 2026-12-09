// ABOUTME: The body line under the sign-in and sign-up forms that offers the other way in: a prompt and, on the
// ABOUTME: same line, the underlined link to it.

import { BodyText } from '@/components/onboarding';

export interface AuthSwitchLinkProps {
  prompt: string;
  linkLabel: string;
  onPress: () => void;
}

export function AuthSwitchLink({ prompt, linkLabel, onPress }: AuthSwitchLinkProps) {
  return (
    <BodyText className="text-center">
      {prompt}{' '}
      <BodyText className="text-pearl underline" accessibilityRole="link" onPress={onPress}>
        {linkLabel}
      </BodyText>
    </BodyText>
  );
}
