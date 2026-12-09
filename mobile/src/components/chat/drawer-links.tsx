// ABOUTME: The drawer's lower sections under a divider: Get in Touch, FAQ, Privacy Policy, Terms and Feedback, then
// ABOUTME: FOLLOW with the social networks. None has a destination yet, so each renders and does nothing.

import { StyleSheet, View } from 'react-native';
import en from '@/dictionaries/en.json';
import { Text } from '@/components/shared';
import { DrawerItem } from './drawer-item';

const SUPPORT = [en.drawer.getInTouch, en.drawer.faq, en.drawer.privacyPolicy, en.drawer.terms, en.drawer.feedback];
const FOLLOW = [en.drawer.instagram, en.drawer.tiktok, en.drawer.youtube, en.drawer.reddit];

const HAIRLINE = { height: StyleSheet.hairlineWidth } as const;

function Divider() {
  return <View className="mx-3 my-4 bg-pearl/20" style={HAIRLINE} />;
}

export function DrawerLinks() {
  return (
    <View>
      <Divider />
      {SUPPORT.map((label) => (
        <DrawerItem key={label} label={label} level="link" />
      ))}
      <Divider />
      <Text className="mb-1 mt-2 px-3 font-body text-[11px] uppercase tracking-[2px] text-stone">{en.drawer.follow}</Text>
      {FOLLOW.map((label) => (
        <DrawerItem key={label} label={label} level="link" />
      ))}
    </View>
  );
}
