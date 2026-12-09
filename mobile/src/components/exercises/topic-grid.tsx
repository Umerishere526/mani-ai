// ABOUTME: The ten Library topics in the lookbook's grid, two square capsules to a row (green on the left, blue on the
// ABOUTME: right), each with its exercise count.

import { View } from 'react-native';
import { inHomeOrder, pairs } from '@/lib/library';
import type { Topic } from '@/types/exercise';
import { TopicCapsule } from './topic-capsule';

export interface TopicGridProps {
  topics: Topic[];
  counts: Map<string, number>;
}

export function TopicGrid({ topics, counts }: TopicGridProps) {
  return (
    <View className="gap-3">
      {pairs(inHomeOrder(topics)).map((row) => (
        <View key={row[0]?.id ?? ''} className="flex-row gap-3">
          {row.map((topic) => (
            <TopicCapsule key={topic.id} topic={topic} count={counts.get(topic.id) ?? 0} />
          ))}
          {row.length === 1 ? <View className="flex-1" /> : null}
        </View>
      ))}
    </View>
  );
}
