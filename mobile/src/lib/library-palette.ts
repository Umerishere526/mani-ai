// ABOUTME: The Library's colours per topic: its Library Home colour (the lookbook's palette B), and from that one colour
// ABOUTME: the topic screen's background, each exercise type's capsule (also its player's background), dots and four shades.

import { FORMATION_TYPES, type FormationType } from './dot-formations';
import { colors } from './tokens';

/** Four monochromatic shades, lightest first. */
export type Shades = [string, string, string, string];

export interface TopicPalette {
  /** The topic's capsule on the Library Home, from the lookbook's "B · Refined palette" Library mockup and its swatch strip. */
  home: string;
  /** The topic screen's background: the Home colour, so the topic opens on the colour that was tapped (Lolly, 2026-12-12). */
  background: string;
  /** Each exercise type's capsule on the topic screen, and the player's full-screen background for that type. */
  capsules: Record<FormationType, string>;
  /** Each exercise type's dot colour while its formation moves. */
  dots: Record<FormationType, string>;
  /** The topic's one colour for the player's progress bar fills and indicator and the active navigation underline. */
  accent: string;
  /** The player's playback timer and inactive bottom navigation. */
  timer: string;
  /** The exercise description on the player. */
  description: string;
  /** The play/pause button's background. */
  playButton: string;
  /** Each exercise type's four shades of the topic, lightest first, that its formation colours with while it plays and
   * settles into at the end of an exercise. */
  gradients: Record<FormationType, Shades>;
}

/** Colours every topic shares (lookbook, "Shared Screen Colors" and the topic screens' "Additional color specifications"). */
export const LIBRARY_TEXT = {
  title: '#F5F5EF',
  /** The topic screen's durations and inactive navigation. */
  muted: colors.muted,
  track: '#FFFFFF30',
  divider: '#FFFFFF22',
} as const;

type Hsl = [hue: number, saturation: number, lightness: number];

function toHsl(hex: string): Hsl {
  const [r, g, b] = [1, 3, 5].map((at) => parseInt(hex.slice(at, at + 2), 16) / 255);
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const lightness = (max + min) / 2;
  if (max === min) return [0, 0, lightness];
  const spread = max - min;
  const saturation = spread / (1 - Math.abs(2 * lightness - 1));
  const sector = max === r ? ((g - b) / spread) % 6 : max === g ? (b - r) / spread + 2 : (r - g) / spread + 4;
  return [(sector * 60 + 360) % 360, saturation, lightness];
}

function toHex([hue, saturation, lightness]: Hsl): string {
  const chroma = (1 - Math.abs(2 * lightness - 1)) * saturation;
  const channel = (offset: number) => {
    const k = (offset + hue / 30) % 12;
    const value = lightness - (chroma / 2) * Math.max(-1, Math.min(k - 3, 9 - k, 1));
    return Math.round(value * 255).toString(16).padStart(2, '0');
  };
  return `#${channel(0)}${channel(8)}${channel(4)}`.toUpperCase();
}

/** The Home colour at another lightness, keeping its hue; `saturation` overrides how strong the colour is. */
function shade(home: string, lightness: number, saturation?: number): string {
  const [hue, own] = toHsl(home);
  return toHex([hue, saturation ?? own, Math.min(1, Math.max(0, lightness))]);
}

/** How far each exercise type's capsule sits from the topic's colour in lightness, Breathing darkest and Movement
 * lightest: the steps between the lookbook's Boundaries capsules and its background, spread so no capsule sits close
 * to the background it is shown on (Manasa, 2026-12-16), and none lighter than the lookbook's lightest, so the dots
 * and shades stay clear on every capsule. */
const CAPSULE_STEPS = [-0.07, -0.045, 0.035, 0.05, 0.062, 0.074];
/** The dots' lightness and strength of colour, which the gradient shares: a pale tint of the topic's hue, seen
 * clearly on its darkest and its lightest capsule alike. */
const DOT_LIGHTNESS = 0.92;
const DOT_SATURATION = 0.42;
/** The gradient's four shades, lightest first: how far each sits from the topic's colour towards white. Far enough
 * apart to tell apart, as Manasa asked for the breathing rings (2026-12-12), and each still clear on every capsule. */
const GRADIENT_STEPS = [0.9, 0.78, 0.66, 0.54];
/** Stories' four shades, which its fills move through: further apart than the others' and stronger in colour towards
 * the darkest, so each fill is plain to see on the phone (Manasa, 2026-12-17), each still at least 2:1 on its capsule. */
const STORY_GRADIENT_STEPS = [0.97, 0.8, 0.64, 0.48];
const STORY_GRADIENT_SATURATION = [0.3, 0.45, 0.6, 0.7];

function same<T>(value: T): Record<FormationType, T> {
  return Object.fromEntries(FORMATION_TYPES.map((type) => [type, value])) as Record<FormationType, T>;
}

/** A topic's whole palette from its Library Home colour, so the Home capsule, the topic screen, its exercise capsules
 * and their players are one colour family. */
function paletteOf(home: string, tint: { timer: string; description: string }): TopicPalette {
  const lightness = toHsl(home)[2];
  const dot = shade(home, DOT_LIGHTNESS, DOT_SATURATION);
  const shades = (steps: number[], saturation: (at: number) => number) =>
    steps.map((step, at) => shade(home, lightness + (1 - lightness) * step, saturation(at))) as Shades;
  const capsules = Object.fromEntries(FORMATION_TYPES.map((type, at) => [type, shade(home, lightness + CAPSULE_STEPS[at])]));
  return {
    home,
    background: home,
    capsules: capsules as Record<FormationType, string>,
    dots: same(dot),
    accent: dot,
    timer: tint.timer,
    description: tint.description,
    playButton: home,
    gradients: {
      ...same(shades(GRADIENT_STEPS, () => DOT_SATURATION)),
      stories: shades(STORY_GRADIENT_STEPS, (at) => STORY_GRADIENT_SATURATION[at]),
    },
  };
}

/** The player's timer and description tints for the green topics and the blue ones (lookbook, "Shared Screen Colors"). */
const GREEN = { timer: '#D0DDD3', description: '#B3C8B9' };
const BLUE = { timer: '#D0DBE8', description: '#B3C2D5' };

export const TOPIC_PALETTES: Record<string, TopicPalette> = {
  Boundaries: paletteOf('#244835', GREEN),
  Anxiety: paletteOf('#285652', BLUE),
  BuildingHabits: paletteOf('#315A40', GREEN),
  Burnout: paletteOf('#315E60', BLUE),
  LoveRelationships: paletteOf('#3C654B', GREEN),
  EmotionalIntelligence: paletteOf('#37676D', BLUE),
  Stress: paletteOf('#477257', GREEN),
  ManagingWorry: paletteOf('#416F7D', BLUE),
  WorkplaceChallenges: paletteOf('#4F7B60', GREEN),
  Sleep: paletteOf('#4A788C', BLUE),
};

/** A topic's palette; an unknown topic gets Boundaries', the first in the client's order. */
export function topicPalette(topicId: string): TopicPalette {
  return Object.hasOwn(TOPIC_PALETTES, topicId) ? TOPIC_PALETTES[topicId] : TOPIC_PALETTES.Boundaries;
}
