// ABOUTME: The Home screen's greeting: "Hi {name}" for someone who has never chatted and "Welcome back," with the name on
// ABOUTME: the next line once any conversation exists; without a nickname the line stands on its own.

import en from '@/dictionaries/en.json';
import { fillTemplate } from '@/lib/utils';

export function greeting(nickname: string | null | undefined, hasChatted: boolean): string {
  const name = nickname?.trim() ?? '';
  if (name === '') return hasChatted ? en.home.greetingReturnAnonymous : en.home.greetingFirstAnonymous;
  return fillTemplate(hasChatted ? en.home.greetingReturn : en.home.greetingFirst, { name });
}
