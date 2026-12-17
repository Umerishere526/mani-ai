// ABOUTME: One of the personal focus screen's two questions laid out over the whole screen: a heading, an optional line
// ABOUTME: under it, a two-column grid of tiles shaded darker to lighter down the rows, an optional closing note, the action.

import type { ReactNode } from 'react';
import { View } from 'react-native';
import { BodyText, Heading, HeadingLine } from '@/components/onboarding';
import { SelectionGrid, type SelectionGridOption } from '@/components/onboarding/selection';
import { cn } from '@/lib/utils';

export interface FocusStageProps<T extends string> {
  title: string;
  intro?: string;
  options: readonly SelectionGridOption<T>[];
  selected: readonly T[];
  onPress: (value: T) => void;
  note?: string;
  /** The tiles' height per unit of width: the goal tiles are square, the control tiles a little wider than tall. */
  tileAspect: number;
  /** The stage's Continue, placed right after the grid and its note as the mockups place it. */
  action: ReactNode;
  /** The title and grid set a little higher, as Manasa placed the goal question (2026-12-16). */
  raised?: boolean;
}

const COLUMNS = 2;

export function FocusStage<T extends string>({ title, intro, options, selected, onPress, note, tileAspect, action, raised = false }: FocusStageProps<T>) {
  return (
    <View className="flex-1">
      <HeadingLine />
      {/* The intro sits a little apart from the title (Manasa, 2026-12-16). */}
      <View className={cn('gap-4', raised && '-mt-3.5')}>
        <Heading className="self-center text-center" style={{ maxWidth: 300 }}>
          {title}
        </Heading>
        {intro ? <BodyText className="text-center">{intro}</BodyText> : null}
      </View>
      {/* The grid centres its rows in this space, so a tall phone's spare room sits evenly above and below them. */}
      <View className={cn('min-h-0 flex-1', raised ? 'pb-9.5 pt-4' : 'py-6')}>
        <SelectionGrid options={options} selected={selected} onPress={onPress} shape="tile" columns={COLUMNS} shading="ladder" tileAspect={tileAspect} />
      </View>
      {/* The closing note a little above Continue (Manasa, 2026-12-16). */}
      {note ? <BodyText className="mb-12 self-center text-center" style={{ maxWidth: 290 }}>{note}</BodyText> : null}
      {action}
    </View>
  );
}
