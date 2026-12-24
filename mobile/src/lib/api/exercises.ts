// ABOUTME: The library routes — topics with their blurbs, the recorded exercises of the catalog, one topic's and the home
// ABOUTME: screen's, and one exercise, each mapped to the screens' shapes — and the person's thumbs up or down on an exercise.

import type { ExerciseOut, TopicOut } from '@/types/api';
import type { Exercise, ExerciseRating, Topic } from '@/types/exercise';
import { recordedOnly } from '@/lib/library';
import { api } from './index';

export function toExercise(out: ExerciseOut): Exercise {
  return {
    id: out.id,
    title: out.title,
    description: out.description,
    subtitle: out.subtitle ?? null,
    type: out.type ?? null,
    category: out.category,
    subcategory: out.subcategory ?? null,
    durationMinutes: out.duration_minutes ?? null,
    recorded: out.recorded,
    audioUrl: out.audio_url ?? null,
  };
}

/** The whole catalog, ordered by topic and then as the portal arranged each topic. */
export async function getExercises(): Promise<Exercise[]> {
  return recordedOnly((await api.request<ExerciseOut[]>('GET', '/v1/exercises')).map(toExercise));
}

export async function getTopics(): Promise<Topic[]> {
  const topics = await api.request<TopicOut[]>('GET', '/v1/exercises/topics');
  return topics.map((out) => ({ id: out.id, title: out.title, blurb: out.blurb, recordedCount: out.recorded_count }));
}

/** A topic's own exercises first, then those it lists from other topics, each with its subcategory. */
export async function getTopicExercises(topicId: string): Promise<Exercise[]> {
  const listed = await api.request<ExerciseOut[]>('GET', `/v1/exercises?category=${encodeURIComponent(topicId)}`);
  return recordedOnly(listed.map(toExercise));
}

export async function getHomeExercises(): Promise<Exercise[]> {
  return recordedOnly((await api.request<ExerciseOut[]>('GET', '/v1/exercises/home')).map(toExercise));
}

export async function getExercise(id: string): Promise<Exercise> {
  return toExercise(await api.request<ExerciseOut>('GET', `/v1/exercises/${encodeURIComponent(id)}`));
}

/** Saves the person's 👍 or 👎 on an exercise, replacing any earlier one. */
export async function rateExercise(id: string, rating: ExerciseRating): Promise<void> {
  await api.request('PUT', `/v1/exercises/${encodeURIComponent(id)}/feedback`, { body: { rating } });
}
