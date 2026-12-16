// ABOUTME: The navigation drawer that slides in from AppHeader's menu button: the wordmark and a close ×, then the
// ABOUTME: menu (Home and settings, chat, the library, safety) and the support and social links beneath a divider.

import { useEffect } from 'react';
import { Pressable, ScrollView, useWindowDimensions, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Ionicons } from '@react-native-vector-icons/ionicons';
import type { Href } from 'expo-router';
import Animated, { useSharedValue, useAnimatedStyle, withTiming, Easing } from 'react-native-reanimated';
import { colors } from '@/lib/tokens';
import { ANIMATION_TIMINGS } from '@/lib/animation-timings';
import en from '@/dictionaries/en.json';
import type { ThreadListItem } from '@/types/chat';
import { Wordmark } from '@/components/shared';
import { DrawerLinks } from './drawer-links';
import { DrawerMenu } from './drawer-menu';

const DRAWER_WIDTH_RATIO = 0.85;

export interface ChatDrawerProps {
  visible: boolean;
  threads: ThreadListItem[];
  onClose: () => void;
  onNewChat: () => void;
  onNavigate: (href: Href) => void;
  onThreadPress: (threadId: string) => void;
}

export function ChatDrawer({ visible, threads, onClose, onNewChat, onNavigate, onThreadPress }: ChatDrawerProps) {
  const insets = useSafeAreaInsets();
  const { width: screenWidth } = useWindowDimensions();
  // A whole-point width, so the closed drawer's right border sits fully off screen.
  const drawerWidth = Math.round(screenWidth * DRAWER_WIDTH_RATIO);

  const slide = useSharedValue(0);
  const overlay = useSharedValue(0);

  useEffect(() => {
    const easing = visible ? Easing.out(Easing.quad) : Easing.in(Easing.quad);
    slide.set(withTiming(visible ? 1 : 0, { duration: visible ? ANIMATION_TIMINGS.DRAWER_SLIDE_IN : ANIMATION_TIMINGS.DRAWER_SLIDE_OUT, easing }));
    overlay.set(withTiming(visible ? 1 : 0, { duration: visible ? ANIMATION_TIMINGS.DRAWER_OVERLAY_IN : ANIMATION_TIMINGS.DRAWER_SLIDE_OUT, easing }));
  }, [visible, slide, overlay]);

  const overlayStyle = useAnimatedStyle(() => ({ opacity: overlay.get() * 0.5 }));
  const drawerStyle = useAnimatedStyle(() => ({ transform: [{ translateX: (slide.get() - 1) * drawerWidth }] }));

  // The drawer closes first, so the screen behind it changes once the slide is out of the way.
  const afterClose = (action: () => void) => {
    onClose();
    setTimeout(action, ANIMATION_TIMINGS.DRAWER_NAVIGATION_DELAY);
  };

  return (
    <View className="absolute inset-0" pointerEvents={visible ? 'auto' : 'none'} aria-hidden={!visible}>
      <Animated.View className="absolute inset-0 bg-deep" style={overlayStyle}>
        <Pressable className="absolute inset-0" onPress={onClose} accessibilityRole="button" accessibilityLabel={en.drawer.closeLabel} />
      </Animated.View>

      <Animated.View
        className="absolute bottom-0 left-0 top-0 border-r border-pearl/10 bg-primary-900"
        style={[{ width: drawerWidth, paddingTop: insets.top + 8 }, drawerStyle]}
      >
        <View className="h-14 flex-row items-center justify-between pl-6 pr-3">
          <Wordmark />
          <Pressable onPress={onClose} className="h-11 w-11 items-center justify-center" accessibilityLabel={en.drawer.closeLabel} accessibilityRole="button" hitSlop={8}>
            <Ionicons name="close" size={22} color={colors.pearl} />
          </Pressable>
        </View>

        {/* The menu starts a little below the logo, and the links sit lower, so a tall phone's spare room is shared
            between them rather than left as one gap at the bottom. */}
        <ScrollView className="flex-1" contentContainerClassName="grow px-3 pt-6" contentContainerStyle={{ paddingBottom: insets.bottom + 24 }} showsVerticalScrollIndicator={false}>
          <DrawerMenu
            threads={threads}
            onNewChat={() => afterClose(onNewChat)}
            onNavigate={(href) => afterClose(() => onNavigate(href))}
            onThreadPress={(threadId) => afterClose(() => onThreadPress(threadId))}
          />
          <View className="min-h-4" style={{ flex: 1, maxHeight: 120 }} />
          <DrawerLinks onNavigate={(href) => afterClose(() => onNavigate(href))} />
        </ScrollView>
      </Animated.View>
    </View>
  );
}
