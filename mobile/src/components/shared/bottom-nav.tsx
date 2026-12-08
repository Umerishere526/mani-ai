// ABOUTME: The bar fixed at the bottom of the main screens: Home, Chat and Library in Avenir, the open one marked by
// ABOUTME: a thin underline (Phase 2 lookbook, Bottom Navigation). Get Help shows as a fourth tab only on its own screen.

import { Pressable, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { router, type Href } from 'expo-router';
import en from '@/dictionaries/en.json';
import { LIBRARY_TEXT } from '@/lib/library-palette';
import { cn } from '@/lib/utils';
import { Text } from './text';

export type MainTab = 'home' | 'chat' | 'library' | 'help';

const TABS: { tab: MainTab; href: Href; label: string }[] = [
  { tab: 'home', href: '/', label: en.nav.home },
  { tab: 'chat', href: '/chat', label: en.nav.chat },
  { tab: 'library', href: '/exercises', label: en.nav.library },
];

export interface BottomNavProps {
  active: MainTab;
  /** On a Library topic or player screen, the topic's colours for the active underline and the inactive labels; the
   * bar then turns transparent over the topic's background, with the Library's active label and divider colours. */
  topic?: { underline: string; inactive: string };
}

export function BottomNav({ active, topic }: BottomNavProps) {
  const insets = useSafeAreaInsets();
  const tabs = active === 'help' ? [...TABS, { tab: 'help' as const, href: '/get-help' as Href, label: en.nav.getHelp }] : TABS;
  const onTopic = topic !== undefined;

  return (
    <View
      className={cn('flex-row justify-around border-t px-6 pt-3', onTopic ? 'bg-transparent' : 'border-moss bg-primary-900')}
      style={{ paddingBottom: insets.bottom + 8, ...(onTopic ? { borderTopColor: LIBRARY_TEXT.divider } : null) }}
      accessibilityRole="tablist"
    >
      {tabs.map(({ tab, href, label }) => {
        const isActive = tab === active;
        return (
          <Pressable
            key={tab}
            onPress={() => {
              if (!isActive) router.navigate(href);
            }}
            className="items-center px-3"
            accessibilityRole="tab"
            accessibilityState={{ selected: isActive }}
            accessibilityLabel={label}
            hitSlop={8}
          >
            <Text
              className={cn('font-body text-[12px]', isActive ? 'text-pearl' : 'text-sage')}
              style={topic ? { color: isActive ? LIBRARY_TEXT.title : topic.inactive } : undefined}
            >
              {label}
            </Text>
            <View
              className={cn('mt-1 h-px w-full', isActive ? 'bg-pearl' : 'bg-transparent')}
              style={topic && isActive ? { backgroundColor: topic.underline } : undefined}
            />
          </Pressable>
        );
      })}
    </View>
  );
}
