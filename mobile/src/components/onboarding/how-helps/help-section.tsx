// ABOUTME: One of the three ways mani helps, as the lookbook lays it out: a serif subheading over a line of body copy.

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
      <BodyText>{body}</BodyText>
    </View>
  );
}
