// ABOUTME: A page the menu opens (FAQ, Privacy Policy, Terms and Conditions, Feedback): solid mani green, a back
// ABOUTME: button and the menu, the page's title in the heading serif, then its text and anything else it shows.

import type { ReactNode } from 'react';
import { router } from 'expo-router';
import { ScrollView, View } from 'react-native';
import { AppHeader, Text } from '@/components/shared';

export interface MenuPageProps {
  title: string;
  /** The page's text under its title; a page that lays out its own (the FAQ) leaves it out. */
  body?: string;
  children?: ReactNode;
}

export function MenuPage({ title, body, children }: MenuPageProps) {
  return (
    <View className="flex-1 bg-primary-900">
      <AppHeader showBack showMenuWithBack transparent onBack={() => router.back()} />
      <ScrollView className="flex-1 px-5 pt-10" contentContainerStyle={{ paddingBottom: 28 }}>
        <Text className="font-serif text-[26px] leading-[34px] text-pearl" accessibilityRole="header">
          {title}
        </Text>
        {body ? <Text className="mt-4 font-body text-[14px] leading-[21px] text-sage">{body}</Text> : null}
        {children}
      </ScrollView>
    </View>
  );
}
