// ABOUTME: Tests that a message's Markdown never loads a remote image: an image shows as its
// ABOUTME: description only, so nothing in a reply can make the app call an address unasked.

import { isValidElement, type ReactNode } from 'react';
import { Text as RNText } from 'react-native';
import { ScaledTextRenderer } from './scaled-text-renderer';

function textOf(node: ReactNode): unknown {
  return isValidElement<{ children?: unknown }>(node) && node.type === RNText ? node.props.children : undefined;
}

describe('ScaledTextRenderer images', () => {
  const renderer = new ScaledTextRenderer();

  it('shows an image as its description, with no image element', () => {
    expect(textOf(renderer.image('https://example.com/a.png?d=secret', 'a calm lake'))).toBe('a calm lake');
    expect(textOf(renderer.image('https://example.com/a.svg', 'a calm lake'))).toBe('a calm lake');
  });

  it('shows nothing for an image with no description', () => {
    expect(renderer.image('https://example.com/a.png', '')).toBeNull();
  });

  it('shows a linked image as its description', () => {
    expect(textOf(renderer.linkImage('https://example.com', 'https://example.com/a.png', 'a calm lake'))).toBe('a calm lake');
    expect(renderer.linkImage('https://example.com', 'https://example.com/a.png', '')).toBeNull();
  });
});
