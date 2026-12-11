// ABOUTME: The Library's colours as the Phase 2 lookbook gives them per topic: the Library Home colour (palette B),
// ABOUTME: the topic background, each exercise type's capsule (also its player's background), dot and completion colours.

import type { FormationType } from './dot-formations';
import { colors } from './tokens';

/** Four monochromatic shades, lightest first. */
export type Shades = [string, string, string, string];

export interface TopicPalette {
  /** The topic's capsule on the Library Home, from the lookbook's "B · Refined palette" Library mockup and its swatch strip. */
  home: string;
  /** The topic screen's background. */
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
  /** Each exercise type's four shades its formation settles into at the end of an exercise. */
  completion: Record<FormationType, Shades>;
}

/** Colours every topic shares (lookbook, "Shared Screen Colors" and the topic screens' "Additional color specifications"). */
export const LIBRARY_TEXT = {
  title: '#F5F5EF',
  /** The topic screen's durations and inactive navigation. */
  muted: colors.muted,
  track: '#FFFFFF30',
  divider: '#FFFFFF22',
} as const;

const GREEN_DESCRIPTION = '#B3C8B9';
const BLUE_DESCRIPTION = '#B3C2D5';
const GREEN_TIMER = '#D0DDD3';
const BLUE_TIMER = '#D0DBE8';

function byType<T>(values: [T, T, T, T, T, T]): Record<FormationType, T> {
  const [breathing, meditation, visualization, insight, stories, movement] = values;
  return { breathing, meditation, visualization, insight, stories, movement };
}

function same<T>(value: T): Record<FormationType, T> {
  return byType([value, value, value, value, value, value]);
}

/** One value for Breathing, Meditation and Visualization, another for Insight, Stories and Movement. */
function split<T>(first: T, second: T): Record<FormationType, T> {
  return byType([first, first, first, second, second, second]);
}

/** Love & Relationships: the lookbook's second completion row (Insight, Stories, Movement) is cut off at the foot of
 * its table, so those four shades follow Stress's second row: two lighter steps of the type's dot colour, the dot
 * colour, then Breathing's dot colour. */
const LOVE_COMPLETION = split<Shades>(['#B9CCAD', '#9BB88E', '#83A27A', '#64865B'], ['#DAE4D4', '#C3D2B8', '#ABC19D', '#83A27A']);
const STRESS_COMPLETION = split<Shades>(['#C2D0B2', '#A0B38A', '#849B70', '#687F55'], ['#D5DFC8', '#BACBA7', '#A0B38A', '#849B70']);

