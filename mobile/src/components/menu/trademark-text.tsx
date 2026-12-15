// ABOUTME: A line of text that names MANI™ with its trademark sign drawn small and raised to the top of the capitals,
// ABOUTME: as a superscript mark rather than a letter on the line; everything else about the text is the caller's.

import { Fragment } from 'react';
import { View } from 'react-native';
import { Text, type TextProps } from '@/components/shared';

const MARK = '™';
// A face's glyphs fill about 1.2 of its size, its ascent reaches about 0.95 of it above the baseline and its capitals
// 0.7, so the capitals' tops sit a quarter of the size under the top of the glyphs.
const GLYPH_BOX = 1.2;
const ABOVE_CAPITALS = 0.25;
// The sign, set solid (its line as tall as its size), has its top about this share of its size under its box's top.
const MARK_TOP = 0.15;

export interface TrademarkTextProps extends Omit<TextProps, 'children'> {
  text: string;
  /** The text's font size and line height, which set where its capitals' tops are. */
  textSize: number;
  lineHeight: number;
  /** The sign's font size, smaller than the text's. */
  markSize: number;
  /** The text's face and colour for the sign, which its raised box keeps from reaching it from the text. */
  markClassName: string;
}

export function TrademarkText({ text, textSize, lineHeight, markSize, markClassName, ...props }: TrademarkTextProps) {
  const parts = text.split(MARK);
  // iOS stands an inline box on the bottom of the line, so a box as tall as the line starts at its top; the sign is set
  // down from there to the capitals' tops, which a smaller sign set in the line itself (on the baseline) cannot reach.
  const capitalsTop = (lineHeight - textSize * GLYPH_BOX) / 2 + textSize * ABOVE_CAPITALS;
  const mark = (
    <View style={{ height: lineHeight, paddingTop: Math.max(0, capitalsTop - markSize * MARK_TOP) }}>
      <Text className={markClassName} style={{ fontSize: markSize, lineHeight: markSize }}>
        {MARK}
      </Text>
    </View>
  );
  return (
    <Text {...props}>
      {parts.map((part, index) => (
        <Fragment key={index}>
          {part}
          {index < parts.length - 1 ? mark : null}
        </Fragment>
      ))}
    </Text>
  );
}
