// ABOUTME: Formats exercise times: a listed duration in words ("5 minutes") or short ("5 min"), as the API sends it (already
// ABOUTME: rounded to the nearest 30 seconds, R143), and an exact count of seconds as m:ss for a running clock.

import en from '@/dictionaries/en.json';
import { fillTemplate } from './fill-template';

export function formatClock(totalSeconds: number): string {
  const seconds = Math.max(0, Math.round(totalSeconds));
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${mins}:${secs.toString().padStart(2, '0')}`;
}

/** A listed duration in words: the nearest whole minute, or seconds when it is under one. */
export function formatLength(minutes: number): string {
  const seconds = Math.round(minutes * 60);
  if (seconds < 60) return fillTemplate(en.exercises.lengthSeconds, { count: String(seconds) });
  const whole = Math.round(seconds / 60);
  return fillTemplate(whole === 1 ? en.exercises.lengthMinute : en.exercises.lengthMinutes, { count: String(whole) });
}

/** A label followed by the listed duration in words, as the player and the library's cards show it. */
export function withLength(label: string | null, minutes: number | null): string {
  const parts = [label, minutes === null ? null : formatLength(minutes)];
  return parts.filter((part): part is string => Boolean(part)).join(' · ');
}

/** A listed duration as the Library's capsules and lists show it: the nearest minute ("5 min" for 4.5), or "30 sec"
 * under a minute. */
export function formatShortLength(minutes: number): string {
  const seconds = Math.round(minutes * 60);
  if (seconds < 60) return fillTemplate(en.exercises.lengthShortSeconds, { count: String(seconds) });
  return fillTemplate(en.exercises.lengthShortMinutes, { count: String(Math.round(seconds / 60)) });
}
