// ABOUTME: A line of text that names MANI™ with its trademark sign drawn small and raised to the top of the capitals,
// ABOUTME: as a superscript mark rather than a letter on the line; everything else about the text is the caller's.

import { Fragment } from 'react';
import { View } from 'react-native';
import { Text, type TextProps } from '@/components/shared';

const MARK = '™';
// How tall the text's capitals stand, as a share of its font size: the sign hangs from that height.
const CAP_HEIGHT = 0.72;

export interface TrademarkTextProps extends Omit<TextProps, 'children'> {
  text: string;
  /** The text's font size, which sets how high the sign is raised. */
  textSize: number;
  /** The sign's font size, smaller than the text's. */
  markSize: number;
  /** The text's face and colour for the sign, which its raised box keeps from reaching it from the text. */
  markClassName: string;
}

export function TrademarkText({ text, textSize, markSize, markClassName, ...props }: TrademarkTextProps) {
  const parts = text.split(MARK);
  // An inline box stands on the line's baseline; as tall as the capitals, with the sign at its top, it raises the sign
  // to their top, which a smaller sign set in the line itself (on the baseline) cannot reach.
  const mark = (
    <View style={{ height: textSize * CAP_HEIGHT }}>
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
