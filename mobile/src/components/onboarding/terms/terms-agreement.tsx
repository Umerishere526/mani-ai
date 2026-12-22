// ABOUTME: The small line naming the Terms & Conditions and Privacy Policy, both underlined as the lookbook draws
// ABOUTME: them, under I Accept and under the sign-up options. Each name opens its document once it has a public address.

import { Linking } from 'react-native';
import en from '@/dictionaries/en.json';
import { useDocuments } from '@/hooks/useDocuments';
import { cn } from '@/lib/utils';
import { BodyText } from '../body-text';

export interface TermsAgreementProps {
  /** The words between the two document names; "and acknowledge our" unless the screen says otherwise. */
  middle?: string;
  className?: string;
}

export function TermsAgreement({ middle = en.onboarding.terms.agreeMiddle, className }: TermsAgreementProps) {
  const documents = useDocuments();
  const name = (document: 'terms' | 'privacy', label: string) => {
    const url = documents.find((found) => found.document === document)?.url;
    return (
      <BodyText
        className="text-[12px] leading-[18px] underline"
        accessibilityRole={url ? 'link' : undefined}
        onPress={url ? () => Linking.openURL(url).catch(() => undefined) : undefined}
      >
        {label}
      </BodyText>
    );
  };

  return (
    <BodyText className={cn('text-center text-[12px] leading-[18px]', className)}>
      {en.onboarding.terms.agreePrefix}
      {name('terms', en.onboarding.terms.termsAndConditions)}
      {middle}
      {name('privacy', en.onboarding.terms.privacyPolicy)}
      {en.onboarding.terms.agreeSuffix}
    </BodyText>
  );
}
