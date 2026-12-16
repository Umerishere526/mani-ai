// ABOUTME: The drawer's lower sections under a divider: FAQ, Privacy Policy, Terms and Feedback, each opening its page,
// ABOUTME: and Contact MANI, opening an email; then FOLLOW with MANI's social profiles, each with its logo.

import { Linking, StyleSheet, View } from 'react-native';
import { Ionicons } from '@react-native-vector-icons/ionicons';
import type { Href } from 'expo-router';
import en from '@/dictionaries/en.json';
import { contactMani } from '@/lib/contact-mani';
import { colors } from '@/lib/tokens';
import { Text } from '@/components/shared';
import { DrawerItem } from './drawer-item';

const SUPPORT: { label: string; href: Href }[] = [
  { label: en.drawer.faq, href: '/faq' },
  { label: en.drawer.privacyPolicy, href: '/privacy' },
  { label: en.drawer.terms, href: '/terms' },
  { label: en.drawer.feedback, href: '/feedback' },
];
// MANI's official profiles (Manasa, 2026-12-16). YouTube and Reddit join once she sends theirs, so no row leads nowhere.
const FOLLOW: { label: string; icon: 'logo-instagram' | 'logo-tiktok'; url: string }[] = [
  { label: en.drawer.instagram, icon: 'logo-instagram', url: 'https://www.instagram.com/mymani.ai/' },
  { label: en.drawer.tiktok, icon: 'logo-tiktok', url: 'https://www.tiktok.com/@mymani.ai' },
];
// The logos in the links' own quieter ivory.
const LOGO_COLOR = colors.pearl;
const LOGO_STYLE = { opacity: 0.75 } as const;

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
      {FOLLOW.map(({ label, icon, url }) => (
        <DrawerItem
          key={label}
          label={label}
          level="link"
          leading={<Ionicons name={icon} size={18} color={LOGO_COLOR} style={LOGO_STYLE} />}
          // The profile opens in its app when installed, otherwise in the browser.
          onPress={() => Linking.openURL(url).catch(() => undefined)}
        />
      ))}
    </View>
  );
}
