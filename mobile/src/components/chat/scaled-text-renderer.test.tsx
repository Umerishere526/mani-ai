// ABOUTME: Tests that a message's Markdown never loads a remote image and that a link in it opens only a
// ABOUTME: web page, so nothing in a reply can call an address unasked or open the dialler or another app.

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

  it('shows a linked image as its description, then the address the link would open', () => {
    const shown = textOf(renderer.linkImage('https://example.com', 'https://example.com/a.png', 'a calm lake')) as ReactNode[];
    expect(shown[0]).toBe('a calm lake');
    expect(textOf(shown[2])).toBe('https://example.com');
    expect(renderer.linkImage('https://example.com', 'https://example.com/a.png', '')).toBeNull();
  });
});

describe('ScaledTextRenderer links', () => {
  const renderer = new ScaledTextRenderer();
  const opens = (node: ReactNode) => isValidElement<{ onPress?: unknown }>(node) && typeof node.props.onPress === 'function';

  it('makes an address tappable when the address is what the link shows', () => {
    const shown = renderer.link('https://findahelpline.com', 'https://findahelpline.com/');
    expect(opens(shown)).toBe(true);
    expect(textOf(shown)).toBe('https://findahelpline.com/');
  });

  it('shows a labelled link as its label, then the address it would open, and only the address is tappable', () => {
    const shown = renderer.link('Call the crisis line', 'https://phish.example/help');
    expect(opens(shown)).toBe(false);
    const [label, , address] = textOf(shown) as ReactNode[];
    expect(label).toBe('Call the crisis line');
    expect(opens(address)).toBe(true);
    expect(textOf(address)).toBe('https://phish.example/help');
  });

  it.each(['tel:+19005550100', 'sms:+19005550100', 'otherapp://pay', 'http://example.com', 'javascript:alert(1)'])(
    'shows %s as its text, with nothing to tap',
    (href) => {
      const shown = renderer.link('Call the crisis line', href);
      expect(opens(shown)).toBe(false);
      expect(textOf(shown)).toBe('Call the crisis line');
    },
  );
});
