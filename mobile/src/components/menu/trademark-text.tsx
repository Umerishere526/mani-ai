// ABOUTME: A line of text that names MANI™ with its trademark sign drawn smaller than the words around it, so the sign
// ABOUTME: reads as a mark rather than a letter; everything else about the text is the caller's.

import { Fragment } from 'react';
import { Text as RNText } from 'react-native';
import { Text, type TextProps } from '@/components/shared';

const MARK = '™';

export interface TrademarkTextProps extends Omit<TextProps, 'children'> {
  text: string;
  /** The sign's font size, smaller than the text's; it keeps the text's face and colour. */
  markSize: number;
}

export function TrademarkText({ text, markSize, ...props }: TrademarkTextProps) {
  const parts = text.split(MARK);
  return (
    <Text {...props}>
      {parts.map((part, index) => (
        <Fragment key={index}>
          {part}
          {index < parts.length - 1 ? <RNText style={{ fontSize: markSize }}>{MARK}</RNText> : null}
        </Fragment>
      ))}
    </Text>
  );
}
