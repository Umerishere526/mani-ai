// ABOUTME: Lays out a screen's choices as rows of circles or tiles with the lookbook's breathing room, sized to fit the
// ABOUTME: space the grid has, outlined or shaded darker to lighter down the rows, and reports each tap by value.

import { useState } from 'react';
import { useWindowDimensions, View } from 'react-native';
import { ladderShade, optionWidth, TILE_ASPECT } from '@/lib/onboarding/grid';
import { SelectionCircle } from './selection-circle';
import { SelectionTile } from './selection-tile';

export interface SelectionGridOption<T extends string> {
  value: T;
  label: string;
}

export interface SelectionGridProps<T extends string> {
  options: readonly SelectionGridOption<T>[];
  selected: readonly T[];
  onPress: (value: T) => void;
  shape: 'circle' | 'tile';
  columns: 2 | 3;
  /** Outlined translucent options, or the tonal ladder from the supporting green at the top to moss at the bottom. */
  shading?: 'outline' | 'ladder';
  /** A tile's height as a share of its width; circles are always round. */
  tileAspect?: number;
}

/** The space between options and rows: a little breathing room, so the circles never touch and never drift apart. */
const GAP: Record<SelectionGridProps<string>['shape'], number> = { circle: 10, tile: 10 };

function rowsOf<T>(items: readonly T[], size: number): T[][] {
  const rows: T[][] = [];
  for (let start = 0; start < items.length; start += size) rows.push(items.slice(start, start + size));
  return rows;
}

export function SelectionGrid<T extends string>({
  options,
  selected,
  onPress,
  shape,
  columns,
  shading = 'outline',
  tileAspect = TILE_ASPECT,
}: SelectionGridProps<T>) {
  const rows = rowsOf(options, columns);
  const gap = GAP[shape];
  const { width } = useWindowDimensions();
  // The grid takes the rest of the screen and measures it, so the options shrink until every row fits; room left over
  // falls evenly above and below the rows.
  const [height, setHeight] = useState<number | null>(null);
  const fit = height === null ? undefined : { height, rows: rows.length, aspect: shape === 'circle' ? 1 : tileAspect };
  const size = optionWidth(width, columns, gap, fit);

  return (
    <View className="flex-1 justify-center" onLayout={(event) => setHeight(event.nativeEvent.layout.height)}>
      <View className="self-center" style={{ gap }}>
        {rows.map((row, rowIndex) => (
          <View key={row[0]?.value} className={columns === 2 ? 'flex-row justify-center' : 'flex-row'} style={{ gap }}>
            {row.map((option) => {
              const props = {
                label: option.label,
                selected: selected.includes(option.value),
                size,
                shade: shading === 'ladder' ? ladderShade(rowIndex, rows.length) : undefined,
                onPress: () => onPress(option.value),
              };
              return shape === 'circle' ? (
                <SelectionCircle key={option.value} {...props} />
              ) : (
                <SelectionTile key={option.value} {...props} aspect={tileAspect} />
              );
            })}
          </View>
        ))}
      </View>
    </View>
  );
}
