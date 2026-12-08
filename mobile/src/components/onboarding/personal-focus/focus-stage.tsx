// ABOUTME: One of the personal focus screen's two questions: a heading, an optional line under it, a two-column
// ABOUTME: grid of tiles shaded darker to lighter down the rows, and an optional closing note.

import { View } from 'react-native';
import { BodyText, Heading } from '@/components/onboarding';
import { SelectionGrid, type SelectionGridOption } from '@/components/onboarding/selection';

export interface FocusStageProps<T extends string> {
  title: string;
  intro?: string;
  options: readonly SelectionGridOption<T>[];
  selected: readonly T[];
  onPress: (value: T) => void;
  note?: string;
}

export function FocusStage<T extends string>({ title, intro, options, selected, onPress, note }: FocusStageProps<T>) {
  return (
    <View className="flex-1 gap-6">
      <View className="gap-3">
        <Heading className="text-center">{title}</Heading>
        {intro ? <BodyText className="text-center">{intro}</BodyText> : null}
      </View>
      <SelectionGrid options={options} selected={selected} onPress={onPress} shape="tile" columns={2} shading="ladder" />
      {note ? <BodyText className="text-center">{note}</BodyText> : null}
    </View>
  );
}
