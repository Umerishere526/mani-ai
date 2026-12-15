// ABOUTME: The drawer's lower sections under a divider: FAQ, Privacy Policy, Terms and Feedback, each opening its page,
// ABOUTME: and Contact MANI, opening an email; then FOLLOW with the social networks, which have no destination yet.

import { StyleSheet, View } from 'react-native';
import type { Href } from 'expo-router';
import en from '@/dictionaries/en.json';
import { contactMani } from '@/lib/contact-mani';
import { Text } from '@/components/shared';
import { DrawerItem } from './drawer-item';

const SUPPORT: { label: string; href: Href }[] = [
  { label: en.drawer.faq, href: '/faq' },
  { label: en.drawer.privacyPolicy, href: '/privacy' },
  { label: en.drawer.terms, href: '/terms' },
  { label: en.drawer.feedback, href: '/feedback' },
];
const FOLLOW = [en.drawer.instagram, en.drawer.tiktok, en.drawer.youtube, en.drawer.reddit];

const HAIRLINE = { height: StyleSheet.hairlineWidth } as const;

function Divider() {
  return <View className="mx-3 my-4 bg-pearl/20" style={HAIRLINE} />;
}

export interface DrawerLinksProps {
  onNavigate: (href: Href) => void;
}

export function DrawerLinks({ onNavigate }: DrawerLinksProps) {
  return (
    <View>
      <Divider />
      {SUPPORT.map(({ label, href }) => (
        <DrawerItem key={label} label={label} level="link" onPress={() => onNavigate(href)} />
      ))}
      <DrawerItem label={en.drawer.contactMani} level="link" onPress={contactMani} />
      <Divider />
      <Text className="mb-1 mt-2 px-3 font-body text-[11px] uppercase tracking-[2px] text-stone">{en.drawer.follow}</Text>
      {FOLLOW.map((label) => (
        <DrawerItem key={label} label={label} level="link" />
      ))}
    </View>
  );
}
