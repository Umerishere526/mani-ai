// ABOUTME: Formats exercise times: a listed duration in short form ("5 min"), as the API sends it (already rounded to the
// ABOUTME: nearest 30 seconds, R143), and an exact count of seconds as m:ss for a running clock.

import en from '@/dictionaries/en.json';
import { fillTemplate } from './fill-template';

export function formatClock(totalSeconds: number): string {
  const seconds = Math.max(0, Math.round(totalSeconds));
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${mins}:${secs.toString().padStart(2, '0')}`;
}

/** A listed duration as the Library's capsules and lists show it: the nearest minute ("5 min" for 4.5), or "30 sec"
 * under a minute. */
export function formatShortLength(minutes: number): string {
  const seconds = Math.round(minutes * 60);
  if (seconds < 60) return fillTemplate(en.exercises.lengthShortSeconds, { count: String(seconds) });
  return fillTemplate(en.exercises.lengthShortMinutes, { count: String(Math.round(seconds / 60)) });
}
