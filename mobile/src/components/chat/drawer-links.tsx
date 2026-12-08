// ABOUTME: The drawer's lower sections under a divider: Get in Touch, FAQ, Privacy Policy, Terms and Feedback, then
// ABOUTME: FOLLOW with the social networks. None has a destination yet, so each renders and does nothing.

import { View } from 'react-native';
import en from '@/dictionaries/en.json';
import { Text } from '@/components/shared';
import { DrawerItem } from './drawer-item';

const SUPPORT = [en.drawer.getInTouch, en.drawer.faq, en.drawer.privacyPolicy, en.drawer.terms, en.drawer.feedback];
const FOLLOW = [en.drawer.instagram, en.drawer.tiktok, en.drawer.youtube, en.drawer.reddit];

function Divider() {
  return <View className="my-3 h-px bg-pearl/30" />;
}

export function DrawerLinks() {
  return (
    <View>
      <Divider />
      {SUPPORT.map((label) => (
        <DrawerItem key={label} label={label} />
      ))}
      <Divider />
      <Text className="mb-1 mt-2 font-body text-[11px] uppercase tracking-[2px] text-pearl">{en.drawer.follow}</Text>
      {FOLLOW.map((label) => (
        <DrawerItem key={label} label={label} />
      ))}
    </View>
  );
}