export const TOPIC_PALETTES: Record<string, TopicPalette> = {
  Boundaries: {
    home: '#244835',
    background: '#16432B',
    capsules: byType(['#10351F', '#123A23', '#19482D', '#1D4D30', '#215335', '#255A39']),
    dots: same('#99CFAA'),
    accent: '#99CFAA',
    timer: GREEN_TIMER,
    description: GREEN_DESCRIPTION,
    playButton: '#16432B',
    completion: same<Shades>(['#BCE1C7', '#99CFAA', '#78BD90', '#5DAA77']),
  },
  Anxiety: {
    home: '#285652',
    background: '#101E36',
    capsules: byType(['#0B1528', '#0D192F', '#14243E', '#172944', '#1B2E4B', '#203552']),
    dots: same('#A4BFDF'),
    accent: '#A4BFDF',
    timer: BLUE_TIMER,
    description: BLUE_DESCRIPTION,
    playButton: '#101E36',
    completion: same<Shades>(['#D1E1F3', '#A4BFDF', '#7C9FC9', '#567EAD']),
  },
  BuildingHabits: {
    home: '#315A40',
    background: '#205837',
    capsules: byType(['#133521', '#163E27', '#19462C', '#1C4D30', '#286E45', '#25643F']),
    dots: same('#639474'),
    accent: '#639474',
    timer: GREEN_TIMER,
    description: GREEN_DESCRIPTION,
    playButton: '#205837',
    completion: same<Shades>(['#99CFAA', '#78BD90', '#639474', '#487B59']),
  },
  Burnout: {
    home: '#315E60',
    background: '#192C49',
    capsules: byType(['#112138', '#15263F', '#1D304D', '#203653', '#263C5B', '#2B4263']),
    dots: same('#ADC5E5'),
    accent: '#ADC5E5',
    timer: BLUE_TIMER,
    description: BLUE_DESCRIPTION,
    playButton: '#192C49',
    completion: same<Shades>(['#D6E4F5', '#ADC5E5', '#85A5D0', '#6086B8']),
  },
  LoveRelationships: {
    home: '#3C654B',
    background: '#2C6D45',
    capsules: byType(['#194A2C', '#205B35', '#27683D', '#32794A', '#388650', '#40935A']),
    dots: split('#83A27A', '#ABC19D'),
    accent: '#83A27A',
    timer: GREEN_TIMER,
    description: GREEN_DESCRIPTION,
    playButton: '#2C6D45',
    completion: LOVE_COMPLETION,
  },
  EmotionalIntelligence: {
    home: '#37676D',
    background: '#233C60',
    capsules: byType(['#182B48', '#1D3253', '#273F64', '#2B466D', '#304D75', '#35547D']),
    dots: same('#C1D4ED'),
    accent: '#C1D4ED',
    timer: BLUE_TIMER,
    description: BLUE_DESCRIPTION,
    playButton: '#233C60',
    completion: same<Shades>(['#E0EAF7', '#C1D4ED', '#98B5DA', '#7396C4']),
  },
  Stress: {
    home: '#477257',
    background: '#2C5F3F',
    capsules: byType(['#243E28', '#2C4C30', '#355A38', '#3E6840', '#487648', '#52844F']),
    dots: split('#849B70', '#A0B38A'),
    accent: '#A0B38A',
    timer: GREEN_TIMER,
    description: GREEN_DESCRIPTION,
    playButton: '#2C5F3F',
    completion: STRESS_COMPLETION,
  },
  ManagingWorry: {
    home: '#416F7D',
    background: '#304E77',
    capsules: byType(['#203957', '#264166', '#2B486E', '#34537D', '#395B86', '#40638F']),
    dots: same('#BCD1ED'),
    accent: '#BCD1ED',
    timer: BLUE_TIMER,
    description: BLUE_DESCRIPTION,
    playButton: '#304E77',
    completion: same<Shades>(['#DFEAF8', '#BCD1ED', '#94B2D9', '#7094C2']),
  },
  WorkplaceChallenges: {
    home: '#4F7B60',
    background: '#196457',
    capsules: byType(['#103D35', '#145044', '#175B4E', '#1B695A', '#207363', '#247C6B']),
    dots: same('#B0DED5'),
    accent: '#B0DED5',
    timer: GREEN_TIMER,
    description: '#B3C8C4',
    playButton: '#196457',
    completion: same<Shades>(['#D4EEE8', '#B0DED5', '#85C6B9', '#5DAA9B']),
  },
  Sleep: {
    home: '#4A788C',
    background: '#405F8D',
    capsules: byType(['#2D486F', '#34527B', '#3A5985', '#446493', '#496C9D', '#5073A5']),
    dots: same('#CADCF2'),
    accent: '#CADCF2',
    timer: BLUE_TIMER,
    description: BLUE_DESCRIPTION,
    playButton: '#405F8D',
    completion: same<Shades>(['#E5EDF9', '#CADCF2', '#A9C4E6', '#88A9D4']),
  },
};

/** A topic's palette; an unknown topic gets Boundaries', the first in the client's order. */
export function topicPalette(topicId: string): TopicPalette {
  return TOPIC_PALETTES[topicId] ?? TOPIC_PALETTES.Boundaries;
}
