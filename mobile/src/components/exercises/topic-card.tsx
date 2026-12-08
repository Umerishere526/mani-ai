// ABOUTME: One library topic as a card tinted in the topic's own colour — a glowing dot, the title, its blurb and its
// ABOUTME: featured exercise — that opens the topic's exercises.

import { router } from 'expo-router';
import { Pressable, StyleSheet, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { Text } from '@/components/shared';
import { topicColor } from '@/lib/tokens';
import type { Exercise, Topic } from '@/types/exercise';
import { FeaturedPill } from './featured-pill';

export interface TopicCardProps {
  topic: Topic;
  featured?: Exercise;
}

export function TopicCard({ topic, featured }: TopicCardProps) {
  const rgb = topicColor(topic.id);

  return (
    <View
      className="flex-1 overflow-hidden rounded-[22px] border px-[13px] pt-3.5 pb-[13px]"
      style={{ borderColor: `rgba(${rgb}, 0.45)` }}
    >
      <LinearGradient
        colors={[`rgba(${rgb}, 0.38)`, `rgba(${rgb}, 0.16)`]}
        start={{ x: 0.3, y: 0 }}
        end={{ x: 0.7, y: 1 }}
        style={StyleSheet.absoluteFill}
      />
      {/* The topic and the featured pill are sibling buttons, so a screen reader can reach each one. */}
      <Pressable
        onPress={() => router.push(`/exercises/${topic.id}`)}
        className="flex-1 active:opacity-80"
        accessibilityRole="button"
        accessibilityLabel={topic.title}
        accessibilityHint={topic.blurb}
      >
        <View
          className="mb-2.5 h-2.5 w-2.5 rounded-full"
          style={{
            backgroundColor: `rgb(${rgb})`,
            shadowColor: `rgb(${rgb})`,
            shadowOpacity: 0.9,
            shadowRadius: 6,
            shadowOffset: { width: 0, height: 0 },
          }}
        />
        <Text className="font-sans-medium text-base leading-5 text-pearl">{topic.title}</Text>
        <Text className="mt-1.5 text-[13px] leading-[18px] text-sage">{topic.blurb}</Text>
      </Pressable>
      {featured ? <FeaturedPill exercise={featured} /> : null}
    </View>
  );
}
