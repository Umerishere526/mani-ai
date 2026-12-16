// ABOUTME: The app's top bar — hamburger, a back button or both and the "mani" wordmark on the left, Get Help and the
// ABOUTME: new-chat action (or custom right content) on the right. Get Help opens the Get Help screen.

import type { ReactNode } from 'react';
import { Pressable, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Feather } from '@react-native-vector-icons/feather';
import { Ionicons } from '@react-native-vector-icons/ionicons';
import { router, type Href } from 'expo-router';
import { colors } from '@/lib/tokens';
import { cn } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import { useDrawer } from '@/providers/drawer-provider';
import { GetHelpIcon } from './get-help-icon';
import { ScreenBackground } from './screen-background';
import { Text } from './text';
import { Wordmark } from './wordmark';

const GET_HELP_ROUTE = '/get-help' as Href;
/** The Get Help icon as tall as the label's capital letters, so the two share a top and a bottom (Manasa, muhammad). */
const GET_HELP_ICON = 13;
/** Lowers the label by the little its letters sit above the middle of their line, so they meet the icon exactly. */
const LABEL_ON_ICON = { transform: [{ translateY: 1 }] } as const;

export interface AppHeaderProps {
  /** Optional title to display in center, in place of the wordmark */
  title?: string;
  /** Show the wordmark beside the menu or back button (default: true); the exercise player leaves it out */
  showWordmark?: boolean;
  /** Show a back button instead of hamburger menu */
  showBack?: boolean;
  /** Keep the hamburger beside the back button, on the pages the menu opens (default: false) */
  showMenuWithBack?: boolean;
  /** Icon to use for back button (default: chevron-left) */
  backIcon?: 'chevron-left' | 'x';
  /** Called when the back button is pressed. No-ops if omitted. */
  onBack?: () => void;
  /** Show the new chat button (default: true) */
  showNewChat?: boolean;
  /** Custom right content instead of default buttons */
  rightContent?: ReactNode;
  /** Make the header background transparent */
  transparent?: boolean;
  /** Custom color for menu and edit icons */
  iconColor?: string;
  /** Called when the new-chat button is pressed */
  onNewChatPress?: () => void;
  /** Show bottom border (useful with transparent background) */
  showBorder?: boolean;
  /** Hide the default bottom border */
  hideBorder?: boolean;
  /** Position header absolutely over content */
  absolute?: boolean;
  /** Show Get Help (default: true); the Get Help screen leaves it out */
  showGetHelp?: boolean;
}

export function AppHeader({
  title,
  showWordmark = true,
  showBack = false,
  showMenuWithBack = false,
  backIcon = 'chevron-left',
  onBack,
  showNewChat = true,
  rightContent,
  transparent = false,
  iconColor = colors.pearl,
  onNewChatPress,
  showBorder = false,
  hideBorder = false,
  absolute = false,
  showGetHelp = true,
}: AppHeaderProps) {
  const insets = useSafeAreaInsets();
  const { openDrawer } = useDrawer();

  return (
    <View
      style={{ paddingTop: insets.top }}
      className={cn(
        'overflow-hidden border-b border-moss',
        transparent && 'border-b-0',
        showBorder && 'border-b border-moss',
        hideBorder && 'border-b-0',
        absolute && 'absolute left-0 right-0 top-0 z-10',
      )}
    >
      {transparent ? null : <ScreenBackground glow="upper" />}
      <View className="h-14 flex-row items-center justify-between px-2">
        <View className="flex-row items-center">
          {showBack ? (
            <Pressable onPress={onBack} className="p-2" accessibilityLabel={en.chat.goBackLabel} accessibilityRole="button" hitSlop={8}>
              <Feather name={backIcon} size={backIcon === 'x' ? 24 : 28} color={iconColor} />
            </Pressable>
          ) : null}
          {showBack && !showMenuWithBack ? null : (
            <Pressable onPress={openDrawer} className="p-2" accessibilityLabel={en.chat.openMenuLabel} accessibilityRole="button" hitSlop={8}>
              <Feather name="menu" size={24} color={iconColor} />
            </Pressable>
          )}
          {title || !showWordmark ? null : <Wordmark className="ml-2" />}
        </View>

        {title ? <Text className="mx-2 flex-1 text-center font-serif text-[17px] text-pearl">{title}</Text> : null}

        {rightContent ?? (
          <View className="flex-row items-center">
            {showGetHelp ? (
              <Pressable
                onPress={() => router.push(GET_HELP_ROUTE)}
                className="mx-1 h-[21px] flex-row items-center gap-1.5 rounded-full border border-pearl/30 px-3 active:opacity-60"
                hitSlop={8}
                accessibilityLabel={en.chat.getHelpLabel}
                accessibilityRole="button"
              >
                {/* A capsule as tall as the new-chat icon beside it, its top and bottom level with the icon's, so the bar reads as
                    one navigation row. */}
                <GetHelpIcon size={GET_HELP_ICON} color={iconColor} />
                <Text className="font-body text-[12px] leading-[16px]" style={[{ color: iconColor }, LABEL_ON_ICON]}>{en.chat.getHelp}</Text>
              </Pressable>
            ) : null}

            {showNewChat && (
              <Pressable
                onPress={onNewChatPress}
                className="items-center justify-center p-2"
                accessibilityLabel={en.chat.newConversationLabel}
                accessibilityRole="button"
                hitSlop={8}
              >
                <Ionicons name="create-outline" size={26} color={iconColor} />
              </Pressable>
            )}
          </View>
        )}
      </View>
    </View>
  );
}
