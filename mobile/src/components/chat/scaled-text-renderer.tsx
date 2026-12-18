// ABOUTME: react-native-marked renderer that caps font scaling on every text node it produces, since the library renders
// ABOUTME: via RN's own Text and so bypasses our Text wrapper's cap; an image is never loaded, and a link opens only the web address it shows.

import { Linking, Text as RNText, View, type TextStyle, type ViewStyle } from 'react-native';
import { Renderer } from 'react-native-marked';
import { isValidElement, type ReactNode } from 'react';
import { MAX_FONT_SIZE_MULTIPLIER } from '@/lib/font-scaling';

/** The words a rendered node shows, whatever elements they are wrapped in. */
function plainText(node: ReactNode): string {
  if (typeof node === 'string' || typeof node === 'number') return String(node);
  if (Array.isArray(node)) return node.map(plainText).join('');
  return isValidElement<{ children?: ReactNode }>(node) ? plainText(node.props.children) : '';
}

export class ScaledTextRenderer extends Renderer {
  private textKeyCounter = 0;

  private createTextNode(children: string | ReactNode[], styles?: TextStyle): ReactNode {
    return (
      <RNText
        key={`scaled-${this.textKeyCounter++}`}
        selectable
        maxFontSizeMultiplier={MAX_FONT_SIZE_MULTIPLIER}
        style={styles}
      >
        {children}
      </RNText>
    );
  }

  text(text: string | ReactNode[], styles?: TextStyle): ReactNode {
    return this.createTextNode(text, styles);
  }

  strong(children: string | ReactNode[], styles?: TextStyle): ReactNode {
    return this.createTextNode(children, styles);
  }

  em(children: string | ReactNode[], styles?: TextStyle): ReactNode {
    return this.createTextNode(children, styles);
  }

  del(children: string | ReactNode[], styles?: TextStyle): ReactNode {
    return this.createTextNode(children, styles);
  }

  codespan(text: string, styles?: TextStyle): ReactNode {
    return this.createTextNode(text, styles);
  }

  escape(text: string, styles?: TextStyle): ReactNode {
    return this.createTextNode(text, styles);
  }

  heading(text: string | ReactNode[], styles?: TextStyle): ReactNode {
    return this.createTextNode(text, styles);
  }

  html(text: string | ReactNode[], styles?: TextStyle): ReactNode {
    return this.createTextNode(text, styles);
  }

  br(): ReactNode {
    return this.createTextNode('\n', {});
  }

  // A reply's text can be steered by what the person was sent, so a link in it opens a web page and nothing else:
  // never the dialler, messages or another app. The numbers to call are the app's own buttons.
  // What is tapped is always the address itself, so a link cannot be labelled as something it is not: a label that
  // differs from its address is shown as text, with the address after it.
  link(children: string | ReactNode[], href: string, styles?: TextStyle): ReactNode {
    if (!/^https:\/\//i.test(href)) return this.createTextNode(children, styles);
    const address = (
      <RNText
        key={`scaled-link-${this.textKeyCounter++}`}
        selectable
        maxFontSizeMultiplier={MAX_FONT_SIZE_MULTIPLIER}
        accessibilityRole="link"
        style={styles}
        onPress={() => Linking.openURL(href).catch(() => undefined)}
      >
        {href}
      </RNText>
    );
    const label = plainText(children).trim();
    if (label === href || `${label}/` === href) return address;
    return this.createTextNode([...(typeof children === 'string' ? [children] : children), ' (', address, ')']);
  }

  // Loading an image calls its address with no tap, and a reply's text can be steered by what the person was sent.
  image(_uri: string, alt?: string): ReactNode {
    return alt ? this.createTextNode(alt) : null;
  }

  linkImage(href: string, _imageUrl: string, alt?: string): ReactNode {
    return alt ? this.link(alt, href) : null;
  }

  paragraph(children: ReactNode[], styles?: ViewStyle): ReactNode {
    return (
      <View key={`scaled-p-${this.textKeyCounter++}`} style={styles}>
        {children}
      </View>
    );
  }

  listItem(children: ReactNode[], styles?: ViewStyle): ReactNode {
    return (
      <View key={`scaled-li-${this.textKeyCounter++}`} style={styles}>
        {children}
      </View>
    );
  }

  blockquote(children: ReactNode[], styles?: ViewStyle): ReactNode {
    return (
      <View key={`scaled-bq-${this.textKeyCounter++}`} style={styles}>
        {children}
      </View>
    );
  }

  code(text: string, _language?: string, _containerStyle?: ViewStyle, textStyle?: TextStyle): ReactNode {
    return this.createTextNode(text, textStyle);
  }
}
