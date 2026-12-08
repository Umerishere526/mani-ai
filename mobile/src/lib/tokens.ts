// ABOUTME: TypeScript mirror of the color/font tokens defined in src/global.css, for
// ABOUTME: values that can't be a className — gradient arrays, SVG strokes, library style props.

/**
 * Keep this in sync with the `@theme` block in src/global.css by hand — there is no
 * codegen step linking them. Prefer Tailwind classNames (`bg-primary-900`, `font-sans-bold`)
 * everywhere a className is possible; reach for these constants only where the API takes a
 * raw value instead of a class (expo-linear-gradient's `colors` prop, react-native-svg
 * `stroke`, Reanimated `interpolateColor` outputs, react-native-marked's `styles` prop).
 */
export const colors = {
  primary: {
    50: '#EEF5F1',
    100: '#D5E6DC',
    200: '#AECDBB',
    300: '#84B398',
    325: '#70A487',
    350: '#5D9576',
    375: '#4B8566',
    400: '#3A7556',
    500: '#2A6045',
    600: '#22553D',
    700: '#1A4A34',
    800: '#123A29',
    900: '#0E2E1E',
  },
  secondary: {
    50: '#FFFCF7',
    100: '#FFF9F0',
    200: '#FFF7E9',
    300: '#FFF5E5',
    400: '#FFF4E3',
    500: '#FFF4E1',
    600: '#F5E4CC',
    700: '#E6D1B3',
    800: '#D4BC99',
    900: '#C2A780',
  },
  pearl: '#F3EFE6',
  mist: '#C9CCC8',
  sage: '#B9C9BF',
  stone: '#9AA39F',
  ink: '#07080A',
  // The lookbook's tonal family around the primary green: deep edges, supporting green, the lighter tonal area
  // the glow lifts to, and the accent (moss) the spirit and ring are drawn in. A pressed capsule is the supporting green.
  deep: '#071B12',
  support: '#1B3D2B',
  tonal: '#2C503B',
  moss: '#47664E',
  pressed: '#1B3D2B',
  bg: {
    default: '#FAFAF8',
    card: '#FFFFFF',
    sidebar: '#1C1C1A',
    sidebarHover: '#2A2A28',
    userBubble: '#F0F0ED',
  },
  text: {
    default: '#1C1C1A',
    muted: '#6B6B68',
    light: '#9A9A96',
    inverse: '#FFFFFF',
  },
  border: {
    default: '#E8E8E4',
    sidebar: '#2A2A28',
  },
  accent: {
    default: '#2D5A4A',
    hover: '#3D7A6A',
    light: '#E8F2EE',
  },
  error: {
    default: '#C53030',
    light: '#FED7D7',
    dark: '#A02828',
  },
  success: {
    default: '#2D5A4A',
    light: '#E8F2EE',
  },
} as const;

export const radii = {
  none: 0,
  sm: 6,
  md: 10,
  lg: 16,
  xl: 24,
  full: 9999,
} as const;

export const fonts = {
  regular: 'Montserrat-Regular',
  medium: 'Montserrat-Medium',
  semibold: 'Montserrat-SemiBold',
  bold: 'Montserrat-Bold',
  serif: 'LibreBaskerville-Regular',
  body: 'Avenir',
} as const;

export type Colors = typeof colors;
export type Radii = typeof radii;
export type Fonts = typeof fonts;

/** The screen background: left-to-right brand green, darkest at 40% across. */
/** Each library topic's colour as `r, g, b`, for tints at different strengths; keyed by topic id. */
export const topicColors: Record<string, string> = {
  Anxiety: '79, 139, 255',
  Boundaries: '155, 107, 255',
  BuildingHabits: '242, 193, 78',
  EmotionalIntelligence: '46, 196, 182',
  LoveRelationships: '255, 92, 138',
  ManagingWorry: '127, 209, 255',
  Sleep: '120, 128, 220',
  Burnout: '255, 138, 76',
  Stress: '235, 87, 87',
  WorkplaceChallenges: '160, 200, 120',
};

/** A topic's colour, or the brand's light green for a topic without one. */
export function topicColor(topicId: string): string {
  return topicColors[topicId] ?? '132, 179, 152';
}
