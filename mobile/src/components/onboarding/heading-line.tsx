// ABOUTME: The space between the top bar and an onboarding screen's heading, so every screen's content starts on the same
// ABOUTME: line as the person goes page to page; it gives way only on a phone too short for the screen's content.

import { View } from 'react-native';

/** How far below the top bar a screen's heading starts: where the name screen's sits. */
const HEADING_LINE = 64;

export function HeadingLine() {
  return <View style={{ height: HEADING_LINE, flexShrink: 1 }} />;
}
