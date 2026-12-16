// ABOUTME: How the library is laid out: topics two to a row in the lookbook's order, a search over topic and exercise
// ABOUTME: titles, a topic's own exercises before those under each subcategory, each one's formation, and the way to the player.

import type { Exercise, ExerciseGroup, Topic } from '@/types/exercise';

/** The exercises that have a recording: one without is left out of every list, so no card says "Coming soon"; a topic
 * with none shows one "Coming soon" of its own (Manasa, 2026-12-12). */
export function recordedOnly(exercises: Exercise[]): Exercise[] {
  return exercises.filter((exercise) => exercise.recorded);
}

/** The player for an exercise, carrying its topic and type so the player takes their colours before it loads, and
 * its place among its topic's exercises of that type so its formation matches the one on the topic screen. */
export function playerRoute(exercise: Exercise, variant = 0) {
  return {
    pathname: '/exercises/player/[id]' as const,
    params: { id: exercise.id, topic: exercise.category, type: exercise.type ?? '', variant: String(variant) },
  };
}

/** Each exercise's place among those of its type before it in the list, keyed by id: 0 for the first of a type. */
export function typeVariants(exercises: Exercise[]): Map<string, number> {
  const seen = new Map<string, number>();
  const variants = new Map<string, number>();
  for (const exercise of exercises) {
    const type = exercise.type ?? '';
    const place = seen.get(type) ?? 0;
    variants.set(exercise.id, place);
    seen.set(type, place + 1);
  }
  return variants;
}

/** The lookbook's Library Home grid, row by row: the green topics down the left column, the blue down the right. */
const HOME_ORDER = [
  'Boundaries',
  'Anxiety',
  'BuildingHabits',
  'Burnout',
  'LoveRelationships',
  'EmotionalIntelligence',
  'Stress',
  'ManagingWorry',
  'WorkplaceChallenges',
  'Sleep',
];

/** Topics in the lookbook's grid order; any topic it does not place follows, in the order given. */
export function inHomeOrder(topics: Topic[]): Topic[] {
  const rank = (topic: Topic) => {
    const index = HOME_ORDER.indexOf(topic.id);
    return index === -1 ? HOME_ORDER.length : index;
  };
  return [...topics].sort((a, b) => rank(a) - rank(b));
}

/** Items two to a row, in order; an odd count leaves the last row with one. */
export function pairs<T>(items: T[]): T[][] {
  const rows: T[][] = [];
  for (let i = 0; i < items.length; i += 2) rows.push(items.slice(i, i + 2));
  return rows;
}

/** The order a topic lists its exercises by type (Manasa, 2026-12-16), as the catalog names the types. */
const TYPE_ORDER = ['breathing', 'meditation', 'visualization', 'story', 'insight', 'movement'];

/** `exercises` by type in TYPE_ORDER, any other type after them; those of one type keep the order they came in. */
export function inTypeOrder(exercises: Exercise[]): Exercise[] {
  const rank = (exercise: Exercise) => {
    const place = TYPE_ORDER.indexOf(exercise.type?.toLowerCase() ?? '');
    return place === -1 ? TYPE_ORDER.length : place;
  };
  return [...exercises].sort((a, b) => rank(a) - rank(b));
}

export function groupBySubcategory(exercises: Exercise[]): ExerciseGroup[] {
  const groups = new Map<string | null, Exercise[]>();
  for (const exercise of exercises) {
    groups.set(exercise.subcategory, [...(groups.get(exercise.subcategory) ?? []), exercise]);
  }
  return [...groups].map(([subcategory, grouped]) => ({ subcategory, exercises: grouped }));
}

export interface LibrarySearch {
  topics: Topic[];
  exercises: Exercise[];
}

/** The topics and exercises whose title contains the query, ignoring case; nothing for a blank query. The exercises
 * matching by their own title come first, then the matching topics' own exercises, each listed once (Manasa,
 * 2026-12-16: "Sleep" should surface Resting Pose). */
export function searchLibrary(query: string, topics: Topic[], exercises: Exercise[]): LibrarySearch {
  const needle = query.trim().toLowerCase();
  if (needle === '') return { topics: [], exercises: [] };
  const matches = (title: string) => title.toLowerCase().includes(needle);
  const matchedTopics = topics.filter((t) => matches(t.title));
  const topicIds = new Set(matchedTopics.map((t) => t.id));
  const byTitle = exercises.filter((e) => matches(e.title));
  const byTopic = exercises.filter((e) => topicIds.has(e.category) && !byTitle.includes(e));
  return { topics: matchedTopics, exercises: [...byTitle, ...byTopic] };
}

/** Each catalog exercise's place among its own topic's exercises of its type, keyed by id, as its topic screen
 * numbers it, so a card shown outside that screen draws the same formation. */
export function ownTopicVariants(catalog: Exercise[]): Map<string, number> {
  const byTopic = new Map<string, Exercise[]>();
  for (const exercise of catalog) byTopic.set(exercise.category, [...(byTopic.get(exercise.category) ?? []), exercise]);
  return new Map([...byTopic.values()].flatMap((own) => [...typeVariants(inTypeOrder(own))]));
}
