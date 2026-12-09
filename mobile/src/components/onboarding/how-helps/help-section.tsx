// ABOUTME: One of the three ways mani helps, as the lookbook lays it out: a serif subheading over a line of body copy
// ABOUTME: set a size up from the shared default, so the three sections carry the screen.

import { View } from 'react-native';
import { BodyText, Heading } from '@/components/onboarding';

export interface HelpSectionProps {
  title: string;
  body: string;
}

export function HelpSection({ title, body }: HelpSectionProps) {
  return (
    <View className="gap-2">
      <Heading level={2}>{title}</Heading>
      <BodyText className="text-[17px] leading-[26px]">{body}</BodyText>
    </View>
  );
}
