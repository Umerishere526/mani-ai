// ABOUTME: One Library Home topic: a square capsule in the topic's own colour, its title centred and how many exercises
// ABOUTME: it holds, or "Coming soon" while it has none recorded, in the bottom-left corner; opens the topic's screen.

import { Link } from 'expo-router';
import { Pressable } from 'react-native';
import { Text } from '@/components/shared';
import { topicPalette } from '@/lib/library-palette';
import { fillTemplate } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import type { Topic } from '@/types/exercise';

export interface TopicCapsuleProps {
  topic: Topic;
}

export function TopicCapsule({ topic }: TopicCapsuleProps) {
  const count = topic.recordedCount;
  const countLabel = count === 0
    ? en.exercises.comingSoonItem
    : fillTemplate(count === 1 ? en.exercises.exerciseCount.one : en.exercises.exerciseCount.other, { count: String(count) });
  return (
    <Link href={{ pathname: '/exercises/[category]', params: { category: topic.id, title: topic.title } }} push asChild>
      <Pressable
        className="aspect-square flex-1 items-center justify-center rounded-[22px] px-5 active:opacity-85"
        style={{ backgroundColor: topicPalette(topic.id).home }}
        accessibilityRole="button"
        accessibilityLabel={`${topic.title}, ${countLabel}`}
        accessibilityHint={en.exercises.topicHint}
      >
        <Text className="text-center font-serif text-[16px] leading-[22px] text-pearl">{topic.title}</Text>
        <Text className="absolute bottom-3 left-3 font-body text-[10px] text-pearl/80">{countLabel}</Text>
      </Pressable>
    </Link>
  );
}
