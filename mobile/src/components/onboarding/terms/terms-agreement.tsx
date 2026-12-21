// ABOUTME: The small line naming the Terms & Conditions and Privacy Policy, both underlined as the lookbook draws
// ABOUTME: them, under I Accept and under the sign-up options. Neither opens anything yet: the documents have no address to link to.

import en from '@/dictionaries/en.json';
import { cn } from '@/lib/utils';
import { BodyText } from '../body-text';

export interface TermsAgreementProps {
  /** The words between the two document names; "and acknowledge our" unless the screen says otherwise. */
  middle?: string;
  className?: string;
}

export function TermsAgreement({ middle = en.onboarding.terms.agreeMiddle, className }: TermsAgreementProps) {
  return (
    <BodyText className={cn('text-center text-[12px] leading-[18px]', className)}>
      {en.onboarding.terms.agreePrefix}
      <BodyText className="text-[12px] leading-[18px] underline">{en.onboarding.terms.termsAndConditions}</BodyText>
      {middle}
      <BodyText className="text-[12px] leading-[18px] underline">{en.onboarding.terms.privacyPolicy}</BodyText>
      {en.onboarding.terms.agreeSuffix}
    </BodyText>
  );
}
