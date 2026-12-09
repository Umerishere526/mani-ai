// ABOUTME: Multi-select bookkeeping for the onboarding grids: a tap on an option adds it when absent and removes
// ABOUTME: it when present, leaving the other choices in the order they were made.

export function toggle<T>(list: readonly T[], item: T): T[] {
  return list.includes(item) ? list.filter((entry) => entry !== item) : [...list, item];
}
